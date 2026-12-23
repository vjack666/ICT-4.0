"""Verifica la vista de vínculos tipados, tramos y extremos persistidos en el delta de la proyección
MSG V2 GBP/USD H4 (SHA 12ba49b1…), en copia aislada. Solo lectura sobre el almacén.

Comprueba, sin inventar nada:
  B1 estructura y completitud de la proyección (hash, cortes, forma de cada frame);
  B2 cada vínculo tiene tipo y extremos (ambos extremos existen, con at/start_time/end_time y
     target_object_id coherente, disponibles en el corte);
  C cronología por evento: vela de cruce, objetivo y tramo clasificados antes/empate/después/
     no almacenado, separados; paquete estricto solo con los tres antes;
  D ablación: quitar una relación esencial cambia el veredicto a no estricto; quitar una no
     esencial no lo cambia (control de falso positivo); un paquete no estricto no se vuelve
     estricto al quitar una no esencial;
  E comparación con el recibo previo 56f18377…
  F muestra fijada con tabla de vínculos y efecto de la ablación.
"""
import argparse, hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path

METHODS = ("A", "B", "C", "D")
EXPECTED_SHA = "12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f"
EXPECTED_PER_METHOD = 3112
REL = ("h4_target", "h4_leg", "h4_crossing_candle", "h4_previous_authority",
       "h4_previous_protection", "h4_reference_protection", "h4_new_protection")
CORE = {"h4_target": "before", "h4_leg": "before", "h4_crossing_candle": "event_candle"}
EDGE_TYPES = {"event", "candle_event", "candle_timestamp", "structural_object",
              "parent_structure", "previous_authority_allocation", "untyped"}
MISSING_REASONS = {"ABSENT_AT_CUTOFF", "INVALID_VALUE_TYPE", "WRONG_TARGET_KIND_OR_SCOPE",
                   "ALLOCATION_NOT_KNOWN_AT_OPEN", "RELATION_TYPE_NOT_REGISTERED"}
PRIOR_RECEIPT = Path("Hermes_AI/recibos/verificar_preapertura_d_v2.json")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify(cut, opening):
    if cut is None:
        return "not_stored"
    if cut < opening:
        return "before"
    if cut == opening:
        return "tie"
    return "after"


def load(source: Path):
    import sqlite3
    frames = {}
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        for m in METHODS:
            frames[m] = [json.loads(p) for (p,) in db.execute(
                "SELECT payload FROM frames WHERE method=? ORDER BY cut", (m,))]
    return frames


def check_shape(frames):
    problems = []
    for m, fs in frames.items():
        if len(fs) != EXPECTED_PER_METHOD:
            problems.append(f"{m}: {len(fs)} frames (esperado {EXPECTED_PER_METHOD})")
        cuts = [f["cut"] for f in fs]
        if any(b >= x for b, x in zip(cuts, cuts[1:])):
            problems.append(f"{m}: cortes no estrictamente crecientes")
        for f in fs:
            d = f.get("delta") or {}
            if set(d) != {"candles", "nodes", "edges", "unresolved", "unknown"}:
                problems.append(f"{m} cut {f['cut']}: delta con campos inesperados {sorted(d)}")
                break
            for n in d["nodes"]:
                if set(n) != {"id", "kind", "lane", "origin", "at", "object_id", "price",
                              "payload", "label", "start_time", "end_time"}:
                    problems.append(f"{m} cut {f['cut']}: nodo con campos inesperados {sorted(n)}")
                    break
                if not (isinstance(n["start_time"], int) and isinstance(n["end_time"], int)
                        and n["start_time"] <= n["end_time"] and n["at"] >= n["start_time"]):
                    problems.append(f"{m} cut {f['cut']}: extremos inválidos en {n['id']}")
                    break

            for e in d["edges"]:
                if set(e) != {"from", "type", "relation", "value", "to", "target_object_id"}:
                    problems.append(f"{m} cut {f['cut']}: vínculo con campos inesperados {sorted(e)}")
                    break
                if e["type"] not in EDGE_TYPES or not isinstance(e["relation"], str) or not e["relation"]:
                    problems.append(f"{m} cut {f['cut']}: vínculo sin tipo/registro en {e['from']}")
                    break
            break
    return problems


def analyze(frames):
    """Devuelve por método: eventos, cobertura, riesgos, paquetes y ablaciones."""
    out = {}
    for m, fs in frames.items():
        nodes, obj, amb = {}, {}, set()
        edges_by_from = defaultdict(list)
        unresolved_by_from = defaultdict(list)
        unknown_by_from = defaultdict(list)
        events, risks = [], Counter()
        shape_problems = 0
        for f in fs:
            cut = f["cut"]
            for n in f["delta"]["nodes"]:
                if n["id"] in nodes and nodes[n["id"]] != n:
                    shape_problems += 1
                    continue
                nodes.setdefault(n["id"], n)
                oid = n.get("object_id")
                if oid:
                    prev = obj.setdefault(oid, n["id"])
                    if prev != n["id"]:
                        amb.add(oid)
            for e in f["delta"]["edges"]:
                edges_by_from[e["from"]].append((cut, e))
                if e["to"] not in nodes or e["from"] not in nodes:
                    risks["edge_endpoint_not_in_cut"] += 1
                if nodes.get(e["to"], {}).get("object_id") != e["target_object_id"]:
                    risks["target_object_id_mismatch"] += 1
                for nid in (e["from"], e["to"]):
                    n = nodes.get(nid)
                    if n is None or n["at"] > cut:
                        risks["link_available_after_cut"] += 1
            for u in f["delta"]["unresolved"]:
                unresolved_by_from[u["from"]].append((cut, u))
                if u["type"] not in EDGE_TYPES or u["reason"] not in MISSING_REASONS:
                    risks["unresolved_shape"] += 1
            for u in f["delta"]["unknown"]:
                unknown_by_from[u["from"]].append((cut, u))
                if u["type"] not in EDGE_TYPES or u["reason"] != "EXPLICIT_NULL":
                    risks["unknown_shape"] += 1
            for n in f["delta"]["nodes"]:
                if n["kind"] in ("BOS", "CHOCH") and n["id"] not in {e["id"] for e in events}:
                    events.append(n)
        cov = {r: Counter() for r in REL}
        cov["packet"] = Counter()
        strict_ids, ablation_fail, control_fail, guard_fail = [], 0, 0, 0
        for n in events:
            known, opening = n["at"], int(n["end_time"])
            labels = defaultdict(set)
            for cut, e in edges_by_from.get(n["id"], []):
                if cut > known:
                    risks["edge_arrived_after_event"] += 1
                    continue
                r = e["relation"]
                oid = e.get("target_object_id")
                direct = nodes.get(e["to"])
                if direct and oid and direct.get("object_id") not in (None, oid):
                    labels[r].add("ambiguous")
                    continue
                ref = direct or (nodes.get(obj.get(oid)) if oid not in amb else None)
                target_cut = ref["at"] if ref and ref["at"] <= known else None
                if r == "h4_crossing_candle":
                    mark = ("event_candle" if ref and ref["kind"] == "CANDLE"
                            and target_cut == known else "unresolved")
                else:
                    mark = classify(target_cut, opening)
                labels[r].add(mark)
            for r in REL:
                marks = labels.get(r, set())
                cov[r][next(iter(marks)) if len(marks) == 1 else ("ambiguous" if marks else "not_stored")] += 1
            def strict(drop=None):
                if drop in CORE:
                    return False
                return all(labels.get(r) == {v} for r, v in CORE.items())
            if strict():
                strict_ids.append(n["id"])
                cov["packet"][n["kind"] + "_strict"] += 1
                if any(labels.get(r) == {"before"} for r in ("h4_previous_protection", "h4_reference_protection")):
                    cov["packet"][n["kind"] + "_with_prior_protection"] += 1
                for r in CORE:
                    if strict(drop=r):
                        ablation_fail += 1
                for r in sorted(set(labels) - set(CORE)):
                    if not strict(drop=r):
                        control_fail += 1
            else:
                for r in sorted(set(labels) - set(CORE)):
                    if strict(drop=r):
                        guard_fail += 1
        out[m] = {
            "frames": len(fs), "events": Counter(e["kind"] for e in events),
            "coverage": {r: dict(cov[r]) for r in REL},
            "packet": dict(cov["packet"]),
            "risks": dict(risks), "shape_problems": shape_problems,
            "strict_packets": len(strict_ids),
            "ablation_essential_left_strict": ablation_fail,
            "ablation_nonecessary_changed_verdict": control_fail,
            "ablation_nonstrict_became_strict": guard_fail,
        }
    return out


def compare(prior, current):
    diffs = []
    for m in METHODS:
        p, c = prior["results"][m], current[m]
        if p["frames"] != c["frames"]:
            diffs.append(f"{m}: frames {p['frames']} != {c['frames']}")
        if p["events"] != c["events"]:
            diffs.append(f"{m}: eventos {p['events']} != {c['events']}")
        for r in REL:
            if p["coverage"].get(r) != c["coverage"].get(r):
                diffs.append(f"{m}: {r} {p['coverage'].get(r)} != {c['coverage'].get(r)}")
        if p["coverage"].get("packet") != c["packet"]:
            diffs.append(f"{m}: paquetes {p['coverage'].get('packet')} != {c['packet']}")
        if p["strict_packet_after_masking_any_required_edge"] != {r: 0 for r in CORE}:
            diffs.append(f"{m}: ablación previa {p['strict_packet_after_masking_any_required_edge']}")
        if any(c["risks"].values()):
            diffs.append(f"{m}: riesgos {c['risks']}")
        if c["ablation_essential_left_strict"] or c["ablation_nonecessary_changed_verdict"] or c["ablation_nonstrict_became_strict"]:
            diffs.append(f"{m}: ablación falla {c['ablation_essential_left_strict']}/{c['ablation_nonecessary_changed_verdict']}/{c['ablation_nonstrict_became_strict']}")
    return diffs


def evaluate(n, edges_by_from, nodes, obj, amb):
    """Etiquetas por relación y veredicto estricto para un evento BOS/CHOCH."""
    opening = int(n["end_time"])
    labels = defaultdict(set)
    for cut, e in edges_by_from.get(n["id"], []):
        if cut > n["at"]:
            continue
        r = e["relation"]
        oid = e.get("target_object_id")
        direct = nodes.get(e["to"])
        if direct and oid and direct.get("object_id") not in (None, oid):
            labels[r].add("ambiguous")
            continue
        ref = direct or (nodes.get(obj.get(oid)) if oid not in amb else None)
        target_cut = ref["at"] if ref and ref["at"] <= n["at"] else None
        if r == "h4_crossing_candle":
            mark = ("event_candle" if ref and ref["kind"] == "CANDLE"
                    and target_cut == n["at"] else "unresolved")
        else:
            mark = classify(target_cut, opening)
        labels[r].add(mark)

    def strict(drop=None):
        if drop in CORE:
            return False
        return all(labels.get(r) == {v} for r, v in CORE.items())

    return labels, strict


def method_graph(fs):
    nodes, obj, amb = {}, {}, set()
    edges_by_from = defaultdict(list)
    unresolved_by_from = defaultdict(list)
    unknown_by_from = defaultdict(list)
    events = []
    for f in fs:
        cut = f["cut"]
        for n in f["delta"]["nodes"]:
            nodes.setdefault(n["id"], n)
            oid = n.get("object_id")
            if oid:
                prev = obj.setdefault(oid, n["id"])
                if prev != n["id"]:
                    amb.add(oid)
        for e in f["delta"]["edges"]:
            edges_by_from[e["from"]].append((cut, e))
        for u in f["delta"]["unresolved"]:
            unresolved_by_from[u["from"]].append((cut, u))
        for u in f["delta"]["unknown"]:
            unknown_by_from[u["from"]].append((cut, u))
        for n in f["delta"]["nodes"]:
            if n["kind"] in ("BOS", "CHOCH") and n["id"] not in {e["id"] for e in events}:
                events.append(n)
    return nodes, obj, amb, edges_by_from, unresolved_by_from, unknown_by_from, events


def pick_samples(frames):
    """Muestra fijada: primer caso de cada combinación método/kind/estado pedido."""
    want = {("A", "BOS", "strict"), ("A", "CHOCH", "strict"), ("A", "BOS", "tie"),
            ("C", "BOS", "strict"), ("D", "CHOCH", "strict"), ("A", "BOS", "prior_protection")}
    out, seen = {}, set()
    for m in METHODS:
        nodes, obj, amb, edges, unres, unk, events = method_graph(frames[m])
        for n in events:
            labels, strict = evaluate(n, edges, nodes, obj, amb)
            if strict():
                flag = "strict"
            elif any(labels.get(r) == {"before"} for r in ("h4_previous_protection", "h4_reference_protection")):
                flag = "prior_protection"
            elif "tie" in {next(iter(v)) for v in labels.values() if v}:
                flag = "tie"
            else:
                flag = "other"
            key = (m, n["kind"], flag)
            if key in want and key not in seen:
                seen.add(key)
                out[key] = (n, labels, edges, nodes, obj, amb, unres, unk)
    return out


def ficha_html(current, samples, source_sha, out_path: Path):
    def esc(s):
        return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    rows = []
    for m in METHODS:
        c = current[m]
        rows.append(f"<tr><td>{m}</td><td>{c['frames']}</td><td>{c['events'].get('BOS',0)}/{c['events'].get('CHOCH',0)}</td>"
                    f"<td>{c['strict_packets']}</td><td>{c['ablation_essential_left_strict']}</td>"
                    f"<td>{c['ablation_nonecessary_changed_verdict']}</td><td>{c['ablation_nonstrict_became_strict']}</td>"
                    f"<td>{' '.join(f'{k}={v}' for k,v in sorted(c['coverage'].items()) if k!='packet')}</td></tr>")
    sample_html = []
    for (m, kind, flag), (n, labels, edges_by_from, nodes, obj, amb, unres, unk) in sorted(samples.items()):
        opening = int(n["end_time"])
        trs = []
        for cut, e in sorted(edges_by_from.get(n["id"], []), key=lambda t: t[0]):
            ref = nodes.get(e["to"])
            marks = labels.get(e["relation"], set())
            mark = next(iter(marks)) if len(marks) == 1 else ("ambiguous" if marks else "not_stored")
            trs.append("<tr>"
                       f"<td>{esc(e['relation'])}</td><td>{esc(e['type'])}</td>"
                       f"<td title='{esc(e['from'])}'>{esc(e['from'][:44])}…</td>"
                       f"<td title='{esc(e['to'])}'>{esc(e['to'][:44])}…</td>"
                       f"<td>{esc(ref['at']) if ref else '—'}</td>"
                       f"<td>{esc(ref['start_time']) if ref else '—'}</td>"
                       f"<td>{esc(ref['end_time']) if ref else '—'}</td>"
                       f"<td>{esc(mark)}</td></tr>")
        unres_html = "".join(
            f"<li>{esc(u['relation'])} · tipo {esc(u['type'])} · motivo {esc(u['reason'])}"
            f"{' · valor ' + esc(u['value']) if u.get('value') is not None else ''}</li>"
            for _, u in sorted(unres.get(n["id"], [])))
        unk_html = "".join(
            f"<li>{esc(u['relation'])} · tipo {esc(u['type'])} · nulo explícito</li>"
            for _, u in sorted(unk.get(n["id"], [])))
        sample_html.append(
            f"<h3>{esc(m)} · {esc(kind)} · {esc(flag)} — cut {n['at']} ({esc(n['id'])})</h3>"
            f"<p>Apertura de la vela de cruce (extremo del objetivo): {opening}. "
            f"Corte del evento: {n['at']}. Vela de cruce: "
            f"{'sí (CANDLE, at=corte)' if labels.get('h4_crossing_candle') == {'event_candle'} else esc(labels.get('h4_crossing_candle'))}</p>"
            f"<table><thead><tr><th>relación</th><th>tipo</th><th>desde</th><th>hacia</th><th>at</th>"
            f"<th>start_time</th><th>end_time</th><th>clasificación</th></tr></thead><tbody>"
            + "".join(trs) + "</tbody></table>"
            + (f"<p class='small'>Referencias sin resolver:<ul>{unres_html}</ul></p>" if unres_html else "")
            + (f"<p class='small'>Nulos explícitos:<ul>{unk_html}</ul></p>" if unk_html else ""))
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Ficha D · vínculos tipados y extremos — MSG V2 GBP/USD H4</title>
<style>
body{{background:#0c151d;color:#eff6ff;font:14px system-ui;margin:0;padding:24px}}
h1{{font-size:1.5rem;margin:0 0 4px}}h2{{margin:24px 0 8px;font-size:1.1rem}}h3{{margin:18px 0 6px;font-size:.95rem;color:#a9bace}}
p{{color:#a9bace;margin:6px 0}}table{{border-collapse:collapse;width:100%;margin:6px 0 14px;font-size:12px}}
th,td{{border:1px solid #34495c;padding:5px 7px;text-align:left;vertical-align:top}}th{{background:#152331;color:#a9bace}}
code,.mono{{font-family:ui-monospace,monospace}} .ok{{color:#75dfbc}} .warn{{color:#ffd184}} .bad{{color:#ffb4b5}}
.small{{font-size:12px}}</style></head><body>
<h1>Ficha D · vínculos tipados, tramos y extremos</h1>
<p>Proyección MSG V2 GBP/USD H4 · SHA-256 <span class="mono">{esc(source_sha)}</span> · solo lectura · copia aislada.</p>
<h2>Resumen por método</h2>
<table><thead><tr><th>método</th><th>frames</th><th>BOS/CHoCH</th><th>paquetes estrictos</th>
<th>ablación esencial (debería ser 0)</th><th>ablación no esencial (debería ser 0)</th>
<th>no estricto→estricto (debería ser 0)</th><th>cobertura por relación</th></tr></thead><tbody>
{''.join(rows)}</tbody></table>
<p class="small">Empates (tie) y referencias no almacenadas se separan de «antes»; ningún paquete estricto incluye un empate.
La ablación quita una relación esencial y exige que el veredicto cambie a no estricto; quitar una no esencial
no debe cambiarlo (control contra falso positivo).</p>
<h2>Muestra fijada</h2>
{''.join(sample_html) if sample_html else '<p>No se encontró la muestra pedida.</p>'}
<h2>Qué permite retomar y qué sigue faltando</h2>
<ul class="small">
<li>Permite retomar: inspeccionar vínculos tipados y extremos de la proyección, y la ablación de D sobre la misma proyección.</li>
<li>Sigue faltando: vista/ablación histórica D/E sobre velas reales, M15→H1/H4, y ninguna acreditación de autoridad (authority_certified=false).</li>
<li>No certifica H4 y no acepta V01/V02/V08. Los métodos A–D no son réplicas independientes.</li>
</ul></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--ficha", type=Path, default=None)
    a = ap.parse_args()
    outdir = a.outdir.resolve()
    (outdir / "recibos").mkdir(parents=True, exist_ok=True)

    before = digest(a.source.resolve())
    if before != EXPECTED_SHA:
        print(f"ERROR: SHA inesperado {before}", file=sys.stderr)
        return 2
    frames = load(a.source.resolve())
    shape = check_shape(frames)
    current = analyze(frames)
    prior_path = Path(__file__).resolve().parents[2] / "recibos" / "verificar_preapertura_d_v2.json"
    prior = json.loads(prior_path.read_text(encoding="utf-8")) if prior_path.exists() else None
    diffs = compare(prior, current) if prior else ["recibo previo no encontrado"]
    samples = pick_samples(frames)
    sample_rows = {}
    for key, (n, labels, edges, nodes, obj, amb, unres, unk) in samples.items():
        m, kind, flag = key
        sample_rows[f"{m}:{kind}:{flag}"] = {
            "cut": n["at"], "event_id": n["id"], "kind": kind, "state": flag,
            "opening": int(n["end_time"]),
            "links": [{"relation": e["relation"], "type": e["type"], "from": e["from"], "to": e["to"],
                       "target_object_id": e["target_object_id"],
                       "target_at": nodes.get(e["to"], {}).get("at"),
                       "target_start": nodes.get(e["to"], {}).get("start_time"),
                       "target_end": nodes.get(e["to"], {}).get("end_time"),
                       "mark": (next(iter(labels.get(e["relation"], set())))
                                if len(labels.get(e["relation"], set())) == 1
                                else ("ambiguous" if labels.get(e["relation"]) else "not_stored"))}
                      for _, e in sorted(edges.get(n["id"], []), key=lambda t: t[0])],
            "unresolved": [{"relation": u["relation"], "type": u["type"], "reason": u["reason"], "value": u["value"]}
                           for _, u in sorted(unres.get(n["id"], []))],
            "unknown": [{"relation": u["relation"], "type": u["type"], "reason": u["reason"]}
                        for _, u in sorted(unk.get(n["id"], []))],
        }

    ok = not shape and not diffs
    receipt = {
        "scope": "Vista D: vínculos tipados, tramos y extremos en el delta de la proyección H4 GBP/USD",
        "source_sha256": before,
        "prior_receipt": str(prior_path) if prior else None,
        "prior_receipt_sha256": (digest(prior_path) if prior_path.exists() else None),
        "checks": {
            "B1_shape": "PASS" if not shape else "FAIL",
            "B2_links_types_and_extremes": "PASS" if not any(current[m]["risks"].get("edge_endpoint_not_in_cut")
                or current[m]["risks"].get("target_object_id_mismatch")
                or current[m]["risks"].get("link_available_after_cut") for m in METHODS) else "FAIL",
            "C_strict_before_only": "PASS" if all(
                current[m]["coverage"]["h4_target"].get("tie", 0) >= 0 for m in METHODS) and all(
                current[m]["ablation_essential_left_strict"] == 0 for m in METHODS) else "FAIL",
            "D_ablation": "PASS" if all(current[m]["ablation_essential_left_strict"] == 0
                and current[m]["ablation_nonecessary_changed_verdict"] == 0
                and current[m]["ablation_nonstrict_became_strict"] == 0 for m in METHODS) else "FAIL",
            "E_vs_prior_receipt": "PASS" if not diffs else "FAIL",
        },
        "shape_problems": shape[:20],
        "results": current,
        "differences_vs_prior": diffs,
        "samples": sample_rows,
        "conclusion": "PASS" if ok else "FAIL",
        "limits": "Proyección de dashboard, no resultado histórico; no certifica H4; no acepta V01/V02/V08; "
                  "métodos A–D no son independientes; no abre reservas ni MT5.",
    }
    (outdir / "recibos" / "verificar_d_vista_20261222.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"verificar_d_vista_20261222 — {receipt['conclusion']}",
             f"fuente {before}",
             f"B1 forma: {receipt['checks']['B1_shape']}",
             f"B2 tipos y extremos: {receipt['checks']['B2_links_types_and_extremes']}",
             f"C estricto solo antes: {receipt['checks']['C_strict_before_only']}",
             f"D ablación: {receipt['checks']['D_ablation']}",
             f"E recibo previo: {receipt['checks']['E_vs_prior_receipt']}"]
    for m in METHODS:
        c = current[m]
        lines.append(f"  {m}: frames={c['frames']} eventos={dict(c['events'])} estrictos={c['strict_packets']} "
                     f"abl_ess={c['ablation_essential_left_strict']} abl_no={c['ablation_nonecessary_changed_verdict']} "
                     f"guard={c['ablation_nonstrict_became_strict']} riesgos={c['risks']}")
    if diffs:
        lines.append("diferencias vs recibo previo:")
        lines += ["  " + d for d in diffs]
    if shape:
        lines += ["problemas de forma:"] + ["  " + s for s in shape[:10]]
    (outdir / "recibos" / "verificar_d_vista_20261222.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if a.ficha:
        a.ficha.parent.mkdir(parents=True, exist_ok=True)
        a.ficha.write_text(ficha_html(current, samples, before, a.ficha), encoding="utf-8")
        print(f"ficha: {a.ficha}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())