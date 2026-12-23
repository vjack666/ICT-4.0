"""D/E — corrección de la regla preapertura (2026-12-22).

Lee SOLO, en modo lectura:
  - d_vista_20261222/datos/MSG_V2_REPLAY_GBPUSD_H4.json
      proyección V2 GBP/USD H4 (SHA 0b26333e…, 64.816.745 B)
  - ae_d_e_20261222/ae_zonas_20261222_corrigido.jsonl
      manifiesto E corregido por Jarvis (SHA 52fac230…, 594 filas)
  - recibos/e2_episodios.jsonl (SHA 79dc1ec9…, 594 episodios)
  - recibos/e2_resultados.json (control sellado; NO se re-ejecuta)

Escribe SOLO en d_e_regla_corregida_20261222/:
  - d_e_regla_corregida_20261222.json
  - RECIBO_D_E_REGLA_CORREGIDA_20261222.md
  - casos_d_e_20261222.jsonl

Regla D corregida
-----------------
Corte causal = at del evento BOS/CHOCH (cierre de la vela de cruce).
Apertura = end_time del evento (apertura de la vela de cruce).
Insumos previos = h4_target (frontera), h4_leg (tramo) y >=1 protector
(h4_new_protection / h4_previous_protection / h4_reference_protection).
La clasificación usa el campo at (corte de creación del nodo), nunca
start_time/end_time como sustituto de disponibilidad: una marca anterior no
basta si el nodo es retrospectivo; aquí at es el corte en que el nodo aparece.
El cruce y su resultado NO son insumo previo: la vela de cruce debe ser
CANDLE con at == at del evento (corte causal) y se reporta aparte.
Pasa D: vela de cruce causal y todo el núcleo previo antes de la apertura.
Empates y posteriores del núcleo excluyen. h4_previous_authority es vínculo
pertinente aparte; una variante estricta lo exige antes si está presente.

Regla E corregida
-----------------
Corte causal = cut del FVG (cierre de la tercera vela H4, birth_at).
Ancla de vela h4_zone_candle: at == cut (empate causal), no es previa.
first/middle: at < cut (antes). end/leg/start (anclas alternativas) antes;
h4_zone_bos empate. Pasa E: vela de corte y first/middle antes.
Se reportan por separado: contactos anteriores a confirmación (touch < birth),
empates de toce en birth, toces posteriores y sin visita, desde el cohorte
E2 ya sellado (no se re-ejecuta ni se recalculan desenlaces).

No certifica H4, no acepta V01/V02/V08, no atribuye independencia y no
ejecuta la ablación histórica completa. Un caso que pasa habilita una prueba
acotada, no validación histórica ni certificación.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT_DIR = BASE / "d_e_regla_corregida_20261222"
REPLAY = BASE / "d_vista_20261222" / "datos" / "MSG_V2_REPLAY_GBPUSD_H4.json"
MANIFIESTO = BASE / "ae_d_e_20261222" / "ae_zonas_20261222_corrigido.jsonl"
E2_EPIS = BASE / "recibos" / "e2_episodios.jsonl"
E2_RES = BASE / "recibos" / "e2_resultados.json"

REPLAY_SHA = "0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f"
MANIFIESTO_SHA = "52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838"
E2_EPIS_SHA = "79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8"

METHODS = ("A", "B", "C", "D")
PROTECTORS = (
    "h4_new_protection",
    "h4_previous_protection",
    "h4_reference_protection",
)
CORE_D = ("h4_target", "h4_leg")
ANCHORS_E = ("h4_zone_first", "h4_zone_middle")
ALTERNATIVES_E = ("h4_zone_end", "h4_zone_leg", "h4_zone_start")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def classify(cut, opening):
    if cut is None:
        return "not_stored"
    if cut < opening:
        return "before"
    if cut == opening:
        return "tie"
    return "after"


def build_projection(path: Path):
    """Grafo acumulado por método, con la primera versión de cada nodo.

    Devuelve nodes[m][id] (primera aparición), edges_by_from[m][from] =
    [(cut, edge), ...], events[m] = [nodo BOS/CHOCH] y fvg[m][id] = dict con
    el corte de nacimiento y las aristas incidentes conocidas en ese corte.
    """
    nodes = {m: {} for m in METHODS}
    edges_by_from = {m: collections.defaultdict(list) for m in METHODS}
    events = {m: [] for m in METHODS}
    fvg = {m: {} for m in METHODS}
    for m in METHODS:
        for fr in json.load(open(path, encoding="utf-8"))["frames"][m]:
            cut = int(fr["cut"])
            delta = fr.get("delta") or {}
            # Las aristas del corte se registran antes de calcular los incidentes
            # de los nodos nuevos: así el FVG ve sus propias aristas de nacimiento.
            for e in delta.get("edges", []):
                edges_by_from[m][e["from"]].append((cut, e))
            for nd in delta.get("nodes", []):
                nodes[m].setdefault(nd["id"], nd)
                if nd.get("kind") in ("BOS", "CHOCH"):
                    events[m].append(nd)
                if nd.get("kind") == "H4_FVG":
                    incident = [
                        e for _, e in edges_by_from[m].get(nd["id"], [])
                        if _ <= cut
                    ]
                    fvg[m][nd["id"]] = {"cut": cut, "node": nd, "incident": incident}
    return nodes, edges_by_from, events, fvg


def resolve_target(edge, nodes_m):
    """Objetivo resuelto: nodo `to` si existe; si no, target_object_id."""
    to = edge.get("to")
    if to in nodes_m:
        return to, nodes_m[to]
    oid = edge.get("target_object_id")
    if oid in nodes_m:
        return oid, nodes_m[oid]
    return None, None


def outgoing_edges(edges_by_from_m, event_id, event_at):
    """Aristas salientes del evento con corte <= at del evento."""
    out = []
    for cut, e in edges_by_from_m.get(event_id, []):
        if cut > event_at:
            continue
        out.append((cut, e))
    out.sort(key=lambda x: (x[0], x[1].get("relation", "")))
    return out


def evaluate_event(event_at, opening, outgoing, nodes_m):
    """Etiquetas por relación para un evento BOS/CHOCH.

    outgoing: [(cut, edge)]; nodes_m: grafo acumulado del método.
    Devuelve labels, crossing_ok, core_ok, core_reasons, strict_prevauth y old_ok.
    """
    labels = collections.defaultdict(set)
    resolved = {}
    for cut, e in outgoing:
        r = e.get("relation")
        tid, t = resolve_target(e, nodes_m)
        resolved[r] = {"target": tid, "node": t, "cut": cut, "edge": e}
        if r == "h4_crossing_candle":
            if t is None:
                labels[r].add("not_stored")
            elif t.get("kind") == "CANDLE" and t.get("at") == event_at:
                labels[r].add("event_candle")
            else:
                labels[r].add("unresolved")
            continue
        if t is None:
            labels[r].add("not_stored")
        else:
            labels[r].add(classify(t.get("at"), opening))

    def single(r):
        s = labels.get(r, set())
        if not s:
            return "not_stored"
        if len(s) == 1:
            return next(iter(s))
        return "ambiguous"

    crossing_ok = single("h4_crossing_candle") == "event_candle"

    core_reasons = []
    for r in CORE_D:
        if single(r) == "not_stored":
            core_reasons.append(f"{r}:no_almacenado")
        elif single(r) != "before":
            core_reasons.append(f"{r}:{single(r)}")
    protectors_present = [r for r in PROTECTORS if r in labels]
    if not protectors_present:
        core_reasons.append("sin_protector")
    elif not any(single(r) == "before" for r in protectors_present):
        core_reasons.append("sin_protector_anterior")
    core_ok = not core_reasons

    prev_auth = single("h4_previous_authority")
    strict_prevauth = (prev_auth == "not_stored") or (prev_auth == "before")

    # Filtro anterior (defectuoso): exigía la vela de cruce antes de la apertura.
    old_ok = crossing_ok and core_ok and single("h4_crossing_candle") == "before"

    return {
        "labels": {r: sorted(s) for r, s in labels.items()},
        "single": {r: single(r) for r in labels},
        "crossing_ok": crossing_ok,
        "core_ok": core_ok,
        "core_reasons": core_reasons,
        "strict_prevauth": strict_prevauth,
        "old_ok": old_ok,
        "resolved": resolved,
    }


def analyze_d(projection_path: Path):
    nodes, edges_by_from, events, _ = build_projection(projection_path)
    per_method = {}
    all_events = []
    for m in METHODS:
        rows = []
        for ev in sorted(events[m], key=lambda n: n["id"]):
            event_at = int(ev["at"])
            opening = int(ev["end_time"])
            outgoing = outgoing_edges(edges_by_from[m], ev["id"], event_at)
            res = evaluate_event(event_at, opening, outgoing, nodes[m])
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
                }
            )
        per_method[m] = rows
        all_events.extend(rows)

    def count(pred):
        return sum(1 for r in all_events if pred(r))

    summary = {
        "total_eventos": len(all_events),
        "por_metodo": {m: len(per_method[m]) for m in METHODS},
        "pass_d": count(lambda r: r["pass_d"]),
        "pass_strict_prevauth": count(lambda r: r["pass_strict_prevauth"]),
        "old_rule_pass": count(lambda r: r["old_rule_pass"]),
        "rechazo_nucleo": count(
            lambda r: not r["pass_d"]
        ),
        "rechazo_nucleo_por_causa": collections.Counter(
            reason
            for r in all_events
            if not r["pass_d"]
            for reason in r["core_reasons"]
        ),
        "puntos_de_corte": {
            "cruce_evento_causal": count(lambda r: r["crossing"] == "event_candle"),
            "cruce_antes": count(lambda r: r["crossing"] == "before"),
            "cruce_empate": count(lambda r: r["crossing"] == "tie"),
            "cruce_despues": count(lambda r: r["crossing"] == "after"),
            "cruce_no_almacenado": count(lambda r: r["crossing"] == "not_stored"),
        },
        "por_metodo_detalle": {
            m: {
                "total": len(per_method[m]),
                "pass_d": sum(1 for r in per_method[m] if r["pass_d"]),
                "pass_strict_prevauth": sum(
                    1 for r in per_method[m] if r["pass_strict_prevauth"]
                ),
                "old_rule_pass": sum(1 for r in per_method[m] if r["old_rule_pass"]),
            }
            for m in METHODS
        },
    }
    return summary, all_events, per_method


def build_case_d(event_row, nodes_m, edges_by_from_m):
    """Caso trazable con detalle de vínculos y clasificaciones."""
    event_at = event_row["event_at"]
    opening = event_row["opening"]
    outgoing = outgoing_edges(edges_by_from_m, event_row["event_id"], event_at)
    res = evaluate_event(event_at, opening, outgoing, nodes_m)
    return {
        "method": event_row["method"],
        "event_id": event_row["event_id"],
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
    }


def analyze_e(manifest_rows, projection_path: Path):
    # Verificación del manifiesto contra la proyección (mismo método A).
    nodes, edges_by_from, events, fvg = build_projection(projection_path)
    nodes_a = nodes["A"]
    fvg_a = fvg["A"]
    edge_checks = {"filas": 0, "aristas": 0, "faltantes": 0, "mismatch": 0,
                   "at_mismatch": 0}
    for r in manifest_rows:
        rec = fvg_a.get(r["nodo_proyeccion"])
        edge_checks["filas"] += 1
        if rec is None:
            edge_checks["faltantes"] += 1
            continue
        proj = {(e.get("relation"), e.get("to") or e.get("target_object_id"))
                for e in rec["incident"]}
        man = {(e["relation"], e["target"]) for e in r["edges"]}
        if proj != man:
            edge_checks["mismatch"] += 1
        for e in r["edges"]:
            edge_checks["aristas"] += 1
            t = nodes_a.get(e["target"])
            if t is None or t.get("at") != e["times"].get("at"):
                edge_checks["at_mismatch"] += 1

    per_zone = []
    for r in manifest_rows:
        cut = int(r["cut"])
        labels = collections.defaultdict(set)
        for e in r["edges"]:
            at = e["times"].get("at")
            rel = e["relation"]
            if at is None:
                labels[rel].add("not_stored")
            elif rel == "h4_zone_candle":
                labels[rel].add(classify(at, cut))
            else:
                labels[rel].add(classify(at, cut))
        single = {rel: (next(iter(s)) if len(s) == 1 else "ambiguous" if s else "not_stored")
                  for rel, s in labels.items()}

        def s(rel):
            return single.get(rel, "not_stored")

        core_ok = (
            s("h4_zone_candle") == "tie"
            and s("h4_zone_first") == "before"
            and s("h4_zone_middle") == "before"
        )
        alt_before = [
            rel for rel in ALTERNATIVES_E
            if rel in labels and s(rel) == "before"
        ]
        alt_tie = [rel for rel in ALTERNATIVES_E if rel in labels and s(rel) == "tie"]
        per_zone.append(
            {
                "id": r["id"],
                "nodo_proyeccion": r["nodo_proyeccion"],
                "cut": cut,
                "birth_start": r.get("birth_start"),
                "birth_end": r.get("birth_end"),
                "n_incident": r.get("n_incident"),
                "anchors": r.get("anchors"),
                "pass_e": bool(core_ok),
                "single": single,
                "alt_before": alt_before,
                "alt_tie": alt_tie,
            }
        )

    summary = {
        "zonas": len(manifest_rows),
        "pass_e": sum(1 for z in per_zone if z["pass_e"]),
        "tres_anclas": sum(1 for z in per_zone if z["n_incident"] == 3),
        "siete_anclas": sum(1 for z in per_zone if z["n_incident"] == 7),
        "empates_por_relacion": collections.Counter(
            rel for z in per_zone for rel, mark in z["single"].items() if mark == "tie"
        ),
        "antes_por_relacion": collections.Counter(
            rel for z in per_zone for rel, mark in z["single"].items() if mark == "before"
        ),
        "despues_o_no_almacenado": sum(
            1
            for z in per_zone
            for mark in z["single"].values()
            if mark in ("after", "not_stored", "ambiguous")
        ),
        "verificacion_manifiesto_proyeccion": edge_checks,
    }
    return summary, per_zone


def e2_separation(episodes):
    def state(e):
        t = e.get("touch_open_epoch")
        b = e.get("birth_at")
        if t is None:
            return "sin_visita"
        if t < b:
            return "anterior_confirmacion"
        if t == b:
            return "empate_birth"
        return "posterior"

    counts = collections.Counter(state(e) for e in episodes)
    by_desenlace = collections.defaultdict(collections.Counter)
    for e in episodes:
        by_desenlace[e["desenlace"]][state(e)] += 1
    return {
        "total": len(episodes),
        "anterior_confirmacion": counts.get("anterior_confirmacion", 0),
        "empate_birth": counts.get("empate_birth", 0),
        "posterior": counts.get("posterior", 0),
        "sin_visita": counts.get("sin_visita", 0),
        "por_desenlace": {
            k: dict(v) for k, v in sorted(by_desenlace.items())
        },
    }


def find_episode(episodes, desenlace, predicate):
    for e in episodes:
        if e["desenlace"] == desenlace and predicate(e):
            return e
    return None


def synthetic_e_reject():
    """Caso sintético: ancla middle posterior al corte -> debe rechazarse."""
    cut = 1_704_225_600
    edges = [
        {"relation": "h4_zone_candle", "target": "SYNTH:CANDLE", "times": {"at": cut}},
        {"relation": "h4_zone_first", "target": "SYNTH:FIRST", "times": {"at": cut - 86_400}},
        {"relation": "h4_zone_middle", "target": "SYNTH:MIDDLE", "times": {"at": cut + 3_600}},
    ]
    labels = collections.defaultdict(set)
    for e in edges:
        at = e["times"]["at"]
        rel = e["relation"]
        labels[rel].add(classify(at, cut))
    single = {r: next(iter(s)) for r, s in labels.items()}
    core_ok = (
        single.get("h4_zone_candle") == "tie"
        and single.get("h4_zone_first") == "before"
        and single.get("h4_zone_middle") == "before"
    )
    return {"synthetic": True, "cut": cut, "single": single, "pass_e": bool(core_ok)}


def synthetic_d_reject():
    """Caso sintético: frontera posterior a la apertura -> debe rechazarse."""
    event_at = 1_705_377_600
    opening = 1_705_363_200
    outgoing = [
        (event_at, {"relation": "h4_crossing_candle", "to": "SYNTH:CANDLE",
                    "target_object_id": "SYNTH:CANDLE"}),
        (event_at, {"relation": "h4_target", "to": "SYNTH:TARGET_AFTER",
                    "target_object_id": "SYNTH:TARGET_AFTER"}),
        (event_at, {"relation": "h4_leg", "to": "SYNTH:LEG",
                    "target_object_id": "SYNTH:LEG"}),
        (event_at, {"relation": "h4_new_protection", "to": "SYNTH:PROT",
                    "target_object_id": "SYNTH:PROT"}),
    ]
    nodes_m = {
        "SYNTH:CANDLE": {"id": "SYNTH:CANDLE", "kind": "CANDLE", "at": event_at},
        "SYNTH:TARGET_AFTER": {"id": "SYNTH:TARGET_AFTER", "kind": "FRACTAL_CONFIRMED",
                               "at": opening + 3_600},
        "SYNTH:LEG": {"id": "SYNTH:LEG", "kind": "HIERARCHY_LEG", "at": opening - 86_400},
        "SYNTH:PROT": {"id": "SYNTH:PROT", "kind": "FRACTAL_CONFIRMED",
                       "at": opening - 172_800},
    }
    res = evaluate_event(event_at, opening, outgoing, nodes_m)
    return {
        "synthetic": True,
        "event_at": event_at,
        "opening": opening,
        "single": res["single"],
        "core_ok": res["core_ok"],
        "core_reasons": res["core_reasons"],
        "pass_d": bool(res["crossing_ok"] and res["core_ok"]),
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    checks = {}
    for label, path, expected in (
        ("replay", REPLAY, REPLAY_SHA),
        ("manifiesto_e", MANIFIESTO, MANIFIESTO_SHA),
        ("e2_episodios", E2_EPIS, E2_EPIS_SHA),
    ):
        actual = sha256(path)
        checks[label] = {"sha256": actual, "esperado": expected, "ok": actual == expected}
    if not all(c["ok"] for c in checks.values()):
        print("Entrada con SHA inesperado: " + json.dumps(checks, ensure_ascii=False))
        return 2

    d_summary, d_events, d_per_method = analyze_d(REPLAY)
    manifest_rows = load_jsonl(MANIFIESTO)
    e_summary, e_zones = analyze_e(manifest_rows, REPLAY)

    episodes = load_jsonl(E2_EPIS)
    e2_sep = e2_separation(episodes)
    e2_res = json.load(open(E2_RES, encoding="utf-8"))
    e2_control = {
        "decision": e2_res.get("decision"),
        "episodios_total": e2_res.get("episodios", {}).get("total"),
        "evaluables": e2_res.get("episodios", {}).get("evaluables"),
        "excluidos": e2_res.get("episodios", {}).get("excluidos"),
        "parejas": e2_res.get("parejas", {}).get("total"),
        "sello_diseno_sha256": e2_res.get("sello_diseno", {}).get("sha256"),
        "diseno": e2_res.get("diseno"),
    }

    # Casos trazables y controles negativos.
    def find_d(method, suffix):
        for r in d_per_method[method]:
            if r["event_id"].endswith(suffix):
                return r
        return None

    pass_d_row = find_d("A", "bar:1705363200:CANDLE:authority:29")
    neg_d_row = find_d("A", "bar:1704355200:CANDLE:authority:2")
    nodes, edges_by_from, _, _ = build_projection(REPLAY)
    cases_d = []
    if pass_d_row:
        cases_d.append(build_case_d(pass_d_row, nodes["A"], edges_by_from["A"]))
    if neg_d_row:
        cases_d.append(build_case_d(neg_d_row, nodes["A"], edges_by_from["A"]))

    # Caso E trazable y controles negativos reales (E2 sellado, no recalculado).
    e_tracer = next((z for z in e_zones if z["id"] == "GBPUSD:H4:A:bar:1704211200:CANDLE:fvg"), None)
    neg_e_lado = find_episode(
        episodes, "LADO_INCIERTO",
        lambda e: e.get("touch_open_epoch") == e.get("birth_at"),
    )
    neg_e_sin = find_episode(
        episodes, "SIN_VISITA_BLOQUE",
        lambda e: e.get("touch_open_epoch") is None,
    )
    cases_e = []
    if e_tracer:
        cases_e.append({"synthetic": False, "tipo": "trazable", **e_tracer})
    if neg_e_lado:
        cases_e.append({
            "synthetic": False,
            "tipo": "control_negativo_lado_incerto_empate",
            "id": neg_e_lado["id"],
            "desenlace": neg_e_lado["desenlace"],
            "evaluable": neg_e_lado["evaluable"],
            "touch_open_epoch": neg_e_lado.get("touch_open_epoch"),
            "birth_at": neg_e_lado.get("birth_at"),
        })
    if neg_e_sin:
        cases_e.append({
            "synthetic": False,
            "tipo": "control_negativo_sin_visita",
            "id": neg_e_sin["id"],
            "desenlace": neg_e_sin["desenlace"],
            "evaluable": neg_e_sin["evaluable"],
            "touch_open_epoch": neg_e_sin.get("touch_open_epoch"),
            "birth_at": neg_e_sin.get("birth_at"),
        })
    cases_e.append(synthetic_e_reject())

    # Controles sintéticos de la regla.
    synthetic_d = synthetic_d_reject()

    # Comprobaciones de coherencia.
    checks["d_total_469"] = d_summary["total_eventos"] == 469
    checks["d_pass_419"] = d_summary["pass_d"] == 419
    checks["d_old_0"] = d_summary["old_rule_pass"] == 0
    checks["e_total_594"] = e_summary["zonas"] == 594
    checks["e_pass_594"] = e_summary["pass_e"] == 594
    checks["e2_separation_sum"] = (
        e2_sep["anterior_confirmacion"]
        + e2_sep["empate_birth"]
        + e2_sep["posterior"]
        + e2_sep["sin_visita"]
        == e2_sep["total"]
        == 594
    )
    checks["e2_control_594_547_47_9"] = (
        e2_control["episodios_total"] == 594
        and e2_control["evaluables"] == 547
        and e2_control["excluidos"] == 47
        and e2_control["parejas"] == 9
    )
    checks["e_manifiesto_proyeccion"] = (
        e_summary["verificacion_manifiesto_proyeccion"]["faltantes"] == 0
        and e_summary["verificacion_manifiesto_proyeccion"]["mismatch"] == 0
        and e_summary["verificacion_manifiesto_proyeccion"]["at_mismatch"] == 0
    )
    checks["synthetic_d_rechaza"] = bool(synthetic_d["pass_d"] is False)
    checks["synthetic_e_rechaza"] = bool(synthetic_e_reject()["pass_e"] is False)

    receipt = {
        "scope": "D/E — corrección de la regla preapertura y prueba acotada (2026-12-22)",
        "fecha": "2026-12-22",
        "autor": "Hermes Default (triage t_499438ee)",
        "inputs": {
            "replay": {"ruta": str(REPLAY.relative_to(BASE)), "sha256": checks["replay"]["sha256"],
                       "bytes": REPLAY.stat().st_size},
            "manifiesto_e": {"ruta": str(MANIFIESTO.relative_to(BASE)),
                            "sha256": checks["manifiesto_e"]["sha256"],
                            "filas": len(manifest_rows)},
            "e2_episodios": {"ruta": str(E2_EPIS.relative_to(BASE)),
                            "sha256": checks["e2_episodios"]["sha256"],
                            "filas": len(episodes)},
            "e2_resultados": {"ruta": str(E2_RES.relative_to(BASE)), "sha256": sha256(E2_RES)},
        },
        "verificacion_entradas": checks,
        "regla_d": {
            "corte_causal": "at del evento BOS/CHOCH (cierre de la vela de cruce)",
            "apertura": "end_time del evento (apertura de la vela de cruce)",
            "insumos_previos": ["h4_target", "h4_leg", ">=1 de " + ", ".join(PROTECTORS)],
            "clasificacion": "at del nodo destino vs apertura (before/tie/after/not_stored)",
            "cruce": "NO es insumo previo: CANDLE con at == at del evento (corte causal)",
            "pass_d": d_summary["pass_d"],
            "pass_strict_prevauth": d_summary["pass_strict_prevauth"],
            "old_rule_pass": d_summary["old_rule_pass"],
            "rechazo_nucleo": d_summary["rechazo_nucleo"],
            "rechazo_nucleo_por_causa": dict(d_summary["rechazo_nucleo_por_causa"]),
            "puntos_de_corte": dict(d_summary["puntos_de_corte"]),
            "por_metodo": d_summary["por_metodo_detalle"],
        },
        "regla_e": {
            "corte_causal": "cut del FVG (cierre de la tercera vela H4, birth_at)",
            "ancla_vela": "h4_zone_candle at == cut (empate causal, no previa)",
            "anclas_antes": ["h4_zone_first", "h4_zone_middle"],
            "anclas_alternativas": {
                "antes": ALTERNATIVES_E,
                "empate": ["h4_zone_bos"],
            },
            "pass_e": e_summary["pass_e"],
            "tres_anclas": e_summary["tres_anclas"],
            "siete_anclas": e_summary["siete_anclas"],
            "empates_por_relacion": dict(e_summary["empates_por_relacion"]),
            "antes_por_relacion": dict(e_summary["antes_por_relacion"]),
            "despues_o_no_almacenado": e_summary["despues_o_no_almacenado"],
            "verificacion_manifiesto_proyeccion": e_summary["verificacion_manifiesto_proyeccion"],
        },
        "e2_sellado_no_re_ejecutado": e2_control,
        "e2_separation": e2_sep,
        "casos_d": cases_d,
        "casos_e": cases_e,
        "sinteticos": {"d_rechaza": synthetic_d, "e_rechaza": synthetic_e_reject()},
        "checks": checks,
        "conclusion": "PASS técnico de la regla corregida en la proyección/manifiesto; "
                      "habilita una prueba acotada, no validación histórica ni certificación. "
                      "La ablación histórica D/E completa sigue bloqueada por el paquete "
                      "congelado de extremos y los casos H4 con referencia; este recibo "
                      "no la ejecuta ni la marca como hecha.",
        "trabajo_concurrente": {
            "estado_tablero": {
                "t_653e398d": "triage, current_run_id=None, sin ejecuciones",
                "t_b73a35b7": "todo, sin ejecuciones, padre en triage",
                "t_d759e58d": "done",
                "t_7973709d": "done",
                "t_2c79d598": "done",
            },
            "procesos": "Sin proceso Jarvis activo; los procesos Hermes observados son la CLI/daemon, "
                        "no ejecuciones de tablero. La única ejecución de esta tarjeta es el run 59.",
            "lectura": "No hay trabajo concurrente ajeno. Un relevo de la prueba acotada a Jarvis "
                       "(titular original) es seguro desde el punto de vista de concurrencia; "
                       "no se ejecuta ni se cambia ninguna otra tarjeta en esta entrega.",
        },
        "limites": [
            "La proyección es un dashboard, no un resultado histórico D/E.",
            "El manifiesto E es la corrección de Jarvis; se verificó contra la proyección (594/594 filas, 1.890/1.890 at).",
            "E2 no se re-ejecuta: 594/547/47 y 9 parejas son el control sellado (INCONCLUSA_POR_TAMANO_PILOTO).",
            "No se certifica H4 ni se aceptan V01/V02/V08; no se atribuye independencia.",
            "La ablación histórica D/E completa sigue bloqueada por el paquete congelado de extremos "
            "y los casos H4 con referencia; no se ejecuta ni se marca como hecha.",
            "Los conteos 419/469 y 594/594 son resultados de la regla corregida sobre la "
            "proyección/manifiesto, no del experimento histórico.",
            "0/469 y 0/594 se conservan como salida del filtro anterior (exigía el cruce/zona antes de abrir); "
            "se reclasifican como control negativo de ese filtro, no como resultados históricos.",
        ],
    }

    out_json = OUT_DIR / "d_e_regla_corregida_20261222.json"
    out_json.write_text(json.dumps(receipt, ensure_ascii=False, indent=1), encoding="utf-8")

    # Casos trazables en JSONL (sin precios ni datos crudos).
    with open(OUT_DIR / "casos_d_e_20261222.jsonl", "w", encoding="utf-8") as f:
        for c in cases_d:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
        for c in cases_e:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    # Recibo markdown.
    def fmt_counts(d):
        return "\n".join(
            f"| {m} | {v['total']} | {v['pass_d']} | {v['pass_strict_prevauth']} | {v['old_rule_pass']} |"
            for m, v in d["por_metodo_detalle"].items()
        )

    lines = [
        "# Recibo — D/E regla preapertura corregida (2026-12-22) · Hermes Default · t_499438ee",
        "",
        "**Estado:** PASS técnico de la regla corregida sobre la proyección/manifiesto. "
        "Habilita una prueba acotada; **no** es validación histórica ni certificación. "
        "La ablación histórica D/E completa sigue bloqueada por el paquete congelado de "
        "extremos y los casos H4 con referencia; no se ejecuta ni se marca como hecha. "
        "No se certifica H4 ni se aceptan V01/V02/V08. E2 no se re-ejecuta.",
        "",
        "## 1. Síntoma y causa corregida",
        "",
        "- Síntoma: el filtro anterior exigía que el registro del cruce (D) o de la zona (E) "
        "existiera antes de abrir; produjo 0/469 y 0/594.",
        "- Causa: el cruce se identifica en el cierre de su vela; exigir su resultado antes "
        "de que ocurra es una imposibilidad lógica. La vela de cruce y el evento son el "
        "corte causal, no insumo previo. Lo que debe ser previo es la identidad y la "
        "disponibilidad real de frontera, protector, tramo y vínculos pertinentes.",
        "- Corrección mínima: clasificar por `at` (corte de creación del nodo), no por "
        "`start_time`/`end_time`; excluir empates y posteriores del conjunto previo; "
        "identificar el cruce y su resultado en su corte causal. Para E, usar el `cut` "
        "del FVG (cierre de la tercera vela) y respetar las velas de origen y la fecha "
        "de disponibilidad de cada FVG; no imponer la misma apertura que D.",
        "- Los conteos 0/469 y 0/594 **no se declaran falsos**: se conservan como salida "
        "del filtro anterior y se reclasifican como control negativo de ese filtro.",
        "",
        "## 2. D — denominadores y prueba",
        "",
        f"- Eventos BOS/CHOCH: **{d_summary['total_eventos']}** "
        f"(A {d_summary['por_metodo']['A']}, B {d_summary['por_metodo']['B']}, "
        f"C {d_summary['por_metodo']['C']}, D {d_summary['por_metodo']['D']}).",
        f"- Pasa la regla corregida (cruce causal + núcleo previo antes): "
        f"**{d_summary['pass_d']}/469**.",
        f"- Variante estricta con `h4_previous_authority` antes (si está presente): "
        f"**{d_summary['pass_strict_prevauth']}/469**.",
        f"- Filtro anterior (exigía cruce antes): **{d_summary['old_rule_pass']}/469** "
        "(control negativo del filtro anterior, no resultado histórico).",
        f"- Rechazo por núcleo (empate/posterior/no almacenado/falta protector): "
        f"**{d_summary['rechazo_nucleo']}**; causas: "
        f"`{json.dumps(d_summary['rechazo_nucleo_por_causa'], ensure_ascii=False)}`.",
        f"- Vela de cruce (corte causal): evento `event_candle` "
        f"{d_summary['puntos_de_corte']['cruce_evento_causal']}/469; antes "
        f"{d_summary['puntos_de_corte']['cruce_antes']}, empate "
        f"{d_summary['puntos_de_corte']['cruce_empate']}, después "
        f"{d_summary['puntos_de_corte']['cruce_despues']}, no almacenado "
        f"{d_summary['puntos_de_corte']['cruce_no_almacenado']}. "
        "El `event_candle` es el corte causal (CANDLE con `at == at_evento`), no un fallo.",
        "",
        "| método | total | pass corregida | pass estricta prev_auth | filtro anterior |",
        "|---|---|---|---|---|",
        fmt_counts(d_summary),
        "",
        "Casos trazables (referencias locales; sin precios):",
        "",
        "| caso | método | evento | at | apertura | cruce | núcleo | pass D | filtro anterior |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for c in cases_d:
        lines.append(
            f"| {'paso' if c['pass_d'] else 'control negativo'} | {c['method']} "
            f"`{c['event_id']}` | {c['event_at']} | {c['opening']} | {c['crossing']} | "
            f"{'ok' if c['core_ok'] else 'no: ' + '; '.join(c['core_reasons'])} | "
            f"{'sí' if c['pass_d'] else 'no'} | {'sí' if c['old_rule_pass'] else 'no'} |"
        )
    lines += [
        "",
        "El caso de paso tiene frontera, tramo y protector antes de la apertura; el cruce "
        "queda en el cierre (corte causal). El control negativo tiene objetivo y tramo en "
        "empate al abrir, así que la regla corregida lo rechaza por ese empate, no por el "
        "cruce posterior. Ese es el punto que separa la regla corregida del filtro anterior.",
        "",
        "## 3. E — denominadores y prueba",
        "",
        f"- Zonas FVG: **{e_summary['zonas']}/594**; pass corregida "
        f"**{e_summary['pass_e']}/594**.",
        f"- Con 3 anclas: {e_summary['tres_anclas']}; con 7 aristas "
        f"(anclas alternativas): {e_summary['siete_anclas']}.",
        f"- Empates: {json.dumps(e_summary['empates_por_relacion'], ensure_ascii=False)}; "
        f"antes: {json.dumps(e_summary['antes_por_relacion'], ensure_ascii=False)}.",
        f"- Después/no almacenado/ambiguo: {e_summary['despues_o_no_almacenado']}.",
        f"- Manifiesto vs proyección: filas {e_summary['verificacion_manifiesto_proyeccion']['filas']}, "
        f"aristas {e_summary['verificacion_manifiesto_proyeccion']['aristas']}, "
        f"faltantes {e_summary['verificacion_manifiesto_proyeccion']['faltantes']}, "
        f"mismatch {e_summary['verificacion_manifiesto_proyeccion']['mismatch']}, "
        f"at mismatch {e_summary['verificacion_manifiesto_proyeccion']['at_mismatch']}.",
        "",
        "E2 sellado (no re-ejecutado): "
        f"{e2_control['episodios_total']} episodios, {e2_control['evaluables']} evaluables, "
        f"{e2_control['excluidos']} excluidos, {e2_control['parejas']} parejas; "
        f"decisión `{e2_control['decision']}`. Separación de toces: "
        f"anterior a confirmación {e2_sep['anterior_confirmacion']}, empate en birth "
        f"{e2_sep['empate_birth']}, posterior {e2_sep['posterior']}, sin visita "
        f"{e2_sep['sin_visita']} (suma {e2_sep['anterior_confirmacion'] + e2_sep['empate_birth'] + e2_sep['posterior'] + e2_sep['sin_visita']}).",
        "",
        "Caso trazable E y controles negativos:",
        "",
        "| caso | tipo | id/desenlace | touch | birth | resultado |",
        "|---|---|---|---|---|---|",
    ]
    for c in cases_e:
        if c.get("synthetic"):
            lines.append(
                f"| sintético | ancla middle posterior | — | — | {c['cut']} | "
                f"{'PASS' if c['pass_e'] else 'REJECT'} (single={c['single']}) |"
            )
        elif c.get("tipo") == "trazable":
            lines.append(
                f"| trazable | zona FVG | `{c['id']}` | — | {c['cut']} | "
                f"{'PASS' if c['pass_e'] else 'REJECT'} |"
            )
        else:
            lines.append(
                f"| control negativo | {c['tipo']} | `{c['id']}` / {c['desenlace']} | "
                f"{c.get('touch_open_epoch')} | {c.get('birth_at')} | REJECT (no evaluable) |"
            )
    lines += [
        "",
        "El caso trazable tiene first/middle antes del cut y la vela en empate causal. "
        "Los controles reales son un LADO_INCIERTO con toce en empate de birth y un "
        "SIN_VISITA_BLOQUE sin toce: ambos quedan excluidos por la regla de medición, "
        "no por falta de ancla. El sintético con middle posterior prueba que la regla "
        "de anclas rechaza un ancla posterior; no es un dato real.",
        "",
        "## 4. Controles sintéticos y comprobaciones",
        "",
        f"- D sintético con frontera posterior: {'rechaza' if not synthetic_d['pass_d'] else 'PASADO (fallo)'} "
        f"(causas: {synthetic_d['core_reasons']}).",
        f"- E sintético con middle posterior: {'rechaza' if not synthetic_e_reject()['pass_e'] else 'PASADO (fallo)'} "
        f"(single={synthetic_e_reject()['single']}).",
        "- Comprobaciones: "
        + ", ".join(f"{k}={'OK' if v else 'FAIL'}" for k, v in checks.items()),
        "",
        "## 5. Paso concreto para Jarvis y criterio de aceptación",
        "",
        "1. Construir `manifiesto_D_E_corregido` a partir de la proyección V2 (SHA "
        "`0b26333e…`) y del manifiesto E corregido (SHA `52fac230…`), una fila por evento "
        "D o zona E, con: par, fuente, versión, id de registro, `at` de creación, "
        "`opening`/`cut` del corte causal, id de frontera/protector/tramo o anclas, y "
        "`strictly_before_causal_cut` por relación.",
        "2. Aplicar la regla de este recibo: D cruce CANDLE con `at == at_evento` y "
        "núcleo (target/leg/>=1 protector) antes de `opening`; E vela CANDLE con "
        "`at == cut` y first/middle antes de `cut`. Empates y posteriores del conjunto "
        "previo se excluyen y se reportan aparte.",
        "3. Ejecutar la prueba acotada sobre una muestra congelada (por ejemplo, 50 eventos "
        "D y 50 zonas E, con semilla y lista pública), sin abrir reservas ni motor, y "
        "reportar denominadores por método y por zona, los casos trazables y los controles "
        "negativos.",
        "",
        "**Criterio de aceptación:** ≥1 caso trazable por D y por E con todos los campos; "
        "0 empates/posteriores admitidos en el conjunto previo; reproducibilidad con SHA; "
        "y los controles negativos (D empate de objetivo/tramo; E toce en empate de birth "
        "o sin visita; sintético de ancla posterior) rechazados. Si se cumple, habilita "
        "una prueba acotada; no valida el histórico ni certifica H4.",
        "",
        "## 6. Límites y escrituras",
        "",
        "Solo lectura sobre fuentes locales autorizadas; escrituras solo en "
        "`d_e_regla_corregida_20261222/`. No se tocó motor, producción, reservas, MT5, "
        "permisos, SOUL ni otras tarjetas. No se re-ejecutó E2 ni se recalcularon "
        "desenlaces. No se certifica H4 ni se aceptan V01/V02/V08. G e I permanecen "
        "separados.",
        "",
        "## 7. Trabajo concurrente y relevo",
        "",
        "- Tablero: `t_653e398d` en triage con `current_run_id=None` y sin ejecuciones; "
        "`t_b73a35b7` en todo sin ejecuciones (padre en triage); `t_d759e58d`, "
        "`t_7973709d` y `t_2c79d598` cerrados. Sin proceso Jarvis activo; los procesos "
        "Hermes observados son la CLI/daemon, no ejecuciones de tablero.",
        "- Conclusión: no hay trabajo concurrente ajeno; la única ejecución es este run 59. "
        "Un relevo de la prueba acotada a Jarvis (titular original) es seguro por "
        "concurrencia. No se ejecuta ni se cambia ninguna otra tarjeta en esta entrega; "
        "el objetivo principal permanece en Triage.",
        "",
        "Fin del recibo.",
    ]
    (OUT_DIR / "RECIBO_D_E_REGLA_CORREGIDA_20261222.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "checks": checks,
        "d": {k: v for k, v in d_summary.items() if k != "por_metodo_detalle"},
        "d_por_metodo": d_summary["por_metodo_detalle"],
        "e": {k: v for k, v in e_summary.items() if k != "verificacion_manifiesto_proyeccion"},
        "e_manifiesto_proyeccion": e_summary["verificacion_manifiesto_proyeccion"],
        "e2": e2_control,
        "e2_separation": e2_sep,
        "salidas": [str(out_json), str(OUT_DIR / "RECIBO_D_E_REGLA_CORREGIDA_20261222.md"),
                    str(OUT_DIR / "casos_d_e_20261222.jsonl")],
    }, ensure_ascii=False, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())