#!/usr/bin/env python3
"""D — aporte de cada relación informativa sobre la proyección V2 de GBPUSD H4.

Lee entradas_aprobadas/Memoria/GBPUSD... y Piloto_EURUSD/.../GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3
en modo lectura. No modifica insumos. Produce recibos/control_d_gbp_v2.json/.txt.

Alcance: V2 GBPUSD H4 (2024-01-02 → 2026-01-01), métodos A/B/C/D. Cubre enlaces
H4→H4 con referencia, escala, estado previo, tramo y disponibilidad. No cubre
M15→H1 ni H1→M15: esa dependencia no existe en este almacén.
"""
import collections
import hashlib
import json
import os
import sqlite3
import sys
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
OUT_JSON = os.path.join(BASE, "recibos", "control_d_gbp_v2.json")
OUT_TXT = os.path.join(BASE, "recibos", "control_d_gbp_v2.txt")

REL_INTEREST = [
    "h4_target",
    "h4_leg",
    "h4_crossing_candle",
    "h4_previous_authority",
    "h4_previous_protection",
    "h4_reference_protection",
    "h4_new_protection",
    "h4_structural_cause",
    "h4_zone_candle",
    "h4_zone_first",
    "h4_zone_middle",
    "h4_zone_previous",
    "h4_zone_bos",
    "h4_zone_start",
    "h4_zone_middle",
    "h4_zone_end",
    "h4_zone_leg",
    "hierarchy_witness",
    "hierarchy_transition",
]
KINDS = ["BOS", "CHOCH", "H4_FVG", "H4_AUTHORITY", "H4_INTERACTION", "FRACTAL_CONFIRMED"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(text):
    try:
        return json.loads(text)
    except Exception:
        return {}


def ts(epoch):
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    if not os.path.exists(INPUT):
        print("FALLO: falta el almacén", INPUT)
        return 2
    con = sqlite3.connect(f"file:{INPUT}?mode=ro", uri=True)
    cur = con.cursor()
    rows = cur.execute("SELECT method, cut, payload FROM frames ORDER BY cut").fetchall()
    con.close()

    nodes = []
    edges = []
    for method, cut, payload in rows:
        d = load_json(payload)
        delta = d.get("delta") or {}
        for n in delta.get("nodes") or []:
            n = dict(n)
            n["_method"] = method
            n["_cut"] = int(cut)
            nodes.append(n)
        for e in delta.get("edges") or []:
            e = dict(e)
            e["_method"] = method
            e["_cut"] = int(cut)
            edges.append(e)

    # deduplicar nodos por id y enlaces por identidad completa
    nodes_by_id = {}
    for n in nodes:
        nodes_by_id.setdefault(n["id"], n)
    edges_unique = {}
    for e in edges:
        key = (
            e.get("from"),
            e.get("relation") or e.get("type"),
            e.get("to"),
            e.get("target_object_id"),
            e.get("_cut"),
        )
        edges_unique.setdefault(key, e)
    edges = list(edges_unique.values())

    def rels(nid):
        c = collections.Counter()
        for e in edges:
            if e.get("from") == nid or e.get("to") == nid:
                c[e.get("relation") or e.get("type")] += 1
        return c

    # índices para consultas O(1): la ablación reconstruye estos índices
    from_rel = collections.defaultdict(set)
    to_rel = collections.defaultdict(set)
    for e in edges:
        r = e.get("relation") or e.get("type")
        from_rel[e.get("from")].add(r)
        to_rel[e.get("to")].add(r)

    def rel_set(nid):
        return from_rel.get(nid, set()) | to_rel.get(nid, set())

    def has(nid, relation):
        return relation in rel_set(nid)

    def rel_count(nid, relation):
        return 1 if has(nid, relation) else 0

    # nodos por método y tipo, deduplicados por id
    by_method_kind = collections.defaultdict(list)
    for n in nodes_by_id.values():
        by_method_kind[(n["_method"], n.get("kind"))].append(n)

    first_cut_fvg = {}
    for n in nodes_by_id.values():
        if n.get("kind") == "H4_FVG":
            oid = n.get("object_id")
            first_cut_fvg[oid] = min(first_cut_fvg.get(oid, 10**18), n["_cut"])

    def coverage_for(kind, method=None):
        xs = [
            n
            for n in nodes_by_id.values()
            if n.get("kind") == kind and (method is None or n["_method"] == method)
        ]
        out = {"nodos": len(xs), "objetos": len({n.get("object_id") for n in xs})}
        for r in REL_INTEREST:
            out[r] = sum(1 for n in xs if has(n["id"], r))
        # combinaciones informativas para BOS/CHoCH
        if kind in ("BOS", "CHOCH"):
            out["referencia_escala_estado"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_target")
                and has(n["id"], "h4_leg")
                and has(n["id"], "h4_crossing_candle")
            )
            out["referencia_sin_estado_previo"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_target")
                and has(n["id"], "h4_leg")
                and has(n["id"], "h4_crossing_candle")
                and not has(n["id"], "h4_previous_authority")
                and not has(n["id"], "h4_previous_protection")
                and not has(n["id"], "h4_reference_protection")
                and not has(n["id"], "h4_new_protection")
            )
            out["sin_referencia_directa"] = sum(
                1
                for n in xs
                if not has(n["id"], "h4_target")
                and not has(n["id"], "h4_new_protection")
                and not has(n["id"], "h4_reference_protection")
            )
        if kind == "H4_FVG":
            out["zonas_unicas"] = len({n.get("object_id") for n in xs})
            out["zonas_con_tramos"] = len(
                {
                    n.get("object_id")
                    for n in xs
                    if has(n["id"], "h4_zone_first") and has(n["id"], "h4_zone_middle")
                }
            )
            out["zona_una_vela"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_zone_candle")
                and not has(n["id"], "h4_zone_first")
                and not has(n["id"], "h4_zone_middle")
            )
            out["tramos_primero_medio"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_zone_first") and has(n["id"], "h4_zone_middle")
            )
            out["zona_anterior"] = sum(1 for n in xs if has(n["id"], "h4_zone_previous"))
            out["zona_anterior_o_primera"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_zone_previous")
                or n["_cut"] == first_cut_fvg.get(n.get("object_id"))
            )
            out["vinculo_bos"] = sum(1 for n in xs if has(n["id"], "h4_zone_bos"))
        if kind == "H4_AUTHORITY":
            out["estado_previo_acreditado"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_previous_authority")
                and (
                    has(n["id"], "h4_previous_protection")
                    or has(n["id"], "h4_reference_protection")
                )
            )
            out["proteccion_nueva"] = sum(1 for n in xs if has(n["id"], "h4_new_protection"))
            out["proteccion_referencia"] = sum(
                1 for n in xs if has(n["id"], "h4_reference_protection")
            )
            out["proteccion_union"] = sum(
                1
                for n in xs
                if has(n["id"], "h4_previous_protection")
                or has(n["id"], "h4_reference_protection")
                or has(n["id"], "h4_new_protection")
            )
            out["causa_estructural"] = sum(1 for n in xs if has(n["id"], "h4_structural_cause"))
        if kind == "H4_INTERACTION":
            out["referencia_proteccion"] = sum(
                1 for n in xs if has(n["id"], "h4_reference_protection")
            )
            out["estado_previo"] = sum(
                1 for n in xs if has(n["id"], "h4_previous_authority")
            )
        if kind == "FRACTAL_CONFIRMED":
            out["hierarquia_inicio"] = sum(1 for n in xs if has(n["id"], "hierarchy_start"))
            out["hierarquia_fin"] = sum(1 for n in xs if has(n["id"], "hierarchy_end"))
            out["proteccion_referencia"] = sum(
                1 for n in xs if has(n["id"], "h4_reference_protection")
            )
        return out

    # ablación: eliminar una relación y medir la retención de la cobertura clave
    ablation = {}
    edges_base = list(edges)

    def rebuild_index():
        from_rel.clear()
        to_rel.clear()
        for e in edges:
            r = e.get("relation") or e.get("type")
            from_rel[e.get("from")].add(r)
            to_rel[e.get("to")].add(r)

    rebuild_index()
    for relation in [
        "h4_target",
        "h4_leg",
        "h4_crossing_candle",
        "h4_previous_authority",
        "h4_previous_protection",
        "h4_reference_protection",
        "h4_new_protection",
        "h4_structural_cause",
        "h4_zone_candle",
        "h4_zone_first",
        "h4_zone_middle",
        "h4_zone_previous",
        "h4_zone_bos",
        "hierarchy_witness",
        "hierarchy_transition",
    ]:
        # trabajo sobre una copia: no se muta el grafo base
        edges[:] = [
            e
            for e in edges_base
            if (e.get("relation") or e.get("type")) != relation
        ]
        rebuild_index()
        saved = sum(
            1
            for e in edges_base
            if (e.get("relation") or e.get("type")) == relation
        )
        row = {"relation": relation, "aristas_eliminadas": saved}
        for kind in ["BOS", "CHOCH", "H4_FVG", "H4_AUTHORITY", "H4_INTERACTION", "FRACTAL_CONFIRMED"]:
            xs = [n for n in nodes_by_id.values() if n.get("kind") == kind]
            if kind in ("BOS", "CHOCH"):
                row[kind] = sum(
                    1
                    for n in xs
                    if has(n["id"], "h4_target")
                    and has(n["id"], "h4_leg")
                    and has(n["id"], "h4_crossing_candle")
                )
            elif kind == "H4_FVG":
                row[kind] = sum(
                    1
                    for n in xs
                    if has(n["id"], "h4_zone_candle") and has(n["id"], "h4_zone_previous")
                )
            elif kind == "H4_AUTHORITY":
                row[kind] = sum(
                    1
                    for n in xs
                    if has(n["id"], "h4_previous_authority")
                    and (
                        has(n["id"], "h4_previous_protection")
                        or has(n["id"], "h4_reference_protection")
                    )
                )
            elif kind == "H4_INTERACTION":
                row[kind] = sum(
                    1
                    for n in xs
                    if has(n["id"], "h4_target") and has(n["id"], "h4_leg")
                )
            else:
                row[kind] = sum(
                    1
                    for n in xs
                    if has(n["id"], "h4_target") and has(n["id"], "hierarchy_end")
                )
        edges[:] = edges_base
        ablation[relation] = row

    result = {
        "experimento": "D — aporte de cada relación informativa (V2 GBPUSD H4)",
        "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entrada": {
            "ruta": os.path.relpath(INPUT, BASE),
            "sha256": sha256(INPUT),
            "bytes": os.path.getsize(INPUT),
            "filas_frames": len(rows),
            "cortes_min": ts(min(r[1] for r in rows)),
            "cortes_max": ts(max(r[1] for r in rows)),
            "metodos": sorted({r[0] for r in rows}),
        },
        "nodos_totales": len(nodes_by_id),
        "enlaces_totales": len(edges),
        "nodos_por_metodo_tipo": {
            f"{m}:{k}": len(v)
            for (m, k), v in sorted(by_method_kind.items())
        },
        "cobertura_por_metodo_y_tipo": {
            f"{m}:{k}": coverage_for(k, m) for (m, k) in sorted(by_method_kind)
        },
        "cobertura_combinada": {
            k: coverage_for(k) for k in KINDS
        },
        "ablacion": ablation,
        "limitaciones": [
            "Solo H4→H4; no hay enlaces M15→H1 ni H1→M15 en este almacén.",
            "Los métodos A/B/C/D son variantes de la misma proyección, no observaciones independientes; la tabla combinada es descriptiva.",
            "La ablación elimina todas las aristas de una relación, no una sola arista por episodio.",
            "No se ejecutó el motor ni se reajustaron criterios.",
        ],
    }

    # comprobaciones mínimas esperadas
    checks = []
    comb = result["cobertura_combinada"]
    checks.append(("BOS referencia/escala/estado", comb["BOS"]["referencia_escala_estado"], comb["BOS"]["nodos"]))
    checks.append(("CHoCH referencia/escala/estado", comb["CHOCH"]["referencia_escala_estado"], comb["CHOCH"]["nodos"]))
    checks.append(("FVG vela de zona", comb["H4_FVG"]["h4_zone_candle"], comb["H4_FVG"]["nodos"]))
    checks.append(("FVG zona anterior o primera", comb["H4_FVG"]["zona_anterior_o_primera"], comb["H4_FVG"]["nodos"]))
    checks.append(("FVG tramos en al menos una instantánea", comb["H4_FVG"]["zonas_con_tramos"], comb["H4_FVG"]["zonas_unicas"]))
    checks.append(("Autorización autoridad previa", comb["H4_AUTHORITY"]["h4_previous_authority"], comb["H4_AUTHORITY"]["nodos"]))
    failed = [c for c in checks if c[1] != c[2]]
    result["checks"] = [
        {"comprobacion": c[0], "con": c[1], "total": c[2], "pass": c[1] == c[2]}
        for c in checks
    ]
    result["resultado"] = "PASS" if not failed else "FAIL"
    result["fallos"] = [c[0] for c in failed]

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = []
    lines.append("Control D — V2 GBPUSD H4: aporte de relaciones informativas")
    lines.append(f"Entrada: {os.path.relpath(INPUT, BASE)}")
    lines.append(f"SHA-256: {result['entrada']['sha256']}")
    lines.append(
        f"Frames: {len(rows)} · nodos: {len(nodes_by_id)} · enlaces: {len(edges)} · "
        f"cortes: {result['entrada']['cortes_min']} → {result['entrada']['cortes_max']}"
    )
    lines.append("")
    lines.append("Cobertura combinada (nodos únicos por id):")
    for k in KINDS:
        c = comb[k]
        lines.append(
            f"  {k}: nodos={c['nodos']} objetos={c['objetos']} · "
            f"target={c.get('h4_target',0)} leg={c.get('h4_leg',0)} "
            f"crossing={c.get('h4_crossing_candle',0)} "
            f"prev_auth={c.get('h4_previous_authority',0)} "
            f"prev_prot={c.get('h4_previous_protection',0)} "
            f"ref_prot={c.get('h4_reference_protection',0)} "
            f"new_prot={c.get('h4_new_protection',0)} "
            f"causa={c.get('h4_structural_cause',0)}"
        )
        if k == "H4_FVG":
            lines.append(
                f"      zonas_unicas={c.get('zonas_unicas',0)} "
                f"zonas_con_tramos={c.get('zonas_con_tramos',0)} "
                f"prev_o_primera={c.get('zona_anterior_o_primera',0)}"
            )
        if k == "H4_AUTHORITY":
            lines.append(f"      proteccion_union={c.get('proteccion_union',0)}")
    lines.append("")
    lines.append("Ablación (retención de la cobertura clave al eliminar una relación):")
    for relation, row in ablation.items():
        lines.append(
            f"  {relation}: eliminadas={row['aristas_eliminadas']} · "
            + " · ".join(
                f"{k}={row.get(k,0)}"
                for k in ["BOS", "CHOCH", "H4_FVG", "H4_AUTHORITY", "H4_INTERACTION", "FRACTAL_CONFIRMED"]
            )
        )
    lines.append("")
    lines.append("Comprobaciones:")
    for c in result["checks"]:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c['total']}")
    lines.append("")
    lines.append(f"RESULTADO: {result['resultado']}")
    if failed:
        lines.append("Fallos: " + "; ".join(result["fallos"]))
    lines.append("Limitaciones: " + " | ".join(result["limitaciones"]))
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())