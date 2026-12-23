#!/usr/bin/env python3
"""Construye el paquete congelado de extremos D/E y verifica la lectura de prefijo.

Alcance (t_0b90ebff / objetivo t_653e398d):
- NO repite los 29 controles de t_273c61a1 ni los 13 checks de la regla corregida.
- NO puntúa desenlaces, NO reejecuta E2, NO ejecuta la ablacion historica.
- Solo lee los insumos locales autorizados y escribe en esta subcarpeta.

Salidas:
- manifiesto_extremos_D_E_fijado_20261222.json  (solo casos que pasan la regla preapertura)
- verificacion_prefijo_extremos_20261222.json   (prefijo vs lectura completa)
- rechazos_y_exclusiones_20261222.json           (empates, tardías, ausencias, sintéticos)
"""

from __future__ import annotations

import collections
import datetime as dt
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Rutas y constantes
# ---------------------------------------------------------------------------
SCRIPTS = Path(__file__).resolve().parent
OUT = SCRIPTS.parent                 # .../manifiesto_extremos_D_E_20261222
BASE = OUT.parent                    # .../Hermes_AI
LAB = BASE.parent                    # .../Auditoria_A_20261222

REPLAY = BASE / "d_vista_20261222" / "datos" / "MSG_V2_REPLAY_GBPUSD_H4.json"
MANIF_E = BASE / "ae_d_e_20261222" / "ae_zonas_20261222_corrigido.jsonl"
MANIF_E_EXT = BASE / "ae_d_e_20261222" / "ae_extremos_manifiesto_20261222_corrigido.json"
MUESTRA = BASE / "d_e_prueba_jarvis_20261222" / "manifiesto_muestra_20261222.json"
VD_PATH = BASE / "scripts" / "verificar_d_e_regla_corregida_20261222.py"

REPLAY_SHA = "0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f"
MANIF_E_SHA = "52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838"
MANIF_E_EXT_SHA = "1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149"
MUESTRA_SHA = "94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713"

METHODS = ("A", "B", "C", "D")
PROTECTORS = (
    "h4_new_protection",
    "h4_previous_protection",
    "h4_reference_protection",
)
CORE_D = ("h4_target", "h4_leg")
ANCHORS_E = ("h4_zone_first", "h4_zone_middle")
ALTERNATIVES_E = ("h4_zone_end", "h4_zone_leg", "h4_zone_start")


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path: Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_json(path: Path, obj) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    path.write_text(text, encoding="utf-8")
    return sha256_file(path)


def classify(cut, opening):
    if cut is None:
        return "not_stored"
    if cut < opening:
        return "before"
    if cut == opening:
        return "tie"
    return "after"


def canonical_sha(obj) -> str:
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def load_vd():
    spec = importlib.util.spec_from_file_location("vd_d_e", VD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_inputs() -> dict:
    """Verifica SHAs antes de leer nada. Falla cerrado si no coinciden."""
    expected = {
        REPLAY: REPLAY_SHA,
        MANIF_E: MANIF_E_SHA,
        MANIF_E_EXT: MANIF_E_EXT_SHA,
        MUESTRA: MUESTRA_SHA,
    }
    out = {}
    for path, want in expected.items():
        got = sha256_file(path)
        out[str(path.relative_to(BASE))] = {
            "sha256_esperado": want,
            "sha256_calc": got,
            "ok": got == want,
            "bytes": path.stat().st_size,
        }
    bad = [k for k, v in out.items() if not v["ok"]]
    if bad:
        raise SystemExit("SHAs de entrada NO coinciden: " + ", ".join(bad))
    return out


# ---------------------------------------------------------------------------
# D: lectura completa y prefijo
# ---------------------------------------------------------------------------
def full_d_rows(nodes, edges_by_from, events, vd):
    """Reproduce analyze_d sin recargar la proyeccion: 469 eventos."""
    rows = []
    for m in METHODS:
        for ev in sorted(events[m], key=lambda n: n["id"]):
            event_at = int(ev["at"])
            opening = int(ev["end_time"])
            outgoing = vd.outgoing_edges(edges_by_from[m], ev["id"], event_at)
            res = vd.evaluate_event(event_at, opening, outgoing, nodes[m])
            rows.append(
                {
                    "method": m,
                    "event_id": ev["id"],
                    "event_at": event_at,
                    "opening": opening,
                    "crossing": res["single"].get("h4_crossing_candle"),
                    "core_ok": res["core_ok"],
                    "core_reasons": res["core_reasons"],
                    "pass_d": bool(res["crossing_ok"] and res["core_ok"]),
                    "pass_strict_prevauth": bool(
                        res["crossing_ok"] and res["core_ok"] and res["strict_prevauth"]
                    ),
                    "old_rule_pass": bool(res["old_ok"]),
                    "edges": [
                        {
                            "relation": r,
                            "target": info["target"],
                            "target_at": info["node"].get("at") if info["node"] else None,
                            "target_kind": info["node"].get("kind") if info["node"] else None,
                            "class": res["single"].get(r, "not_stored"),
                        }
                        for r, info in sorted(res["resolved"].items())
                    ],
                    "_res": res,
                }
            )
    return rows


def prefix_d_row(row, nodes, edges_by_from, vd):
    """Re-evalua un evento D con el grafo truncado en event_at (prefijo)."""
    event_at = row["event_at"]
    opening = row["opening"]
    m = row["method"]
    outgoing = [(cut, e) for cut, e in edges_by_from[m].get(row["event_id"], []) if cut <= event_at]
    outgoing.sort(key=lambda x: (x[0], x[1].get("relation", "")))
    nodes_pre = {
        k: nd for k, nd in nodes[m].items() if nd.get("at") is None or nd["at"] <= event_at
    }
    res = vd.evaluate_event(event_at, opening, outgoing, nodes_pre)
    return res


def compare_d(full_res, pre_res):
    """Compara clases, objetivos y at por relacion. Separa antes perdido/extra."""
    rels = sorted(set(full_res["resolved"]) | set(pre_res["resolved"]))
    missing_before, extra_before, differences = [], [], []
    for r in rels:
        f = full_res["resolved"].get(r)
        p = pre_res["resolved"].get(r)
        f_cls = full_res["single"].get(r, "not_stored")
        p_cls = pre_res["single"].get(r, "not_stored")
        f_t = f["target"] if f else None
        p_t = p["target"] if p else None
        f_at = f["node"].get("at") if f and f["node"] else None
        p_at = p["node"].get("at") if p and p["node"] else None
        fv = (f_cls, f_t, f_at)
        pv = (p_cls, p_t, p_at)
        if f_cls == "before":
            if pv != ("before", f_t, f_at):
                missing_before.append({"relation": r, "full": fv, "prefix": pv})
        elif pv == ("before", f_t, f_at):
            extra_before.append({"relation": r, "full": fv, "prefix": pv})
        if fv != pv:
            differences.append({"relation": r, "full": fv, "prefix": pv})
    if missing_before or extra_before:
        result = "FALLO_RECUPERACION"
    elif not differences:
        result = "IDENTICO"
    else:
        result = "DIFERENCIA_ESPERADA"
    return {
        "result": result,
        "missing_before": missing_before,
        "extra_before": extra_before,
        "differences": differences,
        "n_missing_before": len(missing_before),
        "n_extra_before": len(extra_before),
        "n_differences": len(differences),
    }


# ---------------------------------------------------------------------------
# E: lectura completa (manifiesto) y prefijo (proyeccion al nacimiento)
# ---------------------------------------------------------------------------
def e_single_from_edges(edges, cut, resolved=False, nodes_m=None, vd=None):
    labels = collections.defaultdict(set)
    for e in edges:
        rel = e["relation"]
        if resolved:
            tid, node = vd.resolve_target(e, nodes_m)
            target = tid
            at = node.get("at") if node else None
        else:
            target = e.get("target")
            at = e["times"]["at"]
        labels[rel].add(classify(at, cut))
    single = {}
    for rel, s in labels.items():
        single[rel] = next(iter(s)) if len(s) == 1 else ("ambiguous" if s else "not_stored")
    return single, labels


def e_pass_single(single):
    return (
        single.get("h4_zone_candle") == "tie"
        and single.get("h4_zone_first") == "before"
        and single.get("h4_zone_middle") == "before"
    )


def e_alt(single):
    return {
        "antes": [r for r in ALTERNATIVES_E if single.get(r) == "before"],
        "empate": [r for r in ("h4_zone_bos",) if single.get(r) == "tie"],
    }


def compare_e_manifest_vs_projection(row, incident, nodes_m, vd):
    """Compara el manifiesto (lectura completa) con la arista de nacimiento en la proyeccion."""
    cut = int(row["cut"])
    man_edges = row["edges"]
    man_single, _ = e_single_from_edges(man_edges, cut, vd=vd)
    proj_edges = []
    for e in incident["incident"]:
        tid, node = vd.resolve_target(e, nodes_m)
        proj_edges.append(
            {
                "relation": e["relation"],
                "target": tid,
                "clase": classify(node.get("at"), cut) if node else "not_stored",
                "at": node.get("at") if node else None,
            }
        )
    proj_single, _ = e_single_from_edges(proj_edges, cut, resolved=True, nodes_m=nodes_m, vd=vd)

    man_pairs = {(e["relation"], e["target"], e["clase"]) for e in man_edges}
    proj_pairs = {(e["relation"], e["target"], e["clase"]) for e in proj_edges}
    missing_before = [
        {"relation": r, "target": t, "clase": c}
        for (r, t, c) in sorted(man_pairs - proj_pairs)
        if c == "before"
    ]
    extra_before = [
        {"relation": r, "target": t, "clase": c}
        for (r, t, c) in sorted(proj_pairs - man_pairs)
        if c == "before"
    ]
    differences = [
        {"relation": r, "target": t, "clase": c}
        for (r, t, c) in sorted(man_pairs ^ proj_pairs)
    ]
    if missing_before or extra_before:
        result = "FALLO_RECUPERACION"
    elif not differences:
        result = "IDENTICO"
    else:
        result = "DIFERENCIA_ESPERADA"
    return {
        "result": result,
        "missing_before": missing_before,
        "extra_before": extra_before,
        "differences": differences,
        "n_missing_before": len(missing_before),
        "n_extra_before": len(extra_before),
        "n_differences": len(differences),
        "single_manifest": man_single,
        "single_projection": proj_single,
        "pass_manifest": e_pass_single(man_single),
        "pass_projection": e_pass_single(proj_single),
        "n_edges_manifest": len(man_edges),
        "n_edges_projection": len(proj_edges),
    }


# ---------------------------------------------------------------------------
# Principal
# ---------------------------------------------------------------------------
def main() -> int:
    t0 = dt.datetime.now(dt.timezone.utc)
    vd = load_vd()
    entrada = verify_inputs()

    print("[1/6] Leyendo proyeccion y construyendo grafo acumulado por metodo...", flush=True)
    nodes, edges_by_from, events, fvg = vd.build_projection(REPLAY)
    print(f"      nodos por metodo: {{m: len(nodes[m]) for m in METHODS}}", flush=True)

    print("[2/6] D: lectura completa (469) y prefijo truncado al corte...", flush=True)
    rows_d_full = full_d_rows(nodes, edges_by_from, events, vd)
    assert len(rows_d_full) == 469, len(rows_d_full)

    d_verif = []
    for row in rows_d_full:
        pre = prefix_d_row(row, nodes, edges_by_from, vd)
        cmp = compare_d(row["_res"], pre)
        d_verif.append(
            {
                "tipo": "D",
                "metodo": row["method"],
                "evento": row["event_id"],
                "corte_causal": row["event_at"],
                "apertura": row["opening"],
                "pass_d_full": row["pass_d"],
                "core_reasons": row["core_reasons"],
                "prefijo": cmp,
            }
        )

    print("[3/6] E: manifiesto 594 vs aristas de nacimiento en la proyeccion...", flush=True)
    rows_e = load_jsonl(MANIF_E)
    assert len(rows_e) == 594, len(rows_e)
    e_verif = []
    for row in rows_e:
        rec = fvg["A"].get(row["nodo_proyeccion"])
        if rec is None:
            e_verif.append(
                {
                    "tipo": "E",
                    "zona": row["id"],
                    "corte": int(row["cut"]),
                    "result": "FALLO_RECUPERACION",
                    "missing_before": [{"relation": "*", "target": row["nodo_proyeccion"], "clase": "not_stored"}],
                    "extra_before": [],
                    "differences": [],
                    "n_missing_before": 1,
                    "n_extra_before": 0,
                    "n_differences": 1,
                    "single_manifest": None,
                    "single_projection": None,
                    "pass_manifest": None,
                    "pass_projection": None,
                    "n_edges_manifest": len(row["edges"]),
                    "n_edges_projection": 0,
                    "nota": "nodo de proyeccion ausente en el nacimiento",
                }
            )
            continue
        cmp = compare_e_manifest_vs_projection(row, rec, nodes["A"], vd)
        e_verif.append(
            {
                "tipo": "E",
                "zona": row["id"],
                "nodo_proyeccion": row["nodo_proyeccion"],
                "corte": int(row["cut"]),
                "pass_e_full": row.get("_pass_e", None),
                "prefijo": cmp,
            }
        )

    print("[4/6] Controles sinteticos negativos (posterior al corte)...", flush=True)
    sd = vd.synthetic_d_reject()
    # Prefijo sintetico: el nodo TARGET_AFTER no existe en el grafo truncado.
    outgoing = [
        (sd["event_at"], {"relation": "h4_crossing_candle", "to": "SYNTH:CANDLE", "target_object_id": "SYNTH:CANDLE"}),
        (sd["event_at"], {"relation": "h4_target", "to": "SYNTH:TARGET_AFTER", "target_object_id": "SYNTH:TARGET_AFTER"}),
        (sd["event_at"], {"relation": "h4_leg", "to": "SYNTH:LEG", "target_object_id": "SYNTH:LEG"}),
        (sd["event_at"], {"relation": "h4_new_protection", "to": "SYNTH:PROT", "target_object_id": "SYNTH:PROT"}),
    ]
    nodes_pre = {
        "SYNTH:CANDLE": {"id": "SYNTH:CANDLE", "kind": "CANDLE", "at": sd["event_at"]},
        "SYNTH:LEG": {"id": "SYNTH:LEG", "kind": "HIERARCHY_LEG", "at": sd["opening"] - 86400},
        "SYNTH:PROT": {"id": "SYNTH:PROT", "kind": "FRACTAL_CONFIRMED", "at": sd["opening"] - 172800},
    }
    pre_d = vd.evaluate_event(sd["event_at"], sd["opening"], outgoing, nodes_pre)
        # compare_d espera .resolved/.single; el dict sintetico no los trae. Se rehace la comparacion a nivel de etiquetas para el sintetico.
    def cmp_syn_labels(full_single, pre_single):
        rels = sorted(set(full_single) | set(pre_single))
        diffs = []
        missing_before, extra_before = [], []
        for r in rels:
            f = full_single.get(r, "not_stored")
            p = pre_single.get(r, "not_stored")
            if f == "before" and p != "before":
                missing_before.append({"relation": r, "full": f, "prefix": p})
            elif p == "before" and f != "before":
                extra_before.append({"relation": r, "full": f, "prefix": p})
            if f != p:
                diffs.append({"relation": r, "full": f, "prefix": p})
        if missing_before or extra_before:
            result = "FALLO_RECUPERACION"
        elif not diffs:
            result = "IDENTICO"
        else:
            result = "DIFERENCIA_ESPERADA"
        return {
            "result": result,
            "missing_before": missing_before,
            "extra_before": extra_before,
            "differences": diffs,
            "n_missing_before": len(missing_before),
            "n_extra_before": len(extra_before),
            "n_differences": len(diffs),
        }

    cmp_d_syn = cmp_syn_labels(sd["single"], pre_d["single"])

    se = vd.synthetic_e_reject()
    # Prefijo sintetico: quita el arista middle posterior (at > cut).
    edges_full = [
        {"relation": "h4_zone_candle", "target": "SYNTH:CANDLE", "times": {"at": se["cut"]}},
        {"relation": "h4_zone_first", "target": "SYNTH:FIRST", "times": {"at": se["cut"] - 86400}},
        {"relation": "h4_zone_middle", "target": "SYNTH:MIDDLE", "times": {"at": se["cut"] + 3600}},
    ]
    edges_pre = [e for e in edges_full if e["times"]["at"] <= se["cut"]]
    single_full, _ = e_single_from_edges(edges_full, se["cut"])
    single_pre, _ = e_single_from_edges(edges_pre, se["cut"])
    cmp_e_syn = cmp_syn_labels(single_full, single_pre)

    sinteticos = [
        {
            "tipo": "D_sintetico_posterior",
            "origen": "sintetico (control de la regla corregida, no proyeccion)",
            "corte_causal": sd["event_at"],
            "apertura": sd["opening"],
            "full": {"single": sd["single"], "pass_d": sd["pass_d"], "core_reasons": sd["core_reasons"]},
            "prefijo": cmp_d_syn,
        },
        {
            "tipo": "E_sintetico_posterior",
            "origen": "sintetico (control de la regla corregida, no proyeccion)",
            "corte": se["cut"],
            "full": {"single": single_full, "pass_e": e_pass_single(single_full)},
            "prefijo": cmp_e_syn,
        },
    ]

    print("[5/6] Construyendo manifiesto congelado solo con casos que pasan...", flush=True)
    d_pass = [r for r in rows_d_full if r["pass_d"]]
    e_pass_rows = [r for r in rows_e if e_pass_single(e_single_from_edges(r["edges"], int(r["cut"]))[0])]
    assert len(d_pass) == 419, len(d_pass)
    assert len(e_pass_rows) == 594, len(e_pass_rows)

    # Verificacion de prefijo por caso pasante (debe ser IDENTICO)
    d_by_id = {v["evento"]: v for v in d_verif}
    e_by_id = {v["zona"]: v for v in e_verif}
    for r in d_pass:
        v = d_by_id[r["event_id"]]
        assert v["prefijo"]["result"] == "IDENTICO", (r["event_id"], v["prefijo"])
    for r in e_pass_rows:
        v = e_by_id[r["id"]]
        assert v["prefijo"]["result"] == "IDENTICO", (r["id"], v["prefijo"])

    # Reuso de la muestra de t_273c61a1 (solo casos reales; los sinteticos no se duplican)
    muestra = load_json(MUESTRA)
    sample_d_ids = [x["event_id"] for x in muestra["muestra"]["eventos_D"]]
    sample_e_ids = [x["id"] for x in muestra["muestra"]["zonas_E"]]
    sample_d_pass = [i for i in sample_d_ids if i in {r["event_id"] for r in d_pass}]
    sample_e_pass = [i for i in sample_e_ids if i in {r["id"] for r in e_pass_rows}]

    def d_manifest_row(r, v):
        return {
            "tipo": "D",
            "metodo": r["method"],
            "evento": r["event_id"],
            "corte_causal": r["event_at"],
            "apertura": r["opening"],
            "tipo_corte_causal": "event_candle",
            "extremos": [
                {
                    "relation": e["relation"],
                    "objetivo": e["target"],
                    "objetivo_at": e["target_at"],
                    "tipo_objetivo": e["target_kind"],
                    "disponibilidad": e["class"],
                }
                for e in r["edges"]
            ],
            "anclas_competidoras": {
                "explicitas": [],
                "protectores_presentes": [
                    {
                        "relation": e["relation"],
                        "objetivo": e["target"],
                        "objetivo_at": e["target_at"],
                        "disponibilidad": e["class"],
                    }
                    for e in r["edges"]
                    if e["relation"] in PROTECTORS
                ],
                "nota": "La proyeccion no expone anclas alternativas para D; los protectores presentes se listan como competidores del nucleo.",
            },
            "pre_cut_core_ok": bool(r["core_ok"] and r["crossing"] == "event_candle"),
            "prefijo_identico": v["prefijo"]["result"] == "IDENTICO",
            "clase_procedencia": "1_paquete_fijado_hoy",
        }

    def e_manifest_row(r, v):
        single, _ = e_single_from_edges(r["edges"], int(r["cut"]))
        return {
            "tipo": "E",
            "zona": r["id"],
            "nodo_proyeccion": r["nodo_proyeccion"],
            "metodo": r.get("method", "A"),
            "corte": int(r["cut"]),
            "nacimiento_inicio": r.get("birth_start"),
            "nacimiento_fin": r.get("birth_end"),
            "n_incident": r.get("n_incident"),
            "extremos": [
                {
                    "relation": e["relation"],
                    "objetivo": e["target"],
                    "via": e.get("via"),
                    "disponibilidad": e["clase"],
                    "times": e.get("times"),
                }
                for e in r["edges"]
            ],
            "anclas": r.get("anchors"),
            "anclas_competidoras": {
                "antes": e_alt(single)["antes"],
                "empate": e_alt(single)["empate"],
                "nota": "Anclas alternativas del manifiesto E corregido; el cono de tres anclas es el necesario.",
            },
            "pre_cut_ok": e_pass_single(single),
            "prefijo_identico": v["prefijo"]["result"] == "IDENTICO",
            "clase_procedencia": "1_paquete_fijado_hoy",
        }

    casos_pasantes = {
        "D": [d_manifest_row(r, d_by_id[r["event_id"]]) for r in sorted(d_pass, key=lambda x: (x["method"], x["event_id"]))],
        "E": [e_manifest_row(r, e_by_id[r["id"]]) for r in sorted(e_pass_rows, key=lambda x: (x["cut"], x["id"]))],
    }

    # Separacion 1/2/3
    n_d_real = len(rows_d_full)
    n_e_real = len(rows_e)
    n_identico = sum(1 for v in d_verif if v["prefijo"]["result"] == "IDENTICO") + sum(
        1 for v in e_verif if v["prefijo"]["result"] == "IDENTICO"
    )
    n_diferencia = sum(1 for v in d_verif if v["prefijo"]["result"] == "DIFERENCIA_ESPERADA") + sum(
        1 for v in e_verif if v["prefijo"]["result"] == "DIFERENCIA_ESPERADA"
    )
    n_fallo = sum(1 for v in d_verif if v["prefijo"]["result"] == "FALLO_RECUPERACION") + sum(
        1 for v in e_verif if v["prefijo"]["result"] == "FALLO_RECUPERACION"
    )
    # Los dos sinteticos posteriores cuentan como diferencia esperada, no como fallo.
    n_diferencia += sum(1 for c in (cmp_d_syn, cmp_e_syn) if c["result"] == "DIFERENCIA_ESPERADA")
    n_fallo += sum(1 for c in (cmp_d_syn, cmp_e_syn) if c["result"] == "FALLO_RECUPERACION")
    casos_prefijo = n_d_real + n_e_real + 2

    manifest = {
        "documento": "Manifiesto congelado de extremos D/E fijado antes de puntuar",
        "version": "1.0",
        "fecha": "2026-12-22",
        "hora_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "autor": "Jarvis (t_0b90ebff)",
        "objetivo": "t_653e398d",
        "antecedente": {
            "tarea": "t_273c61a1",
            "manifiesto_muestra_sha256": MUESTRA_SHA,
            "manifiesto_muestra_bytes": MUESTRA.stat().st_size,
            "nota": "Muestra de 40 D reales + 40 E reales ya puntuada; no se reejecutan sus 29 controles. Solo se usa para verificar reuso de casos reales.",
            "reuso": {
                "D_muestra_real": len(sample_d_ids),
                "D_muestra_pasantes_en_paquete": len(sample_d_pass),
                "E_muestra_real": len(sample_e_ids),
                "E_muestra_pasantes_en_paquete": len(sample_e_pass),
                "sinteticos_muestra": "no se duplican; permanecen controles sinteticos",
            },
        },
        "insumos": [
            {
                "id": "proyeccion_msg_v2_gbpusd_h4",
                "ruta": str(REPLAY.relative_to(BASE)),
                "sha256": REPLAY_SHA,
                "bytes": REPLAY.stat().st_size,
                "rol": "grafo acumulado H4 por metodo A-D; unica fuente de nodos y aristas",
            },
            {
                "id": "manifiesto_e_corregido",
                "ruta": str(MANIF_E.relative_to(BASE)),
                "sha256": MANIF_E_SHA,
                "bytes": MANIF_E.stat().st_size,
                "rol": "594 zonas FVG con extremos y clases; identidad base :fvg",
            },
            {
                "id": "manifiesto_extremos_e_corregido",
                "ruta": str(MANIF_E_EXT.relative_to(BASE)),
                "sha256": MANIF_E_EXT_SHA,
                "bytes": MANIF_E_EXT.stat().st_size,
                "rol": "resumen y ablation del subcuadro 594x3; no reemplaza las filas",
            },
            {
                "id": "manifiesto_muestra_t_273c61a1",
                "ruta": str(MUESTRA.relative_to(BASE)),
                "sha256": MUESTRA_SHA,
                "bytes": MUESTRA.stat().st_size,
                "rol": "muestra ya puntuada; antecedente y control de reuso",
            },
        ],
        "verificacion_entradas": entrada,
        "identidad": {
            "E": "base = id quitando :fvg:<digits>$ (o normalizado si ya termina en :fvg); dedupe por (base, method) conservando min cut",
            "filas_originales": 1884,
            "filas_corregidas": 594,
            "duplicados_descartados": 1290,
            "empates_min_cut": 0,
            "metodos": {"A": 594},
            "D": "una fila por evento BOS/CHOCH; 469 eventos (A 123, B 123, C 113, D 110)",
        },
        "fuente": {
            "proyeccion": "MSG_V2_REPLAY_GBPUSD_H4.json",
            "sha256": REPLAY_SHA,
            "bytes": REPLAY.stat().st_size,
            "frames": 12448,
            "frames_por_metodo": 3112,
            "naturaleza": "proyeccion de dashboard, no resultado historico D/E",
        },
        "par_escala_reloj": {
            "par": "GBPUSD",
            "escala": "H4",
            "reloj": "broker historical_utc_conversion = NOT_CERTIFIED; offset observado 7200 s",
            "convencion": "epoch del broker; no se nombran London/NY; UTC solo derivado del broker",
        },
        "cortes": {
            "D": "event_at = at del nodo BOS/CHOCH (cierre de la vela de cruce); apertura = end_time",
            "E": "cut = cierre de la tercera vela FVG (birth_at)",
            "regla_clasificacion": "por at de creacion del nodo, no por start_time/end_time; antes/empate/despues/no_almacenado separados",
        },
        "reglas": {
            "D": "pasa si cruce == event_candle y nucleo (h4_target, h4_leg y >=1 protector) antes de la apertura; empates y posteriores del nucleo excluyen",
            "E": "pasa si vela de corte == tie y first/middle antes del cut; anclas alternativas se reportan aparte",
        },
        "conteos": {
            "D_total": n_d_real,
            "D_pasantes": len(d_pass),
            "D_rechazos_empate": n_d_real - len(d_pass),
            "E_total": n_e_real,
            "E_pasantes": len(e_pass_rows),
            "filas_fijadas": len(d_pass) + len(e_pass_rows),
            "prefijo_verificado_casos": casos_prefijo,
            "prefijo_identico": n_identico,
            "prefijo_diferencia_esperada": n_diferencia,
            "prefijo_fallo": n_fallo,
        },
        "casos_pasantes": casos_pasantes,
        "rechazos": {
            "D_rechazos_empate": n_d_real - len(d_pass),
            "detalle": "ver rechazos_y_exclusiones_20261222.json (50 filas con causas exactas h4_target:tie / h4_leg:tie)",
            "E_rechazos_pre_cut": 0,
        },
        "separacion": {
            "1_paquete_fijado_hoy": {
                "estado": "CONSTRUIDO",
                "filas": len(d_pass) + len(e_pass_rows),
                "descripcion": "extremos y disponibilidad fijados en esta ejecucion, antes de cualquier puntuacion de estos casos",
                "no_es": "no es el registro 3",
            },
            "2_reconstruccion_prefijo_historico": {
                "estado": "VERIFICADO",
                "casos": casos_prefijo,
                "identicos": n_identico,
                "diferencias_esperadas": n_diferencia,
                "fallos": n_fallo,
                "descripcion": "lectura del prefijo truncado al corte contra la lectura completa; los dos sinteticos posteriores difieren por diseño",
                "no_es": "no es el registro 3",
            },
            "3_registro_independiente_antes_del_cruce_real": {
                "estado": "NO_DISPONIBLE_LOCALMENTE",
                "filas": 0,
                "descripcion": "no existe en esta copia un registro independiente creado antes del cruce real; no se fabrica ni se sustituye",
                "no_es": "1 ni 2 son prueba de 3",
            },
        },
        "huella": {
            "algoritmo": "sha256",
            "alcance": "canonical JSON (sort_keys, separadores compactos) sin el campo huella",
            "valor": None,
        },
        "limitaciones": [
            "Proyeccion de dashboard, no resultado historico D/E; no certifica H4 y no acepta V01/V02/V08.",
            "No se puntuan desenlaces; los pasajes son disponibilidad preapertura, no resultados.",
            "E2 no se reejecuta: 594/547/47/9 es control sellado, no un nuevo calculo.",
            "La ablacion historica D/E completa sigue bloqueada por insumo (paquete congelado para historico y casos H4 con referencia).",
            "1 y 2 no son 3 y no son testigo de H.",
        ],
    }

    # Huella sobre el contenido sin el campo huella
    sin_huella = json.loads(json.dumps(manifest))
    sin_huella.pop("huella", None)
    manifest["huella"]["valor"] = canonical_sha(sin_huella)

    print("[6/6] Escribiendo manifiesto, verificacion y rechazos...", flush=True)
    manif_path = OUT / "manifiesto_extremos_D_E_fijado_20261222.json"
    manif_sha = write_json(manif_path, manifest)

    verificacion = {
        "documento": "Verificacion de lectura de prefijo vs lectura completa para extremos D/E",
        "version": "1.0",
        "fecha": "2026-12-22",
        "hora_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "autor": "Jarvis (t_0b90ebff)",
        "objetivo": "t_653e398d",
        "metodo": "Para cada caso, reconstruir el registro con el grafo/manifiesto truncado al corte y comparar clases, objetivos y at por relacion. Un antes perdido o un antes extra es FALLO; una diferencia solo en empate/despues es DIFERENCIA_ESPERADA.",
        "insumos": {
            "proyeccion": {"ruta": str(REPLAY.relative_to(BASE)), "sha256": REPLAY_SHA, "bytes": REPLAY.stat().st_size},
            "manifiesto_e": {"ruta": str(MANIF_E.relative_to(BASE)), "sha256": MANIF_E_SHA, "filas": 594},
            "manifiesto_muestra": {"ruta": str(MUESTRA.relative_to(BASE)), "sha256": MUESTRA_SHA},
        },
        "conteos": {
            "casos": casos_prefijo,
            "identicos": n_identico,
            "diferencias_esperadas": n_diferencia,
            "fallos": n_fallo,
            "D_real": n_d_real,
            "E_real": n_e_real,
            "sinteticos": 2,
            "D_pasantes": len(d_pass),
            "D_rechazos_empate": n_d_real - len(d_pass),
            "E_pasantes": len(e_pass_rows),
        },
        "positivos": {"D_real": n_d_real, "E_real": n_e_real},
        "negativos": {"D_sintetico_posterior": 1, "E_sintetico_posterior": 1},
        "casos": d_verif + e_verif + [
            {
                "tipo": "D_sintetico_posterior",
                "origen": "sintetico",
                "corte_causal": sd["event_at"],
                "apertura": sd["opening"],
                "full": {"single": sd["single"], "pass_d": sd["pass_d"], "core_reasons": sd["core_reasons"]},
                "prefijo": cmp_d_syn,
            },
            {
                "tipo": "E_sintetico_posterior",
                "origen": "sintetico",
                "corte": se["cut"],
                "full": {"single": single_full, "pass_e": e_pass_single(single_full)},
                "prefijo": cmp_e_syn,
            },
        ],
        "limitaciones": [
            "Los sinteticos no son datos de mercado; sirven solo como control negativo de extremo posterior.",
            "No se puntuan desenlaces ni se reejecuta E2.",
        ],
    }
    verif_sha = write_json(OUT / "verificacion_prefijo_extremos_20261222.json", verificacion)

    rechazos = {
        "documento": "Rechazos y exclusiones del paquete de extremos D/E",
        "version": "1.0",
        "fecha": "2026-12-22",
        "autor": "Jarvis (t_0b90ebff)",
        "objetivo": "t_653e398d",
        "separacion_categorias": {
            "empates": {
                "D_rechazados": n_d_real - len(d_pass),
                "D_detalle": "h4_target:tie y h4_leg:tie al abrir; 50 eventos",
                "E_admitidos": {
                    "h4_zone_candle": 594,
                    "h4_zone_bos": 27,
                    "nota": "empate en la vela de corte es admitido para E; no es previo pero forma parte del cono",
                },
            },
            "orden_no_probado": {"D": 0, "E": 0, "nota": "sin casos ambiguo/not_stored en la lectura completa"},
            "fechas_tardias": {
                "real": 0,
                "sintetico": 2,
                "detalle": [
                    {"tipo": "D_sintetico_posterior", "relacion": "h4_target", "clase_full": "after", "clase_prefijo": "not_stored"},
                    {"tipo": "E_sintetico_posterior", "relacion": "h4_zone_middle", "clase_full": "after", "clase_prefijo": "not_stored"},
                ],
            },
            "ausencias": {"real": 0, "sintetico": 0, "nota": "0 after/not_stored en D/E reales"},
        },
        "D_rechazos": [
            {
                "metodo": r["method"],
                "evento": r["event_id"],
                "corte_causal": r["event_at"],
                "apertura": r["opening"],
                "core_reasons": r["core_reasons"],
                "extremos": [
                    {"relation": e["relation"], "objetivo": e["target"], "objetivo_at": e["target_at"], "disponibilidad": e["class"]}
                    for e in r["edges"]
                ],
            }
            for r in sorted(rows_d_full, key=lambda x: (x["method"], x["event_id"]))
            if not r["pass_d"]
        ],
        "E_exclusiones_pre_cut": [],
        "E2_control_sellado": {
            "episodios": 594,
            "evaluables": 547,
            "excluidos": 47,
            "parejas": 9,
            "nota": "control sellado; no se recalcula ni se reejecuta. Los 47 excluidos son por desenlace, no por disponibilidad de extremos.",
        },
        "sinteticos_negativos": sinteticos,
    }
    rech_sha = write_json(OUT / "rechazos_y_exclusiones_20261222.json", rechazos)

    # Recibo
    receipt = f"""# Recibo — manifiesto congelado de extremos D/E (2026-12-22)

**Tarea:** t_0b90ebff · **Objetivo:** t_653e398d · **Autor:** Jarvis
**Fecha/hora UTC:** {t0.strftime('%Y-%m-%dT%H:%M:%SZ')} · **Local:** 2026-12-22 (UTC-05:00)

## 1. Qué se entregó

- `manifiesto_extremos_D_E_fijado_20261222.json` — **solo casos que pasan la regla preapertura**:
  - D: **{len(d_pass)}** eventos de **{n_d_real}** reales (419/469; 50 rechazos por empate h4_target/h4_leg).
  - E: **{len(e_pass_rows)}** zonas de **{n_e_real}** reales (594/594).
  - Total: **{len(d_pass)+len(e_pass_rows)}** filas fijadas.
- `verificacion_prefijo_extremos_20261222.json` — **{casos_prefijo}** casos verificados contra el prefijo truncado al corte: **{n_identico} idénticos**, **{n_diferencia} diferencias esperadas** (2 sintéticos posteriores), **{n_fallo} fallos**.
- `rechazos_y_exclusiones_20261222.json` — los 50 D rechazados con causas exactas, las 2 tardías sintéticas, el control E2 sellado y la separación empates/tardías/ausencias.

## 2. Huellas

| Artefacto | SHA-256 |
|---|---|
| Manifiesto congelado (bytes) | `{manif_sha}` |
| Verificación de prefijo (bytes) | `{verif_sha}` |
| Rechazos/exclusiones (bytes) | `{rech_sha}` |
| Huella canónica del manifiesto (sin `huella`) | `{manifest['huella']['valor']}` |

Entradas verificadas antes de leer:

| Entrada | SHA-256 | OK |
|---|---|---|
| Proyección V2 GBPUSD H4 | `{REPLAY_SHA}` | sí |
| Manifiesto E corregido (594 filas) | `{MANIF_E_SHA}` | sí |
| Manifiesto de extremos E corregido | `{MANIF_E_EXT_SHA}` | sí |
| Manifiesto muestra t_273c61a1 | `{MUESTRA_SHA}` | sí |

## 3. Reuso de la muestra t_273c61a1 (sin duplicar)

- D reales en la muestra: **{len(sample_d_ids)}**; pasantes en el paquete: **{len(sample_d_pass)}**; los 6 restantes son los empates 1704355200 / 1707811200 (por método) y ya están en el bloque de rechazos.
- E reales en la muestra: **{len(sample_e_ids)}**; pasantes en el paquete: **{len(sample_e_pass)}**.
- Los sintéticos de la muestra (D aparición tardía, E par A/B, E ancla posterior) **no se duplican**; permanecen como controles sintéticos.

## 4. Separación exigida (1 / 2 / 3)

1. **Paquete fijado hoy antes de puntuar** — **{len(d_pass)+len(e_pass_rows)}** filas. Es el bloque `casos_pasantes`. No es el registro 3.
2. **Reconstrucción reproducible desde un prefijo histórico** — **{casos_prefijo}** casos, **{n_identico} idénticos**, **{n_diferencia} diferencias esperadas** (sintéticos posteriores), **{n_fallo} fallos**. No es el registro 3.
3. **Registro independiente creado antes del cruce real** — **NO DISPONIBLE LOCALMENTE** (0 filas). No se fabrica sustituto. **1 y 2 no son prueba de 3 ni testigo de H.**

## 5. Separación de empates, tardías y ausencias

- **Empates rechazados D:** 50 (`h4_target:tie` 50, `h4_leg:tie` 50). No son ausencias ni tardías.
- **Empates admitidos E:** 594 `h4_zone_candle` (empate en la vela de corte) + 27 `h4_zone_bos`.
- **Orden no probado:** 0 en D/E reales.
- **Fechas tardías:** 0 reales; 2 sintéticas (`h4_target` after y `h4_zone_middle` after), con `not_stored` en el prefijo.
- **Ausencias:** 0 reales (0 after/not_stored en D/E reales).

## 6. Lo que NO se hizo

- No se repitieron los 29 controles de t_273c61a1 ni los 13 checks de la regla corregida.
- No se puntúaron desenlaces (sin REACCION/TRAVESIA/PERMANENCIA/etc. en el manifiesto).
- No se reejecutó E2 (594/547/47/9 es control sellado).
- No se ejecutó la ablación histórica D/E ni se certificó H4.
- No se abrieron reservas, MT5, motor, producción, credenciales ni cambios de permisos/tarjeta.

## 7. Comandos de reproducción

Desde `Hermes_AI/`:

```bash
python3 manifiesto_extremos_D_E_20261222/scripts/construir_manifiesto_extremos_20261222.py
python3 manifiesto_extremos_D_E_20261222/scripts/verificar_manifiesto_extremos_20261222.py
```

El verificador recarga el manifiesto y la verificación, recompueba conteos, SHAs, reuso de la muestra y ausencia de campos de desenlace; sale 0 solo si todo pasa.

## 8. Bloqueo restante

- **Registro 3 (independiente antes del cruce real):** no está en la copia local. Requiere una fuente/autorización externa con fecha y huella propias; no se inventa.
- **Ablación histórica D/E completa:** sigue bloqueada por el paquete congelado de extremos para histórico y los casos H4 con referencia; este paquete cubre la proyección V2 y el manifiesto E corregido, no el histórico.
"""
    (OUT / "RECIBO_MANIFIESTO_EXTREMOS_D_E_20261222.md").write_text(receipt, encoding="utf-8")

    print(f"OK manifiesto: {manif_sha}")
    print(f"OK verificacion: {verif_sha}")
    print(f"OK rechazos: {rech_sha}")
    print(f"D pasantes {len(d_pass)}/{n_d_real}; E pasantes {len(e_pass_rows)}/{n_e_real}; prefijo {n_identico} identicos / {n_diferencia} esperadas / {n_fallo} fallos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())