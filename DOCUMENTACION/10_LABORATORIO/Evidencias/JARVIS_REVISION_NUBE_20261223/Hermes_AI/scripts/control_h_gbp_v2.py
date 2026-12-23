#!/usr/bin/env python3
"""H — nacimiento/relevo de autoridad H4 de GBPUSD y revisión focal V01/V02/V08.

Lee la proyección V2 GBPUSD H4 en modo lectura. Agrupa los nodos H4_AUTHORITY por
object_id (nivel de protección), clasifica el grupo por su último nodo y comprueba:

- V01/V02: nacimiento por corte de cierre, con protector, impulso, frontera y
  causa estructural anteriores al cruce.
- V08: pérdida de la autoridad anterior (INVALIDATED/SUSPENDED) y nuevo vínculo
  opuesto en target/leg.
- Controles: extensiones FRESH_SAME_DIRECTION_EXTENSION con estructura previa
  intacta, que NO deben promoverse a nacimiento ni a relevo.

No certifica H4. Es una revisión focal puntual, no una certificación general.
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
OUT_JSON = os.path.join(BASE, "recibos", "control_h_gbp_v2.json")
OUT_TXT = os.path.join(BASE, "recibos", "control_h_gbp_v2.txt")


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


def side(node):
    if not node:
        return None
    return (node.get("object_id") or "").split(":")[-2]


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

    byid = {n["id"]: n for n in nodes}
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    inc = collections.defaultdict(lambda: collections.defaultdict(list))
    for e in edges:
        r = e.get("relation") or e.get("type")
        out[e.get("from")][r].append(e)
        inc[e.get("to")][r].append(e)

    def rels(nid):
        return set(out.get(nid, {})) | set(inc.get(nid, {}))

    def target(nid, relation):
        es = out.get(nid, {}).get(relation) or inc.get(nid, {}).get(relation) or []
        if not es:
            return None
        e = es[0]
        t = e.get("target_object_id") or e.get("to")
        return byid.get(t) or next((x for x in nodes if x.get("object_id") == t), None)

    def target_edges(nid, relation):
        return out.get(nid, {}).get(relation) or inc.get(nid, {}).get(relation) or []

    auth = [n for n in nodes if n.get("kind") == "H4_AUTHORITY"]
    byobj = collections.defaultdict(list)
    for n in auth:
        byobj[n.get("object_id")].append(n)

    groups = []
    for oid, xs in byobj.items():
        xs = sorted(xs, key=lambda x: (x.get("start_time") or 0, x["_cut"]))
        last = xs[-1]
        first = xs[0]
        if (
            len(xs) == 1
            and last.get("payload", {}).get("reason") == "ACQUISITION_BY_CLOSED_BREAK"
            and last.get("payload", {}).get("classification") == "ACTIVE"
        ):
            kind = "birth"
        elif last.get("payload", {}).get("classification") in ("INVALIDATED", "SUSPENDED"):
            kind = "v08"
        elif last.get("payload", {}).get("reason") == "FRESH_SAME_DIRECTION_EXTENSION":
            kind = "extension"
        else:
            kind = "other"
        groups.append({"object_id": oid, "nodes": xs, "first": first, "last": last, "kind": kind})

    def evidence_ok(n):
        cross = target(n["id"], "h4_crossing_candle")
        ct = cross.get("start_time") if cross else None
        if ct is None:
            return False
        ok = True
        for rel in ("h4_new_protection", "h4_target", "h4_leg", "h4_structural_cause"):
            t = target(n["id"], rel)
            if not t or t.get("start_time") is None or t["start_time"] >= ct:
                ok = False
        return ok

    def prior_links(n):
        return {
            "previous_authority": bool(target(n["id"], "h4_previous_authority")),
            "previous_protection": bool(target(n["id"], "h4_previous_protection")),
        }

    def opposite_target_leg(n):
        d = side(n)
        t = target(n["id"], "h4_target")
        l = target(n["id"], "h4_leg")
        return (t is not None and side(t) not in (None, d)) or (
            l is not None and side(l) not in (None, d)
        ), t, l

    counts = collections.Counter(g["kind"] for g in groups)
    births = [g for g in groups if g["kind"] == "birth"]
    extensions = [g for g in groups if g["kind"] == "extension"]
    v08 = [g for g in groups if g["kind"] == "v08"]
    others = [g for g in groups if g["kind"] == "other"]

    birth_checks = []
    for g in births:
        n = g["last"]
        birth_checks.append(
            {
                "object_id": g["object_id"],
                "node_id": n["id"],
                "method": n["_method"],
                "direction": (n.get("payload") or {}).get("direction"),
                "start": n.get("start_time"),
                "evidence_ok": evidence_ok(n),
                "prior_links": prior_links(n),
            }
        )

    v08_checks = []
    for g in v08:
        n = g["last"]
        opp, t, l = opposite_target_leg(n)
        v08_checks.append(
            {
                "object_id": g["object_id"],
                "node_id": n["id"],
                "method": n["_method"],
                "direction": (n.get("payload") or {}).get("direction"),
                "start": n.get("start_time"),
                "classification": (n.get("payload") or {}).get("classification"),
                "reason": (n.get("payload") or {}).get("reason"),
                "prior_links": prior_links(n),
                "opposite_target_leg": bool(opp),
                "target": t["id"] if t else None,
                "leg": l["id"] if l else None,
            }
        )

    extension_checks = []
    for g in extensions:
        n = g["last"]
        extension_checks.append(
            {
                "object_id": g["object_id"],
                "node_id": n["id"],
                "method": n["_method"],
                "direction": (n.get("payload") or {}).get("direction"),
                "start": n.get("start_time"),
                "reason": (n.get("payload") or {}).get("reason"),
                "prior_links": prior_links(n),
                "would_be_birth": bool(
                    n.get("payload", {}).get("reason") == "ACQUISITION_BY_CLOSED_BREAK"
                    and n.get("payload", {}).get("classification") == "ACTIVE"
                    and len(g["nodes"]) == 1
                ),
            }
        )

    def first(pred):
        xs = [g for g in groups if pred(g)]
        return sorted(xs, key=lambda g: (g["first"].get("start_time") or 0, g["object_id"]))[0] if xs else None

    focal_defs = [
        ("V01 DOWN testigo", lambda g: g["kind"] == "birth" and (g["last"].get("payload") or {}).get("direction") == "DOWN"),
        ("V01 DOWN control", lambda g: g["kind"] == "extension" and (g["last"].get("payload") or {}).get("direction") == "DOWN"),
        ("V01 UP testigo", lambda g: g["kind"] == "birth" and (g["last"].get("payload") or {}).get("direction") == "UP"),
        ("V01 UP control", lambda g: g["kind"] == "extension" and (g["last"].get("payload") or {}).get("direction") == "UP"),
        ("V08 DOWN testigo", lambda g: g["kind"] == "v08" and (g["last"].get("payload") or {}).get("direction") == "DOWN"),
        ("V08 UP testigo", lambda g: g["kind"] == "v08" and (g["last"].get("payload") or {}).get("direction") == "UP"),
    ]
    focal = []
    for label, pred in focal_defs:
        g = first(pred)
        if not g:
            continue
        n = g["last"]
        focal.append(
            {
                "casilla": label,
                "object_id": g["object_id"],
                "node_id": n["id"],
                "method": n["_method"],
                "direction": (n.get("payload") or {}).get("direction"),
                "classification": (n.get("payload") or {}).get("classification"),
                "reason": (n.get("payload") or {}).get("reason"),
                "start": n.get("start_time"),
                "price": n.get("price"),
                "nodes": [
                    {
                        "id": x["id"],
                        "start": x.get("start_time"),
                        "price": x.get("price"),
                        "direction": (x.get("payload") or {}).get("direction"),
                        "classification": (x.get("payload") or {}).get("classification"),
                        "reason": (x.get("payload") or {}).get("reason"),
                    }
                    for x in g["nodes"]
                ],
                "evidence_ok": evidence_ok(n) if g["kind"] == "birth" else None,
                "prior_links": prior_links(n),
                "opposite_target_leg": opposite_target_leg(n)[0] if g["kind"] == "v08" else None,
            }
        )

    checks = [
        ("grupos de autoridad", len(groups), 340),
        ("nacimientos V01/V02", len(births), 69),
        ("nacimientos UP", sum(1 for g in births if (g["last"].get("payload") or {}).get("direction") == "UP"), 35),
        ("nacimientos DOWN", sum(1 for g in births if (g["last"].get("payload") or {}).get("direction") == "DOWN"), 34),
        ("extensiones (control)", len(extensions), 114),
        ("V08", len(v08), 157),
        ("otros grupos", len(others), 0),
        ("nacimientos con evidencia completa", sum(1 for x in birth_checks if x["evidence_ok"]), len(births)),
        ("V08 con vínculo opuesto", sum(1 for x in v08_checks if x["opposite_target_leg"]), len(v08)),
        ("extensiones que serían nacimiento", sum(1 for x in extension_checks if x["would_be_birth"]), 0),
        ("focal V01 DOWN testigo", sum(1 for f in focal if f["casilla"] == "V01 DOWN testigo"), 1),
        ("focal V01 UP testigo", sum(1 for f in focal if f["casilla"] == "V01 UP testigo"), 1),
        ("focal V08 DOWN testigo", sum(1 for f in focal if f["casilla"] == "V08 DOWN testigo"), 1),
        ("focal V08 UP testigo", sum(1 for f in focal if f["casilla"] == "V08 UP testigo"), 1),
    ]

    out_obj = {
        "experimento": "H — nacimiento/relevo de autoridad H4 de GBPUSD y revisión focal V01/V02/V08",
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
        "nodos_autoridad": len(auth),
        "objetos_unicos": len(byobj),
        "grupos": dict(counts),
        "nacimientos": birth_checks,
        "extensiones": extension_checks,
        "v08": v08_checks,
        "focal": focal,
        "checks": [
            {"comprobacion": c[0], "con": c[1], "total": c[2], "pass": c[1] == c[2]}
            for c in checks
        ],
        "resultado": "PASS" if all(c[1] == c[2] for c in checks) else "FAIL",
        "limitaciones": [
            "No certifica H4; es una revisión focal puntual de la proyección V2.",
            "Los métodos A/B/C/D son variantes de la misma proyección, no observaciones independientes.",
            "No se usan velas sintéticas ni se sustituyen eventos por otros posteriores.",
            "V08 se entiende como pérdida de autoridad con nuevo vínculo opuesto target/leg; no abre un nuevo barrido.",
        ],
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = []
    lines.append("Control H — autoridad H4 GBPUSD: nacimientos, extensiones y V08")
    lines.append(f"Entrada: {os.path.relpath(INPUT, BASE)}")
    lines.append(f"SHA-256: {out_obj['entrada']['sha256']}")
    lines.append(
        f"Frames: {len(rows)} · nodos autoridad: {len(auth)} · objetos únicos: {len(byobj)} · "
        f"cortes: {out_obj['entrada']['cortes_min']} → {out_obj['entrada']['cortes_max']}"
    )
    lines.append("")
    lines.append(f"Grupos: {json.dumps(out_obj['grupos'], ensure_ascii=False, sort_keys=True)}")
    lines.append(f"Nacimientos: {len(births)} · extensiones: {len(extensions)} · V08: {len(v08)} · otros: {len(others)}")
    lines.append("")
    lines.append("Comprobaciones:")
    for c in out_obj["checks"]:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c['total']}")
    lines.append("")
    lines.append("Revisión focal:")
    for f in focal:
        lines.append(
            f"  {f['casilla']}: {f['node_id']} · {f['direction']} · {f['classification']} · "
            f"{f['reason']} · inicio {ts(f['start'])} · precio {f['price']}"
        )
        if f.get("evidence_ok") is not None:
            lines.append(f"    evidencia completa antes del cruce: {f['evidence_ok']}")
        if f.get("prior_links"):
            lines.append(f"    vínculos previos: {json.dumps(f['prior_links'], ensure_ascii=False)}")
        if f.get("opposite_target_leg") is not None:
            lines.append(f"    vínculo opuesto target/leg: {f['opposite_target_leg']}")
    lines.append("")
    lines.append(f"RESULTADO: {out_obj['resultado']}")
    lines.append("Limitaciones: " + " | ".join(out_obj["limitaciones"]))
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if out_obj["resultado"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())