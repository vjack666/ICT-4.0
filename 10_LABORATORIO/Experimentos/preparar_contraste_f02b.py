"""Build the F-02b blind D1 packet, using only the frozen development graph."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime, timezone
import inspect
from itertools import groupby
import json
from pathlib import Path
import sqlite3
import sys

from explicar_transiciones_d1 import mapping, displacement, confirmed_structure_reopen, O, T, PO, PT
from ensayar_fractal_estructural import SPLIT, END
from preparar_revision_c2 import digest, encode, freeze, rule


def episodes(rows, predicate):
    return [list(group) for flag, group in groupby(rows, predicate) if flag]


def audit(bundle, source, daily, dest):
    path = bundle / "estructura.sqlite3"
    receipt = json.loads((source / "recibo_f02a.json").read_bytes())
    ledger_path = source / "ledger_f02a_PRIVADO.json"
    if digest(path) != receipt["source_sha256"] or digest(ledger_path) != receipt["ledger_sha256"]:
        raise ValueError("Frozen input mismatch.")
    ledger = json.loads(ledger_path.read_bytes())
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        raw = [json.loads(d) for d, in db.execute(
            "SELECT data FROM nodes WHERE method='C2' AND frame='D1' AND kind='CANDLE' AND t<? ORDER BY t", (END,))]
        bias = {t: json.loads(d)["state"] for t, d in db.execute(
            "SELECT t,data FROM nodes WHERE method='C2' AND frame='D1' AND kind='BIAS' AND t>=? AND t<?",
            (SPLIT, END))}
    with daily.open(encoding="utf-8-sig", newline="") as fp:
        dates = list(csv.DictReader(fp))
    assert len(dates) == len(bias) == 259
    assert {int(r["cierre_eje_broker"]): r["sesgo_vigente"] for r in dates} == bias
    rows, oo, tt, _, continuity = mapping(raw, 86400, True)
    scale = json.loads((bundle / "recibo.json").read_bytes())["scales"]["D1"]
    points = displacement(rows, 86400, scale)
    reopens = {r[O] for r in rows if continuity[tt[r[T]]] == "EXPECTED_WEEKEND_UNVERIFIED"}
    by_cut = {tt[r[T]]: i for i, r in enumerate(rows)}
    fn = confirmed_structure_reopen
    lines, first = inspect.getsourcelines(fn)

    def locate(line):
        found = [first+i for i,x in enumerate(lines) if x.strip() == line]
        if len(found) != 1:
            raise ValueError("Frozen reducer signature changed.")
        return found[0]

    before = locate("spent.update(hits)")
    after = locate("prev=bar")

    def capture(n):
        result, start_state = {}, {}

        def inner(fr, event, _):
            if event == "line" and fr.f_lineno in (before, after):
                x = fr.f_locals
                if x["prev"] is None or tt[x["closed"]] < SPLIT:
                    return inner
                t = tt[x["closed"]]
                def record(p):
                    return None if p is None else {"side":p["direction"],"origin":oo[p[PO]],
                                                  "known":tt[p[PT]],"level":p["level"]}
                live = tuple(record(x[k]) for k in ("up","down","anchor"))
                assert all(p["known"] <= oo[x["opened"]] for p in live if p)
                if fr.f_lineno == before:
                    start_state[t] = set(x["spent"])
                else:
                    result[t] = {"pair":live[:2],"anchor":live[2],
                                 "pre":start_state[t],"post":set(x["spent"])}
            return inner

        def outer(fr, event, _):
            return inner if event == "call" and fr.f_code is fn.__code__ else None

        old = sys.gettrace()
        try:
            sys.settrace(outer)
            fn(rows[:n+1], 86400, [p for p in points if p[PT] <= rows[n][T]], reopens)
        finally:
            sys.settrace(old)
        return result

    trace = capture(len(rows)-1)
    assert set(trace) == set(bias)
    ident = lambda p: (p["side"],p["origin"])
    mapped = {(x["level"]["side"],x["level"]["origin"]):x for x in ledger}
    axes = {v:k for k,v in oo.items()}
    key = lambda p: (p["side"],axes[p["origin"]])
    actual = {(s,oo[o],t) for t,x in trace.items() for s,o in x["post"]-x["pre"]}
    assert actual == {(x["level"]["side"],x["level"]["origin"],x["cut"]) for x in ledger}
    wait = "FRESH_PAIR_REQUIRES_UNSPENT_LEVEL"

    def timestamp(r):
        return int(r["cierre_eje_broker"])

    def date(t):
        return datetime.fromtimestamp(t, timezone.utc).date().isoformat()

    def spent_pair(t):
        return [p for p in trace[t]["pair"] if p and key(p) in trace[t]["post"]]

    streaks, replay_cuts = [], set()
    dates_idx = {timestamp(r): i for i,r in enumerate(dates)}
    for group in episodes(dates, lambda r: r["motivo"] == wait):
        times = [timestamp(r) for r in group]
        i = dates_idx[times[-1]] + 1
        next_t = timestamp(dates[i]) if i<len(dates) else None
        assert all(spent_pair(t) for t in times)
        replay_cuts.update(times)
        if next_t is not None:
            replay_cuts.add(next_t)
        found = {}
        for t in times:
            for p in spent_pair(t):
                q = mapped.get(ident(p))
                if ident(p) not in found:
                    found[ident(p)] = {"origin":date(p["origin"]),"known":date(p["known"]),
                                       "side":p["side"],"spent_cut":date(q["cut"]) if q else None,
                                       "spent_reason":q["reason"] if q else "BEFORE_2025_OR_NOT_TRACED",
                                       "cuts":0}
                if q:
                    assert q["cut"] <= t
                found[ident(p)]["cuts"] += 1
        streaks.append({"from":date(times[0]),"to":date(times[-1]),"n":len(times),
                        "levels":list(found.values()), "next":date(next_t) if next_t else None,
                        "next_reason":dates[i]["motivo"] if next_t else None,
                        "next_pair":[{"origin":date(p["origin"]),"side":p["side"]} for p in
                                     trace[next_t]["pair"] if p] if next_t else []})

    controls = []
    used = {x["cut"] for x in ledger}
    for case in ledger:
        t, level = case["cut"], case["level"]
        options = []
        for at, state in trace.items():
            if at in used:
                continue
            i=by_cut[at]
            now, prev = raw[i], raw[i-1]
            for p in {ident(p):p for p in (*state["pair"], state["anchor"]) if p}.values():
                if p["side"] != level["side"] or key(p) in state["post"]:
                    continue
                # Match prior bias and calendar when possible, then prefer visible retests.
                wick = now["high"]>=p["level"] if p["side"]=="UP" else now["low"]<=p["level"]
                close_back = now["close"]<=p["level"] if p["side"]=="UP" else now["close"]>=p["level"]
                cost = (continuity[at]!=continuity[t], bias.get(prev[T])!=case["bias_before"],
                        not (wick and close_back), abs(at-t), at, p["origin"])
                options.append((cost,at,p))
        match,at,p = min(options)
        used.add(at)
        controls.append((at,p,match))
    assert len(controls)==len(ledger)==32
    cases = [(x["cut"],x["level"],x["reason"]) for x in ledger] + [
             (at,p,"UNSPENT_CONTROL") for at,p,_ in controls]

    def card(t, p):
        i = by_cut[t]
        # Include the history back to the marked pivot, or the preceding calendar month.
        start = min(p["origin"] if p else t, t-31*86400)
        bars = [{k:r[k] for k in (O,T,"open","high","low","close")}
                for r in raw[:i+1] if r[O]>=start]
        assert bars and bars[-1][T]==t and all(b[T]<=t for b in bars)
        assert p is None or p["known"]<=bars[-1][O]
        return {"cut":t,"frame":"D1","focus_level":p,"candles":bars}

    # Deterministic shuffle using opaque IDs; no outcome or engine decision in blind package.
    from hashlib import sha256
    def case_id(tag,t,p):
        return sha256(encode([tag,t,ident(p) if p else None])).hexdigest()[:14]

    blind, answer = {}, {}
    for t,p,label in cases:
        k = case_id("level",t,p)
        assert k not in blind
        blind[k] = card(t,p)
        answer[k] = {"mechanical_reason":label,"bias":bias[t],"calendar":continuity[t]}
        replay_cuts.add(t)

    regimes = []
    for state in ("NEUTRAL","TRANSITION"):
        for group in episodes(dates, lambda r: r["sesgo_vigente"]==state):
            g = [timestamp(r) for r in group]
            i = dates_idx[g[-1]] + 1
            # Last labeled close and first different close are different test points.
            cuts = sorted(set([g[0],g[len(g)//2],g[-1]]+([timestamp(dates[i])] if i<len(dates) else [])))
            regimes.append({"state":state,"n":len(g),"from":date(g[0]),"to":date(g[-1]),
                            "cuts":[date(t) for t in cuts]})
            for t in cuts:
                k = case_id("regime",t,None)
                blind[k] = card(t,None)
                answer[k] = {"mechanical_bias":bias[t],"calendar":continuity[t]}
                replay_cuts.add(t)
    for t in sorted(replay_cuts):
        if capture(by_cut[t])[t] != trace[t]:
            raise ValueError("Future-dependent result.")
    dest.mkdir(parents=True,exist_ok=True)
    rubric = {
        "level_labels":["RUPTURA_EXTERNA","AVISO_INTERNO","RETEST_SIN_RUPTURA","INDETERMINADO"],
        "regime_labels":["CONTINUACION","RETROCESO","GIRO","RANGO","INDETERMINADO"],
        "instructions":"Label using only the shown history. Give the protected pivot, its justification, "
                       "what the closed candle establishes, and whether a gap or missing wider context prevents a verdict. "
                       "A wick or mere close through a level does not by itself establish external structure. "
                       "Freeze these answers before opening the separate comparison key."}
    payload = freeze(dest/"paquete_ciego_PRIVADO.json",encode({"rubric":rubric,"cases":blind}))
    freeze(dest/"plantilla_dictamen_PRIVADA.json",encode({k:{"label":None,"reason":None,"confidence":None} for k in blind}))
    freeze(dest/"CLAVE_LOCAL_NO_COMPARTIR.json",encode(answer))
    # Check price geometry independently of the reducer. It cannot label hierarchy.
    geometry = defaultdict(Counter)
    for case_id_, item in blind.items():
        p = item["focus_level"]
        if not p:
            continue
        prev, now = ({**b, "open_at":b[O]} for b in item["candles"][-2:])
        k = answer[case_id_]
        geometry[k["mechanical_reason"]][rule({"side":p["side"], "level":p["level"],
            "level_known":p["known"],"current":now,"previous":prev,"continuity":k["calendar"]})] += 1
    freeze(dest/"control_geometria.json", encode(geometry))

    report = {"calendar_axis":"broker_unverified_utc","levels_consumed":len(ledger),"controls_unspent":len(controls),
              "controls_matching_boundary":sum(not x[2][0] for x in controls),
              "controls_matching_prior_bias":sum(not x[2][1] for x in controls),
              "controls_wick_and_close_back":sum(not x[2][2] for x in controls),
              "level_cases":len(cases),"regime_cards":len(blind)-len(cases),"total_cases":len(blind),
              "prefix_checks":len(replay_cuts),"streaks":streaks,"regimes":regimes,
              "packet_sha256":payload,"source_sha256":receipt["source_sha256"],
              "entry_authorized":False,"opened_oos":False,"independent_verdict":False}
    freeze(dest/"recibo_f02b.json",encode(report))
    return report


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle","source","daily","dest"):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    print(json.dumps(audit(*(x.resolve() for x in (a.bundle,a.source,a.daily,a.dest))),indent=2))
