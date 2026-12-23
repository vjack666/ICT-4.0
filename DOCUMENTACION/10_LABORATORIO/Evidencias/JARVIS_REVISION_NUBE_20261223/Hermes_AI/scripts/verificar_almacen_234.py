#!/usr/bin/env python3
"""Verificación delimitada del almacén de 234 cortes H4 (EUR/USD) recuperado por Dot.

Lee `entradas_aprobadas/MSG_V2_H4.sqlite3` en mode=ro y compara los recuentos con el
recibo de la Auditoría A empaquetado en `../ICT4_A_Recibo_y_reproduccion.zip`.
No modifica el almacén ni construye regla nueva. Falla si cualquier cifra no coincide.
"""
import ast
import hashlib
import json
import os
import sqlite3
import sys
import zipfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
STORE = os.path.join(DELIVERY, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
ARCHIVE = os.path.join(DELIVERY, "..", "ICT4_A_Recibo_y_reproduccion.zip")

checks = []


def check(name, got, want):
    ok = got == want
    checks.append((name, got, want, ok))
    print(("PASS " if ok else "FAIL ") + f"{name}: got={got!r} want={want!r}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def loads_any(s):
    try:
        return json.loads(s)
    except Exception:
        return ast.literal_eval(s)


def main():
    if not os.path.exists(STORE):
        print("FAIL almacén no encontrado:", STORE)
        return 1
    if not os.path.exists(ARCHIVE):
        print("FAIL recibo no encontrado:", ARCHIVE)
        return 1

    # Recibo de Auditoría A empaquetado
    with zipfile.ZipFile(ARCHIVE) as z:
        receipt = json.loads(z.read("auditoria_A/receipt.json"))
    msg = receipt["msg_h4"]

    check("sha256 almacén == db_hash del recibo", sha256(STORE), msg["db_hash"])
    check("integrity", sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
          .execute("pragma integrity_check").fetchone()[0], msg["integrity"])

    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    cur = con.cursor()
    rows = cur.execute("select method, cut, payload from frames order by cut").fetchall()
    check("filas frames", len(rows), msg["frame_cuts"])
    check("métodos", set(m for m, _, _ in rows), {"A"})
    check("cortes únicos", len({c for _, c, _ in rows}), msg["frame_cuts"])

    nodes = Counter()
    edges = Counter()
    unknown = 0
    unresolved = 0
    causal_errors = 0
    node_ids = set()
    edge_count = 0
    all_eurusd = True
    all_h4 = True
    missing_endpoints = 0
    for method, cut, payload in rows:
        d = loads_any(payload)
        delta = d.get("delta")
        if isinstance(delta, str):
            delta = ast.literal_eval(delta)
        if not isinstance(delta, dict):
            causal_errors += 1
            continue
        cut_nodes = []
        for n in delta.get("nodes", []):
            nodes[n.get("kind")] += 1
            cut_nodes.append(n["id"])
            node_ids.add(n["id"])
            if not n["id"].startswith("EURUSD:H4:A"):
                all_eurusd = False
            if ":H4:" not in n["id"]:
                all_h4 = False
        for e in delta.get("edges", []):
            edges[e.get("relation")] += 1
            edge_count += 1
            if e.get("from") not in node_ids or e.get("to") not in node_ids:
                missing_endpoints += 1
        unknown += len(delta.get("unknown", []))
        unresolved += len(delta.get("unresolved", []))
        causal_errors += len(delta.get("causal_errors", []))
    check("nodes totales", sum(nodes.values()), 807)
    check("edges totales", edge_count, 1630)
    check("unknown", unknown, msg["unknown"])
    check("unresolved", unresolved, msg["unresolved"])
    check("causal_errors", causal_errors, msg["causal_errors"])
    check("edges sin extremo", missing_endpoints, 0)
    check("todos los nodos EURUSD", all_eurusd, True)
    check("todos los nodos H4", all_h4, True)
    check("frames H4", msg["frames"], {"H4": 807})
    check("edge_frames H4→H4", msg["edge_frames"], {"H4→H4": 1630})
    check("prefix_reads", msg["prefix_reads"], 234)
    check("parity", msg["parity"], True)

    # Comparación exacta por tipo de nodo y por relación
    for kind, want in msg["nodes"].items():
        check(f"nodo {kind}", nodes.get(kind, 0), want)
    for rel, want in msg["relations"].items():
        check(f"relación {rel}", edges.get(rel, 0), want)

    # El almacén es EUR/USD y no contiene GBP/USD ni el testigo H1
    blob = " ".join(str(p) for _, _, p in rows).upper()
    check("sin GBPUSD en el almacén", "GBPUSD" in blob, False)
    check("sin el testigo H1 en el almacén",
          "ec3cdaacfddaeb8e48ab1d6c36669cbc" in blob.lower(), False)

    con.close()
    failed = [c for c in checks if not c[3]]
    print(f"\n{len(checks)-len(failed)}/{len(checks)} verificaciones PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())