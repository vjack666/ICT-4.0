"""HSI-02: observable candle evidence, separate from all structural authority."""
import argparse
from collections import Counter
from contextlib import closing
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from preparar_revision_c2 import START, END, STEP, digest, encode, freeze
from validar_ciego_reaperturas import geometry

O,T="open_broker_epoch","closed_by_broker_epoch"
CONTINUOUS="CONTINUOUS"
REOPEN="EXPECTED_WEEKEND_UNVERIFIED"
UNRESOLVED="UNRESOLVED_GAP"
TOLERATED="TOLERATED_INTERRUPTION_UNVERIFIED"


def classify(previous, bar, pivot, boundary, seconds):
    """Observe only at a closed cut and only a level known before that bar."""
    if (seconds not in STEP.values() or pivot["side"] not in {"UP","DOWN"}
            or not isinstance(pivot["id"],str) or not pivot["id"]):
        raise ValueError("Invalid frame or level identity.")
    times=(previous[O],previous[T],bar[O],bar[T],pivot["origin"],pivot["known"])
    if any(type(x) is not int for x in times):
        raise ValueError("Timestamps must be integer broker-axis seconds.")
    if not previous[O]<previous[T]<=bar[O]<bar[T] or pivot["origin"]>=pivot["known"]:
        raise ValueError("Invalid temporal ordering.")
    try:
        def dec(x):
            v=Decimal(str(x))
            if not v.is_finite() or v<=0:
                raise ValueError("Nonpositive or nonfinite market price.")
            return v
        op,hi,lo,close,prev,level=map(dec,(bar["open"],bar["high"],bar["low"],bar["close"],
                                          previous["close"],pivot["level"]))
    except InvalidOperation as exc:
        raise ValueError("Malformed market price.") from exc
    if min(op,close)<lo or max(op,close)>hi:
        raise ValueError("Invalid OHLC envelope.")
    result={"level_id":pivot["id"],"cut":bar[T],"boundary":boundary,
            "pivot_known_at":pivot["known"],"prior_closed_at":previous[T],
            "pivot_side":pivot["side"],"classification":"INSUFFICIENT",
            "reason":None,"recross":None,"entry_authorized":False}
    def outcome(kind, reason, recross=None):
        return {**result,"classification":kind,"reason":reason,"recross":recross}
    if pivot["known"]>bar[O]:
        return {**outcome("INSUFFICIENT","LEVEL_UNKNOWN_AT_OPEN"),
                "level_id":None,"pivot_known_at":None,"pivot_side":None}
    if boundary not in (CONTINUOUS,REOPEN,UNRESOLVED,TOLERATED):
        return outcome("INSUFFICIENT","BOUNDARY_UNKNOWN")
    if boundary==UNRESOLVED or (boundary==CONTINUOUS and
            (bar[O]-previous[O]!=seconds or previous[T]!=bar[O])):
        return outcome("INSUFFICIENT","UNVERIFIED_GAP")
    sign=1 if pivot["side"]=="UP" else -1
    pv,a,c=(sign*(v-level) for v in (prev,op,close))
    extreme,opposite=(hi,lo) if sign==1 else (lo,hi)
    edge=sign*(extreme-level)
    if pv<=0 and a>0:
        # A crossing already happened before the first observed price.
        # The bar cannot reveal a tick path or classify what preceded the open.
        return outcome("OPEN_JUMP","OPEN_ALREADY_BEYOND",
                       sign*(opposite-level)<0)
    if boundary in (REOPEN,TOLERATED):
        return outcome("INSUFFICIENT","REOPENING_NOT_CERTIFIED" if boundary==REOPEN else "TOLERATED_NOT_A_CONTINUOUS_CROSS")
    if pv>0:
        return outcome("NO_NEW_CROSS","PREVIOUS_CLOSE_ALREADY_BEYOND")
    if c>0:
        # Same close geometry used by the pre-existing reopening audit.
        g=geometry({"bar":bar,"known":pivot["known"],"previous_t":previous[T],
                    "previous_close":prev,"level":level,"t":bar[T],"side":pivot["side"]})
        if g!="CRUCE_DENTRO_DE_VELA":
            raise ValueError("Baseline geometry disagrees on a closed crossing.")
        return outcome("CLOSE_CROSS","CLOSE_STRICTLY_BEYOND")
    if edge>0:
        return outcome("WICK_CROSS","WICK_BEYOND_CLOSE_BACK")
    if edge==0:
        return outcome("TOUCH","EXTREME_EQUALS_LEVEL")
    return outcome("NO_INTERACTION","LEVEL_NOT_REACHED")


def observe(previous,bar,pivots,boundary,seconds):
    pivots=[p for p in pivots if p["known"]<=bar[O]]
    ids=[p["id"] for p in pivots]
    if len(ids)!=len(set(ids)):
        raise ValueError("Repeated level ID.")
    return [classify(previous,bar,p,boundary,seconds) for p in sorted(pivots,key=lambda p:p["id"])]


def audit(bundle,dest):
    path=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    actual=digest(path)
    if actual!=seal["sqlite_sha256"] or seal["entry_authorized"] is not False:
        raise ValueError("Not sealed observation-only C2.")
    counts, comparison, digest_by_frame = {}, {}, {}
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        for frame,seconds in STEP.items():
            sequence=db.execute("""SELECT t,data FROM nodes WHERE method='C2' AND frame=?
                AND kind='CANDLE' AND t<? ORDER BY t""",(frame,END)).fetchall()
            candles={t:json.loads(x) for t,x in sequence}
            before={now[0]:prev[0] for prev,now in zip(sequence,sequence[1:])}
            boundary={t:json.loads(d)["label"] for t,d in db.execute("""SELECT t,data FROM nodes
                WHERE method='C2' AND frame=? AND kind='BOUNDARY' AND t>=? AND t<?""",(frame,START,END))}
            selected=db.execute("""SELECT b.t,b.kind,b.data,p.id,p.t,p.data FROM nodes b
                JOIN edges e ON e.src=b.id AND e.relation='broken' JOIN nodes p ON p.id=e.dst
                WHERE b.method='C2' AND b.frame=? AND b.kind IN ('BOS','CHoCH','REOPEN_JUMP')
                AND b.t>=? AND b.t<? ORDER BY b.t,b.id""",(frame,START,END))
            tally, outcomes, checked = Counter(), Counter(), []
            for t,kind,data,pid,known,payload in selected:
                p=json.loads(payload)
                level={"id":pid,"known":known,"origin":p["pivot_open_broker_epoch"],
                       "side":p["direction"],"level":p["level"]}
                b=candles[t]; prev=candles[before[t]]
                label=boundary.get(t,CONTINUOUS)
                fact=classify(prev,b,level,label,seconds)
                k=fact["classification"]
                assert fact["cut"]==t and fact["entry_authorized"] is False and t<END
                grade="accepted" if json.loads(data)["accepted"] else "not_accepted"
                outcomes[f"{kind}:{grade}:{k}"]+=1
                tally[k]+=1
                checked.append(fact)
            counts[frame]=dict(tally)
            comparison[frame]=dict(outcomes)
            digest_by_frame[frame]=sha256(encode(checked)).hexdigest()
    result={"source_sha256":actual,"evaluation_year":2025,"scope":"C2 emitted candidates only",
            "entry_authorized":False,"opened_oos":False,"counts":counts,
            "comparison_not_accuracy":comparison,"stream_sha256":digest_by_frame}
    dest.mkdir(parents=True,exist_ok=True)
    freeze(dest/"recibo_hsi02.json",encode(result))
    return result


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle",type=Path)
    ap.add_argument("dest",type=Path)
    a=ap.parse_args()
    print(json.dumps(audit(a.bundle.resolve(),a.dest.resolve()),indent=2,sort_keys=True))
