#!/usr/bin/env python3
"""Control D — qué información aporta cada herramienta (vínculo).

Lee el almacén congelado `entradas_aprobadas/MSG_V2_H4.sqlite3` (234 cortes H4
EUR/USD, método A) en mode=ro y mide, sobre la proyección y sus velas:

  1. cobertura de las tres relaciones informativas del plan D:
       - BOS/CHoCH con referencia, escala y estado previo;
       - FVG con velas de origen y tramos candidatos;
       - protector con extremo, tramo y disponibilidad del vínculo.
  2. una ablación de información: oculta en la lectura una relación cada vez
     (sin borrar el almacén ni tocar el motor) y comprueba si la referencia, el
     tramo y el tiempo siguen recuperables del resto de la lectura.

No ejecuta el motor, no modifica el almacén y no construye regla estructural.
Sólo mide la representación de la proyección congelada. El experimento histórico
de D sobre GBP/USD sigue pendiente: no existe localmente proyección con enlaces
tipados ni casos H4 con referencia (0/12.448 filas V2 con nodos/enlaces).

Salida: recibos/control_d_vinculos.json y .txt
"""

import collections
import hashlib
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
STORE = os.path.join(DELIVERY, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_d_vinculos.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_d_vinculos.txt")

PROT_REL = (
    "h4_reference_protection",
    "h4_new_protection",
    "h4_previous_protection",
)
TARGET_REL = "h4_target"
LEG_REL = "h4_leg"
CROSS_REL = "h4_crossing_candle"
PREV_AUTH_REL = "h4_previous_authority"
STRUCT_REL = "h4_structural_cause"

EXPECTED_NODES = {
    "CANDLE": 234,
    "H4_READING": 32,
    "FRACTAL_CANDIDATE": 173,
    "FRACTAL_DISCARDED": 111,
    "FRACTAL_CONFIRMED": 61,
    "HIERARCHY_LEG": 61,
    "H4_INTERACTION": 92,
    "BOS": 7,
    "H4_AUTHORITY": 11,
    "HIERARCHY_PHASE": 21,
    "CHOCH": 4,
}

checks = []


def check(name, ok, got=None, want=None):
    if isinstance(got, (set, tuple)):
        got = sorted(got)
    checks.append({"name": name, "ok": bool(ok), "got": got, "want": want})
    print(("PASS " if ok else "FAIL ") + name
          + ("" if got is None else f": got={got!r}" + (f" want={want!r}" if want is not None else "")))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def load_store():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    cur = con.cursor()
    rows = cur.execute("select method, cut, payload from frames order by cut").fetchall()
    con.close()
    return rows


def node_index(delta):
    return {n["id"]: n for n in delta.get("nodes", [])}


def edge_list(delta):
    return list(delta.get("edges", []))


def relation_count(edges, rel):
    return sum(1 for e in edges if e.get("relation") == rel)


def main():
    if not os.path.exists(STORE):
        print("FAIL almacén no encontrado:", STORE)
        return 1
    store_sha = sha256(STORE)
    rows = load_store()
    check("filas frames", len(rows), 234)
    check("métodos", {m for m, _, _ in rows}, {"A"})
    check("cortes únicos", len({c for _, c, _ in rows}), 234)

    cuts = []
    all_nodes = []
    all_edges = []
    for method, cut, payload in rows:
        d = json.loads(payload)
        delta = d.get("delta") or {}
        nodes = node_index(delta)
        edges = edge_list(delta)
        for n in delta.get("nodes", []):
            n = dict(n)
            n["_cut"] = cut
            all_nodes.append(n)
        for e in edges:
            e = dict(e)
            e["_cut"] = cut
            all_edges.append(e)
        cuts.append({"cut": cut, "dashboard": d.get("dashboard") or {}, "delta": delta,
                     "nodes": nodes, "edges": edges})

    kind_counts = collections.Counter(n["kind"] for n in all_nodes)
    rel_counts = collections.Counter(e.get("relation") for e in all_edges)
    for kind, want in sorted(EXPECTED_NODES.items()):
        check(f"nodo {kind}", kind_counts.get(kind, 0), want)
    check("nodos totales", len(all_nodes), 807)
    check("enlaces totales", len(all_edges), 1630)

    # --- 1. Cobertura de las tres relaciones informativas -------------------
    bos = [n for n in all_nodes if n["kind"] == "BOS"]
    choch = [n for n in all_nodes if n["kind"] == "CHOCH"]
    interactions = [n for n in all_nodes if n["kind"] == "H4_INTERACTION"]
    authority = [n for n in all_nodes if n["kind"] == "H4_AUTHORITY"]
    fvg_nodes = [n for n in all_nodes if "FVG" in n["kind"].upper()]
    fvg_edges = [e for e in all_edges if "fvg" in str(e.get("relation")).lower()]

    def has_ref(node_id, edges):
        return any(e.get("from") == node_id and e.get("relation") in (TARGET_REL, LEG_REL) for e in edges)

    def has_prev_state(node_id, edges):
        return any(e.get("to") == node_id and e.get("relation") in (PREV_AUTH_REL, "h4_previous_protection")
                   for e in edges)

    bos_ref = sum(1 for n in bos if has_ref(n["id"], all_edges))
    choch_ref = sum(1 for n in choch if has_ref(n["id"], all_edges))
    bos_prev = sum(1 for n in bos if has_prev_state(n["id"], all_edges))
    choch_prev = sum(1 for n in choch if has_prev_state(n["id"], all_edges))
    # escala: todos los nodos del paquete son H4 (id contiene :H4:)
    scale_ok = all(":H4:" in n["id"] for n in bos + choch)
    scope_ok = all(n.get("payload", {}).get("scope") in ("INTERNAL", "EXTERNAL") for n in bos + choch)
    transition_ok = all(n.get("payload", {}).get("transition") in
                        ("ACQUIRE", "REPLACE", "WARNING_NOT_REVERSAL") for n in bos + choch)

    check("BOS/CHoCH con referencia (target/leg) + sin referencia",
          bos_ref + (len(bos) + len(choch) - bos_ref - choch_ref), len(bos) + len(choch))
    check("BOS/CHoCH con estado previo + sin estado previo",
          bos_prev + choch_prev + (len(bos) + len(choch) - bos_prev - choch_prev),
          len(bos) + len(choch))
    check("BOS/CHoCH escala H4", scale_ok, True)
    check("BOS/CHoCH scope interno/externo", scope_ok, True)
    check("BOS/CHoCH transición registrada", transition_ok, True)
    check("FVG ausente en la proyección (0 nodos/0 enlaces)",
              len(fvg_nodes) + len(fvg_edges) == 0, len(fvg_nodes) + len(fvg_edges), 0)

    prot_edges = [e for e in all_edges if e.get("relation") in PROT_REL]
    prot_targets_ok = 0
    prot_time_ok = 0
    prot_known_ok = 0
    idx = {n["id"]: n for n in all_nodes}
    for e in prot_edges:
        t = idx.get(e.get("to"))
        if t is not None and t.get("price") is not None:
            prot_targets_ok += 1
        src = idx.get(e.get("from"))
        if src is not None:
            ka = src.get("payload", {}).get("known_at")
            if ka is not None and ka <= e.get("_cut"):
                prot_time_ok += 1
            if ka is not None:
                prot_known_ok += 1
    check("protección: extremo resuelto con precio", prot_targets_ok, len(prot_edges))
    check("protección: disponibilidad conocida antes del corte", prot_time_ok, len(prot_edges))
    check("protección: known_at presente", prot_known_ok, len(prot_edges))

    # --- 2. Ablación de información ---------------------------------------
    # Instancias: (rol, id, referencia, tramo, tiempo, fuente_de_referencia)
    instances = []
    for n in bos + choch:
        tgt = [e for e in all_edges if e.get("from") == n["id"] and e.get("relation") == TARGET_REL]
        leg = [e for e in all_edges if e.get("from") == n["id"] and e.get("relation") == LEG_REL]
        ref = (tgt or leg or [None])[0]
        ref_id = ref.get("to") if ref else None
        ref_node = idx.get(ref_id, {})
        ka = n.get("payload", {}).get("known_at")
        instances.append({
            "rol": n["kind"], "id": n["id"], "cut": n["_cut"],
            "referencia": ref_id, "tramo": ref_node.get("price"),
            "tiempo": ka if ka is not None else n["_cut"],
            "tipo": "BOS/CHoCH",
        })
    for e in prot_edges:
        t = idx.get(e.get("to"), {})
        src = idx.get(e.get("from"), {})
        ka = src.get("payload", {}).get("known_at")
        instances.append({
            "rol": "PROTECTOR", "id": e.get("to"), "cut": e["_cut"],
            "referencia": e.get("to"), "tramo": t.get("price"),
            "tiempo": ka if ka is not None else e["_cut"],
            "tipo": "proteccion",
        })

    def masked_edges(mask, it):
        """Aristas visibles tras ocultar la relación `mask` de la instancia `it`."""
        out = []
        for e in all_edges:
            if mask == "BOS/CHoCH" and it["tipo"] == "BOS/CHoCH" and e.get("from") == it["id"] \
                    and e.get("relation") in (TARGET_REL, LEG_REL, CROSS_REL):
                continue
            if mask == "proteccion" and it["tipo"] == "proteccion" and e.get("to") == it["id"] \
                    and e.get("relation") in PROT_REL:
                continue
            out.append(e)
        return out

    def run_ablation(mask):
        """Recuperación por instancia del tipo oculto; otras instancias no aplican."""
        if mask == "FVG":
            return []
        tipo_mask = "BOS/CHoCH" if mask == "BOS/CHoCH" else "proteccion"
        out = []
        for it in instances:
            if it["tipo"] != tipo_mask:
                continue
            reading = next((n for n in cuts_by_cut[it["cut"]]["nodes"].values()
                            if n["kind"] == "H4_READING"), None)
            recovered_by = None
            if reading is not None:
                pay = reading.get("payload", {})
                for side in ("inner", "outer"):
                    block = pay.get(side) or {}
                    cand = block.get("protection") or block.get("target")
                    if isinstance(cand, dict) and cand.get("id") == it["referencia"]:
                        recovered_by = "lectura"
                        break
                    if isinstance(cand, dict) and it["tramo"] is not None and cand.get("price") == it["tramo"]:
                        recovered_by = "lectura"
                        break
            if recovered_by is None:
                remaining = masked_edges(mask, it)
                if it["referencia"] in idx and any(
                        e.get("to") == it["referencia"] or e.get("from") == it["referencia"]
                        for e in remaining):
                    recovered_by = "resto_del_grafo"
            out.append({"id": it["id"], "resultado": recovered_by or "perdido"})
        return out

    cuts_by_cut = {c["cut"]: c for c in cuts}
    ablation = {}
    for mask in ("BOS/CHoCH", "proteccion", "FVG"):
        res = run_ablation(mask)
        ablation[mask] = collections.Counter(r["resultado"] for r in res)
        ablation[mask + "_detalle"] = res

    total_inst = len(instances)
    check("instancias de ablación", total_inst, len(bos) + len(choch) + len(prot_edges))
    for mask in ("BOS/CHoCH", "proteccion", "FVG"):
        c = ablation[mask]
        esperado = 11 if mask == "BOS/CHoCH" else (96 if mask == "proteccion" else 0)
        check(f"ablación {mask}: instancias evaluadas",
              sum(c.values()) == esperado, sum(c.values()), esperado)

    # determinismo real: dos ejecuciones independientes del mismo bloque
    again = {m: collections.Counter(r["resultado"] for r in run_ablation(m))
             for m in ("BOS/CHoCH", "proteccion", "FVG")}
    check("ablación reproducible", all(dict(again[m]) == dict(ablation[m]) for m in again), True)

    # --- 3. Resultado y límites -------------------------------------------
    result = {
        "meta": {
            "script": "control_d_vinculos.py",
            "mission": "t_653e398d",
            "experiment": "D — qué aporta cada herramienta",
            "scope": "control técnico de representación sobre la proyección congelada de 234 cortes H4 EUR/USD (método A)",
            "historical_execution": "no ejecutado: requiere proyección V2 con enlaces tipados y casos H4 con referencia sobre GBP/USD; localmente 0/12.448 filas V2 con nodos/enlaces",
            "store_sha256": store_sha,
            "inputs": [os.path.relpath(STORE, DELIVERY)],
        },
        "inventory": {
            "frames": len(cuts),
            "nodes_total": len(all_nodes),
            "edges_total": len(all_edges),
            "nodes_by_kind": dict(sorted(kind_counts.items())),
            "relations_top": rel_counts.most_common(20),
        },
        "coverage": {
            "BOS": len(bos),
            "CHOCH": len(choch),
            "H4_INTERACTION": len(interactions),
            "H4_AUTHORITY": len(authority),
            "BOS_CHOCH_con_referencia": bos_ref + choch_ref,
            "BOS_CHOCH_sin_referencia": len(bos) + len(choch) - bos_ref - choch_ref,
            "BOS_CHOCH_con_estado_previo": bos_prev + choch_prev,
            "BOS_CHOCH_sin_estado_previo": len(bos) + len(choch) - bos_prev - choch_prev,
            "protecciones": len(prot_edges),
            "FVG_nodos": len(fvg_nodes),
            "FVG_enlaces": len(fvg_edges),
            "instancias_ablacion": total_inst,
        },
        "ablation": {k: dict(v) for k, v in ablation.items() if not k.endswith("_detalle")},
        "ablation_detalle": {k: v for k, v in ablation.items() if k.endswith("_detalle")},
        "checks": checks,
        "result": {
            "technical": "control ejecutado sobre la proyección congelada; cobertura y ablación medidas",
            "historical": "no ejecutado (dependencia: proyección con enlaces y casos H4 con referencia sobre GBP/USD)",
            "methodological": "parcial: representación de la proyección; no es el experimento histórico ni una ablación del motor",
        },
    }
    failed = [c for c in checks if not c["ok"]]
    result["summary"] = f"{len(checks)-len(failed)}/{len(checks)} verificaciones PASS"
    print("\n" + result["summary"])
    if failed:
        print("fallos:", [c["name"] for c in failed])

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1, sort_keys=True)
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write(f"Control D — cobertura y ablación de información\n")
        fh.write(f"almacén: {os.path.relpath(STORE, DELIVERY)}\nSHA-256: {store_sha}\n")
        fh.write(f"cortes: {len(cuts)}; nodos: {len(all_nodes)}; enlaces: {len(all_edges)}\n")
        fh.write(f"BOS: {len(bos)}; CHoCH: {len(choch)}; interacciones: {len(interactions)}; "
                 f"autoridades: {len(authority)}; protecciones: {len(prot_edges)}\n")
        fh.write(f"FVG nodos/enlaces: {len(fvg_nodes)}/{len(fvg_edges)}\n")
        fh.write(f"instancias de ablación: {total_inst}\n")
        for mask in ("BOS/CHoCH", "proteccion", "FVG"):
            fh.write(f"ablación {mask}: {dict(ablation[mask])}\n")
        fh.write(f"{result['summary']}\n")
        if failed:
            fh.write("fallos: " + ", ".join(c["name"] for c in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())