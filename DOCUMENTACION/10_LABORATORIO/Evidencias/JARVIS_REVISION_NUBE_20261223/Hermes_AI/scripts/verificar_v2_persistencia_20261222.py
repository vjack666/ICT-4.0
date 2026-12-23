#!/usr/bin/env python3
"""Comprobación mínima D/E: persistencia antes del cruce en la proyección V2 GBPUSD H4.

Lee el SQLite en modo lectura, reconstruye los nodos/enlaces delta por corte y verifica:
  1) que ningún nodo tenga at > cut (todo persistido antes o en el cruce);
  2) que las 594 zonas H4_FVG únicas tengan tramos first/middle;
  3) que BOS/CHoCH tengan referencia/escala/cruce y precedencia de autoridad/protección.
No modifica insumos ni ejecuta el motor. Escribe el recibo en recibos/.
"""
import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INPUT = os.path.abspath(
    os.path.join(
        BASE,
        "..",
        "..",
        "Piloto_EURUSD",
        "Bias_D1",
        "Autoridad_H4_Cinco_Pares_20261219",
        "GBPUSD",
        "MSG_V2_AUTORIDAD_H4.sqlite3",
    )
)
OUT_JSON = os.path.join(BASE, "recibos", "verificar_v2_persistencia_20261222.json")
OUT_TXT = os.path.join(BASE, "recibos", "verificar_v2_persistencia_20261222.txt")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ts(epoch):
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    if not os.path.exists(INPUT):
        print("FALLO: falta el almacén", INPUT)
        return 2
    con = sqlite3.connect(f"file:{INPUT}?mode=ro", uri=True)
    rows = con.execute(
        "SELECT method, cut, payload FROM frames WHERE method='A' ORDER BY cut"
    ).fetchall()
    con.close()

    nodes = {}
    edges = []
    for _method, cut, payload in rows:
        d = json.loads(payload)
        delta = d.get("delta") or {}
        for n in delta.get("nodes") or []:
            n = dict(n)
            n["_cut"] = int(cut)
            nodes.setdefault(n["id"], n)
        for e in delta.get("edges") or []:
            e = dict(e)
            e["_cut"] = int(cut)
            edges.append(e)

    rels = defaultdict(set)
    for e in edges:
        r = e.get("relation") or e.get("type")
        rels[e.get("from")].add(r)
        rels[e.get("to")].add(r)

    def has(nid, relation):
        return relation in rels.get(nid, set())

    post_cut = [n for n in nodes.values() if n.get("at") is not None and n["at"] > n["_cut"]]
    fvg = [n for n in nodes.values() if n.get("kind") == "H4_FVG"]
    fvg_objects = {n.get("object_id") for n in fvg}
    fvg_tramos = sum(
        1
        for n in fvg
        if has(n["id"], "h4_zone_first") and has(n["id"], "h4_zone_middle")
    )
    bos = [n for n in nodes.values() if n.get("kind") == "BOS"]
    choch = [n for n in nodes.values() if n.get("kind") == "CHOCH"]

    def ref_escala_cruce(n):
        return (
            has(n["id"], "h4_target")
            and has(n["id"], "h4_leg")
            and has(n["id"], "h4_crossing_candle")
        )

    def precedencia(n):
        return any(
            has(n["id"], r)
            for r in (
                "h4_previous_authority",
                "h4_previous_protection",
                "h4_reference_protection",
                "h4_new_protection",
            )
        )

    checks = [
        ("ningún nodo con at > cut", len(post_cut), 0),
        ("zonas H4_FVG únicas con tramos first+middle", fvg_tramos, len(fvg_objects)),
        ("BOS con referencia/escala/cruce", sum(ref_escala_cruce(n) for n in bos), len(bos)),
        ("BOS con precedencia de autoridad/protección", sum(precedencia(n) for n in bos), len(bos)),
        ("CHoCH con referencia/escala/cruce", sum(ref_escala_cruce(n) for n in choch), len(choch)),
        ("CHoCH con precedencia de autoridad/protección", sum(precedencia(n) for n in choch), len(choch)),
    ]

    result = {
        "comprobacion": "D/E — persistencia antes del cruce en la proyección V2 GBPUSD H4 (método A)",
        "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entrada": {
            "ruta": os.path.relpath(INPUT, BASE),
            "sha256": sha256(INPUT),
            "bytes": os.path.getsize(INPUT),
            "frames_A": len(rows),
            "cortes_min": ts(min(r[1] for r in rows)),
            "cortes_max": ts(max(r[1] for r in rows)),
        },
        "nodos_únicos": len(nodes),
        "enlaces_filas": len(edges),
        "zonas_fvg_únicas": len(fvg_objects),
        "comprobaciones": [
            {"comprobacion": c[0], "con": c[1], "total": c[2], "pass": c[1] == c[2]}
            for c in checks
        ],
        "resultado": "PASS" if all(c[1] == c[2] for c in checks) else "FAIL",
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = [
        "Comprobación mínima D/E — V2 GBPUSD H4, método A",
        f"Entrada: {os.path.relpath(INPUT, BASE)}",
        f"SHA-256: {result['entrada']['sha256']}",
        f"Frames A: {len(rows)} · nodos únicos: {len(nodes)} · enlaces filas: {len(edges)}",
        f"Zonas FVG únicas: {len(fvg_objects)} · con tramos first+middle: {fvg_tramos}",
        "",
    ]
    for c in result["comprobaciones"]:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c['total']}")
    lines.append("")
    lines.append(f"RESULTADO: {result['resultado']}")
    lines.append(
        "Alcance: proyección de dashboard H4 por corte; no es la vista interactiva del laboratorio, "
        "no cubre M15→H1 ni H1→M15 y no acredita linaje ni resultado histórico D."
    )
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if result["resultado"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())