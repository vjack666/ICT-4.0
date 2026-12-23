#!/usr/bin/env python3
"""E1 — ubicación de las zonas FVG H4 de GBPUSD respecto de 0,61–1.

Lee la proyección V2 GBPUSD H4 en modo lectura. No usa Fibonacci para hallar
extremos: usa las velas first/middle/zone ya enlazadas por la propia proyección.
No ejecuta E2 (primera visita con M15): ese almacén no contiene OHLC M15.
Produce recibos/control_e_fvg_gbp_v2.json/.txt.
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
OUT_JSON = os.path.join(BASE, "recibos", "control_e_fvg_gbp_v2.json")
OUT_TXT = os.path.join(BASE, "recibos", "control_e_fvg_gbp_v2.txt")
LOW, HIGH = 0.61, 1.00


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


def coord(p, origin, final):
    if origin == final:
        return None
    return (p - final) / (origin - final)


def classify(c1, c2):
    if c1 is None or c2 is None:
        return "INDEFINIDO"
    vals = sorted([c1, c2])
    if vals[0] == vals[1]:
        return "BORDE_CERO"
    inside_low = vals[0] >= LOW - 1e-12
    inside_high = vals[1] <= HIGH + 1e-12
    if inside_low and inside_high:
        return "DENTRO"
    intersects = vals[0] <= HIGH + 1e-12 and vals[1] >= LOW - 1e-12
    return "SOLAPADA" if intersects else "FUERA"


def main():
    if not os.path.exists(INPUT):
        print("FALLO: falta el almacén", INPUT)
        return 2
    con = sqlite3.connect(f"file:{INPUT}?mode=ro", uri=True)
    rows = con.execute("SELECT method, cut, payload FROM frames ORDER BY cut").fetchall()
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

    nodes_by_id = {n["id"]: n for n in nodes}
    from_rel = collections.defaultdict(set)
    to_rel = collections.defaultdict(set)
    for e in edges:
        r = e.get("relation") or e.get("type")
        from_rel[e.get("from")].add(r)
        to_rel[e.get("to")].add(r)

    def rels(nid):
        return from_rel.get(nid, set()) | to_rel.get(nid, set())

    def targets(nid, relation):
        return [
            e
            for e in edges
            if (e.get("relation") or e.get("type")) == relation
            and (e.get("from") == nid or e.get("to") == nid)
        ]

    def candle_for(nid):
        n = nodes_by_id.get(nid)
        if not n or n.get("kind") != "CANDLE":
            return None
        p = n.get("payload") or {}
        if not all(k in p for k in ("open", "high", "low", "close")):
            return None
        return n

    # zonas únicas por object_id; la instantánea más temprana congla identidad y tiempo
    fvg = [n for n in nodes if n.get("kind") == "H4_FVG"]
    by_obj = collections.defaultdict(list)
    for n in fvg:
        by_obj[n.get("object_id")].append(n)
    zones = []
    for oid, xs in by_obj.items():
        n = min(xs, key=lambda x: x["_cut"])
        # buscar la instantánea con first/middle/zone para no perder los tramos
        for cand in sorted(xs, key=lambda x: x["_cut"]):
            if "h4_zone_first" in rels(cand["id"]) and "h4_zone_middle" in rels(cand["id"]):
                n = cand
                break
        first_edges = targets(n["id"], "h4_zone_first")
        middle_edges = targets(n["id"], "h4_zone_middle")
        zone_edges = targets(n["id"], "h4_zone_candle")
        first_id = first_edges[0].get("to") if first_edges else None
        middle_id = middle_edges[0].get("to") if middle_edges else None
        zone_id = zone_edges[0].get("to") if zone_edges else None
        first_c = candle_for(first_id) if first_id else None
        middle_c = candle_for(middle_id) if middle_id else None
        zone_c = candle_for(zone_id) if zone_id else None
        zones.append(
            {
                "object_id": oid,
                "node_id": n["id"],
                "method": n["_method"],
                "cut": n["_cut"],
                "birth_at": (n.get("payload") or {}).get("birth_at"),
                "birth_open": (n.get("payload") or {}).get("birth_open"),
                "direction": (n.get("payload") or {}).get("direction"),
                "classification": (n.get("payload") or {}).get("classification"),
                "high": (n.get("payload") or {}).get("high"),
                "low": (n.get("payload") or {}).get("low"),
                "first_id": first_id,
                "middle_id": middle_id,
                "zone_id": zone_id,
                "first_candle": first_c,
                "middle_candle": middle_c,
                "zone_candle": zone_c,
            }
        )

    # cálculo E1
    rows_out = []
    for z in zones:
        p = z
        origin = final = None
        if z["first_candle"] and z["zone_candle"]:
            if z["direction"] == "BEARISH":
                origin = z["first_candle"]["payload"]["high"]
                final = z["zone_candle"]["payload"]["low"]
            elif z["direction"] == "BULLISH":
                origin = z["first_candle"]["payload"]["low"]
                final = z["zone_candle"]["payload"]["high"]
        c1 = coord(z["high"], origin, final) if origin is not None and final is not None else None
        c2 = coord(z["low"], origin, final) if origin is not None and final is not None else None
        z2 = dict(z)
        z2.update(
            {
                "origin": origin,
                "final": final,
                "coord_high": c1,
                "coord_low": c2,
                "clase": classify(c1, c2),
                "amplitude": (
                    abs(z["high"] - z["low"]) if z["high"] is not None and z["low"] is not None else None
                ),
            }
        )
        rows_out.append(z2)

    # solapes temporales entre zonas (no equivalen a anclas competidoras)
    intervals = []
    for z in rows_out:
        start = (z["first_candle"] or {}).get("start_time")
        end = (z["zone_candle"] or {}).get("payload", {}).get("closed_by_broker_epoch")
        if start is not None and end is not None and end > start:
            intervals.append((z, int(start), int(end)))
    overlapping_zones = set()
    overlapping_pairs = 0
    for i in range(len(intervals)):
        z1, s1, e1 = intervals[i]
        for j in range(i + 1, len(intervals)):
            z2, s2, e2 = intervals[j]
            if max(s1, s2) < min(e1, e2):
                overlapping_zones.add(z1["object_id"])
                overlapping_zones.add(z2["object_id"])
                overlapping_pairs += 1
    # anclas competidoras reales: más de una vela por rol first/middle/zone
    anchor_multiplicity = 0
    for z in rows_out:
        ids = [z["first_id"], z["middle_id"], z["zone_id"]]
        # se cuenta solo si hay más de una arista por rol en el grafo
        for role in ("h4_zone_first", "h4_zone_middle", "h4_zone_candle"):
            if len(targets(z["node_id"], role)) > 1:
                anchor_multiplicity += 1
                break

    def aggregate(xs):
        return {
            "zonas": len(xs),
            "por_metodo": dict(collections.Counter(x["method"] for x in xs)),
            "direccion": dict(collections.Counter(x["direction"] for x in xs)),
            "clase": dict(collections.Counter(x["clase"] for x in xs)),
            "sin_first_middle": sum(
                1
                for x in xs
                if not (x["first_candle"] and x["middle_candle"] and x["zone_candle"])
            ),
            "amplitud_cero": sum(
                1
                for x in xs if x["amplitude"] is not None and x["amplitude"] == 0
            ),
            "indefinido": sum(1 for x in xs if x["clase"] == "INDEFINIDO"),
            "borde_cero": sum(1 for x in xs if x["clase"] == "BORDE_CERO"),
        }

    out = {
        "experimento": "E1 — ubicación de zonas FVG H4 de GBPUSD respecto de 0,61–1",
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
        "nodos_fvg": len(fvg),
        "zonas_unicas": len(zones),
        "resumen": aggregate(rows_out),
        "solapes_temporales": {
            "zonas_en_solape": len(overlapping_zones),
            "pares_en_solape": overlapping_pairs,
            "anclas_competidoras": anchor_multiplicity,
            "nota": "El solape temporal no invalida la clasificación por zona; la ambigüedad de ancla se mide por múltiples velas por rol.",
        },
        "clasificaciones": dict(collections.Counter(x["clase"] for x in rows_out)),
        "nota_e2": (
            "E2 (primera visita con M15) NO ejecutado: esta proyección es H4 y no contiene "
            "OHLC M15. No se sustituye por una visita H4 ni por velas sintéticas."
        ),
        "limitaciones": [
            "Solo H4→H4; no hay OHLC M15 ni H1 en este almacén.",
            "Los métodos A/B/C/D son variantes de la misma proyección, no observaciones independientes.",
            "La clasificación usa los extremos first/zone de la propia proyección; no mide calidad, origen ni autoridad.",
            "Los solapes temporales se reportan aparte; no se eliminan ni invalidan la clasificación por zona.",
        ],
    }

    checks = [
        ("zonas únicas", len(zones), 2376),
        ("sin first/middle/zone", out["resumen"]["sin_first_middle"], 0),
        ("amplitud cero", out["resumen"]["amplitud_cero"], 0),
        ("indefinido", out["resumen"]["indefinido"], 0),
        ("anclas competidoras", out["solapes_temporales"]["anclas_competidoras"], 0),
    ]
    out["checks"] = [
        {"comprobacion": c[0], "con": c[1], "total": c[2], "pass": c[1] == c[2]}
        for c in checks
    ]
    out["resultado"] = "PASS" if all(c["pass"] for c in out["checks"]) else "FAIL"

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = []
    lines.append("Control E1 — FVG H4 GBPUSD vs 0,61–1")
    lines.append(f"Entrada: {os.path.relpath(INPUT, BASE)}")
    lines.append(f"SHA-256: {out['entrada']['sha256']}")
    lines.append(
        f"Frames: {len(rows)} · nodos FVG: {len(fvg)} · zonas únicas: {len(zones)} · "
        f"cortes: {out['entrada']['cortes_min']} → {out['entrada']['cortes_max']}"
    )
    lines.append("")
    lines.append(f"Resumen: {json.dumps(out['resumen'], ensure_ascii=False, sort_keys=True)}")
    lines.append(f"Solapes temporales: {json.dumps(out['solapes_temporales'], ensure_ascii=False, sort_keys=True)}")
    lines.append(f"Clasificaciones: {json.dumps(out['clasificaciones'], ensure_ascii=False, sort_keys=True)}")
    lines.append("")
    lines.append("Comprobaciones:")
    for c in out["checks"]:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c['total']}")
    lines.append("")
    lines.append(f"RESULTADO: {out['resultado']}")
    lines.append(out["nota_e2"])
    lines.append("Limitaciones: " + " | ".join(out["limitaciones"]))
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if out["resultado"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())