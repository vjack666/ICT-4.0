"""Offline control adapted from ICT2 detectors/bos.py; no production imports."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from preparar_revision_c2 import digest, encode, freeze, START, END, rule

TF = {"D1":86400,"H4":14400,"H1":3600,"M15":900}
O, T = "open_broker_epoch", "closed_by_broker_epoch"


def reference_crossings(rows, wing=5):
    # ICT2 .ref chooses the high/low at i-wing, publishes at close i.
    # A break at i only uses levels known before i; no age-based expiry.
    known, out = {}, {}
    for i,r in enumerate(rows):
        if i:
            prev = rows[i-1]["close"]
            matches = [(d,v) for d,v in known.items() if (prev <= v < r["close"] if d=="UP"
                                                           else prev >= v > r["close"])]
            if matches:
                out[r[T]] = min(matches,key=lambda p:p[0]!="UP")
        if i >= 2*wing:
            segment = rows[i-2*wing:i+1]
            center = rows[i-wing]
            if center["high"]==max(x["high"] for x in segment):
                known["UP"] = center["high"]
            if center["low"]==min(x["low"] for x in segment):
                known["DOWN"] = center["low"]
    return out



def classify_scope(case, now):
    """Conservative scope hypothesis with the prior C2 protection only."""
    pivot, prior = case["level"], case["before"]
    anchor, trend = prior["anchor"], prior["trend"]
    expected_anchor = {"UP":"DOWN","DOWN":"UP"}.get(trend)
    level = pivot["level"]
    geom = rule({"side":pivot["side"],"level":level,"level_known":pivot["known"],
                 "current":{**now,"open_at":now[O]},"previous":{"close":case["previous_close"]},
                 "continuity":case["boundary"]})
    if geom != "CRUCE_EN_CIERRE":
        return "UNRESOLVED_GEOMETRY"
    if not anchor or anchor["known"]>now[O] or anchor["side"]!=expected_anchor:
        return "NO_ESTABLISHED_PRIOR_PROTECTION"
    if case["bias_before"] != {"UP":"BULLISH","DOWN":"BEARISH"}[trend]:
        return "NO_ESTABLISHED_PRIOR_PROTECTION"
    if pivot["side"]!=expected_anchor:
        return "CONTINUATION_SCOPE_UNRESOLVED"
    threshold = anchor["level"]
    if pivot["origin"]==anchor["origin"] and level==threshold:
        return "PROTECTED_BREAK_WARNING"
    # A same-frame countertrend close through a different inner level
    # must stay strictly on the protected side; do not flip the outer bias.
    if (now["close"]>threshold if trend=="UP" else now["close"]<threshold):
        return "INTERNAL_COUNTERTREND_CANDIDATE"
    return "OUTER_PROTECTION_CROSSED_WITH_OTHER_PIVOT"

def main(bundle, audit, ref, dest):
    dbpath = bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    h=digest(dbpath)
    if h!=seal["sqlite_sha256"] or seal["entry_authorized"]:
        raise ValueError("Source provenance check failed")
    receipt=json.loads((audit/"recibo_f02a.json").read_bytes())
    ledger=audit/"ledger_f02a_PRIVADO.json"
    if receipt["source_sha256"]!=h or digest(ledger)!=receipt["ledger_sha256"]:
        raise ValueError("Wrong F-02a evidence")
    excluded=json.loads(ledger.read_bytes())
    results, direct, scope = {}, Counter(), Counter()
    with closing(sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)) as con:
        for frame,step in TF.items():
            raw=[json.loads(d) for d, in con.execute(
                "SELECT data FROM nodes WHERE method='C2' AND frame=? AND kind='CANDLE' AND t<? ORDER BY t",(frame,END))]
            old=reference_crossings(raw)
            cuts=[i for i,r in enumerate(raw) if r[T]>=START]
            prefix_idx=set((cuts[0],cuts[len(cuts)//2],cuts[-1]))
            if frame=="D1":
                prefix_idx.update(cuts)
                candle_at={r[T]:r for r in raw}
                for x in excluded:
                    if x["reason"]!="BOS":
                        scope[classify_scope(x,candle_at[x["cut"]])]+=1
                        hit=old.get(x["cut"])
                        direct["same_close_direction_and_level" if hit==(x["level"]["side"],x["level"]["level"])
                               else "other_level_or_side" if hit else "no_ict2_crossing"]+=1
            for i in prefix_idx:
                actual=reference_crossings(raw[:i+1])
                assert actual=={t:v for t,v in old.items() if t<=raw[i][T]}
            old={t:v for t,v in old.items() if t>=START}
            base={}
            for t,d,p in con.execute("""SELECT b.t,b.data,p.data FROM nodes b JOIN edges e ON e.src=b.id
                     AND e.relation='broken' JOIN nodes p ON p.id=e.dst WHERE b.method='C2' AND b.frame=?
                     AND b.kind='BOS' AND b.t>=? AND b.t<?""",(frame,START,END)):
                base[t]=(json.loads(d)["direction"],json.loads(p)["level"])
            exact=sum(old.get(t)==v for t,v in base.items())
            same_dir=sum(t in old and old[t][0]==v[0] for t,v in base.items())
            noncont={r[T] for p,r in zip(raw,raw[1:]) if r[O]-p[O]!=step}
            results[frame]={"ict2_crossings":len(old),"c2_bos_candidates":len(base),
                            "coincide_time_side_level":exact,"coincide_time_side":same_dir,
                            "ict2_noncontinuous_cuts":len(old.keys()&noncont),"prefix_checks":len(prefix_idx)}
    result={"source_sha256":h,"ict2_ref_sha256":digest(ref),"development_only":True,"mode":"OBSERVE_ONLY_NO_ORDER",
            "frames":results,"non_bos_f02a_vs_ict2":dict(direct),"shadow_scope_24_discards":dict(scope),"independent_labels":False}
    assert sum(direct.values())==sum(scope.values())==24
    dest.mkdir(parents=True,exist_ok=True)
    freeze(dest/"recibo_comparacion_bos_ict2.json",encode(result))
    return result


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    for k in ("bundle","audit","ref","dest"):
        a.add_argument(k,type=Path)
    args=a.parse_args()
    print(json.dumps(main(*(p.resolve() for p in vars(args).values())),indent=2))
