"""Offline causal overlay and clustered controls; does not import detector code."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from math import log
from pathlib import Path
import argparse
import json
import sqlite3

from preparar_revision_c2 import START, END, STEP, digest, encode, freeze

SIDE = {"BULLISH":"UP","BEARISH":"DOWN"}
EXPECTED = "EXPECTED_WEEKEND_UNVERIFIED"


def week(epoch):
    d=datetime.fromtimestamp(epoch,timezone.utc).date()
    if d.weekday()==6:
        d+=timedelta(days=1)
    return (d-timedelta(days=d.weekday())).isoformat()


def layer(cards,scale):
    """Second axis: describe a move without changing the original bias."""
    out=[]
    favorable=holder=prior=None
    last_direction=None
    for c in cards:
        state, close = c["state"],c["close"]
        support = c["anchor_id"]
        if state in SIDE:
            if not support or c["protected"] is None:
                raise ValueError("Directional state lacks a protected level.")
            up=state=="BULLISH"
            if (up and close<c["protected"]) or (not up and close>c["protected"]):
                raise ValueError("Directional state overshot its own protection.")
            if support!=holder:
                # Do not see/use the high or low of a future candle.
                favorable=close
                activity=("REVERSAL_CONFIRMED" if c["stage"]=="CONFIRMA_GIRO"
                          and last_direction and last_direction!=state else "STRUCTURE_CONFIRMED"
                          if not last_direction or last_direction!=state else "CONTINUATION_BOS")
                holder=support
            else:
                favorable=max(favorable,close) if up else min(favorable,close)
                activity=("RETRACEMENT_INTACT" if abs(log(close/favorable))>=scale else "TREND_HELD_NO_NEW_BOS")
            last_direction=state
            reason="protected_level_intact"
        else:
            favorable=holder=None
            if state=="NEUTRAL":
                activity="CONSOLIDATION_RANGE"
                reason="known_valid_high_and_low"
            elif state=="TRANSITION":
                activity="POSSIBLE_REVERSAL" if c["warning_now"] else "TRANSITION_NOT_CONFIRMED"
                reason="warning_without_confirming_bos" if c["warning_now"] else "no_confirming_bos_yet"
            elif state=="UNKNOWN":
                activity="UNCERTAINTY"
                hi,lo=c["extreme_up"], c["extreme_down"]
                rule = ("unverified_gap" if c["boundary"]=="UNRESOLVED_GAP" else
                        "no_current_extremes" if hi is None and lo is None else
                        "one_side_unconfirmed" if hi is None or lo is None else
                        "inconsistent_range" if hi<=lo else "unexplained")
                reason=rule
            else:
                raise ValueError("Unexpected bias.")
        if c["boundary"]=="UNRESOLVED_GAP":
            last_direction=None
        node={"id":c["bias_id"]+":diagnostic-v1","known_at":c["t"],"bias":state,
              "activity":activity,"reason":reason,"previous_diagnostic":prior,"basis":c["bias_id"],
              "active_break":support, "latest_protected":c["protected_id"],
              "boundary":c["boundary_id"], "entry_authorized":False}
        prior=node["id"]
        out.append(node)
    return out


def daily_rows(db,method):
    sql="""SELECT b.id,b.t,json_extract(b.data,'$.state'),
        json_extract(c.data,'$.close'),a.id,json_extract(a.data,'$.protected'),
        json_extract(a.data,'$.stage'),p.id,
        json_extract(h.data,'$.level'),json_extract(l.data,'$.level'),
        g.id,json_extract(g.data,'$.label'),z.t
      FROM nodes b
      JOIN edges ec ON ec.src=b.id AND ec.relation='cut' JOIN nodes c ON c.id=ec.dst
      LEFT JOIN edges ea ON ea.src=b.id AND ea.relation='active_structure' LEFT JOIN nodes a ON a.id=ea.dst
      LEFT JOIN edges ep ON ep.src=a.id AND ep.relation='protected' LEFT JOIN nodes p ON p.id=ep.dst
      LEFT JOIN edges eh ON eh.src=b.id AND eh.relation='UP' LEFT JOIN nodes h ON h.id=eh.dst
      LEFT JOIN edges el ON el.src=b.id AND el.relation='DOWN' LEFT JOIN nodes l ON l.id=el.dst
      LEFT JOIN edges eg ON eg.src=b.id AND eg.relation='boundary' LEFT JOIN nodes g ON g.id=eg.dst
      LEFT JOIN edges ez ON ez.src=b.id AND ez.relation='last_choch_reference' LEFT JOIN nodes z ON z.id=ez.dst
      WHERE b.method=? AND b.frame='D1' AND b.kind='BIAS' AND b.t<?
      ORDER BY b.t"""
    for row in db.execute(sql,(method,END)):
        names=("bias_id","t","state","close","anchor_id","protected","stage","protected_id","extreme_up",
               "extreme_down","boundary_id","boundary","last_choch")
        d=dict(zip(names,row,strict=True))
        # A gap through a protected level is also a warning, not a reversal.
        gap_warn=db.execute("""SELECT EXISTS(SELECT 1 FROM nodes WHERE method=? AND frame='D1'
            AND kind='REOPEN_JUMP' AND t=? AND json_extract(data,'$.stage')='PROTECTED_REOPEN')""",
            (method,d["t"])).fetchone()[0]
        d["warning_now"]=d["last_choch"]==d["t"] or bool(gap_warn)
        yield d


def protection_audit(db):
    sql="""SELECT a.method,a.frame,count(*),
            sum(p.id IS NULL OR q.id IS NULL OR c.id IS NULL OR p.t>json_extract(c.data,'$.open_broker_epoch')
                 OR q.t>json_extract(c.data,'$.open_broker_epoch')
                 OR json_extract(p.data,'$.direction')=json_extract(q.data,'$.direction')
                 OR CASE WHEN json_extract(p.data,'$.direction')='UP'
                      THEN json_extract(c.data,'$.close')<=json_extract(p.data,'$.level')
                        OR json_extract(c.data,'$.close')<=json_extract(q.data,'$.level')
                      ELSE json_extract(c.data,'$.close')>=json_extract(p.data,'$.level')
                        OR json_extract(c.data,'$.close')>=json_extract(q.data,'$.level') END)
          FROM nodes a
          LEFT JOIN edges ep ON ep.src=a.id AND ep.relation='broken' LEFT JOIN nodes p ON p.id=ep.dst
          LEFT JOIN edges eq ON eq.src=a.id AND eq.relation='protected' LEFT JOIN nodes q ON q.id=eq.dst
          LEFT JOIN edges ec ON ec.src=a.id AND ec.relation='break_close' LEFT JOIN nodes c ON c.id=ec.dst
          WHERE a.kind='BOS' AND json_extract(a.data,'$.accepted')=1 AND a.t>=? AND a.t<?
          GROUP BY a.method,a.frame"""
    return {f"{m}/{f}":{"checks":n,"violations":bad} for m,f,n,bad in db.execute(sql,(START,END))}


def active_checks(db):
    sql="""SELECT b.method,b.frame,count(*),
          sum(a.id IS NULL OR p.id IS NULL OR c.id IS NULL OR a.t>b.t OR p.t>a.t
             OR CASE WHEN json_extract(b.data,'$.state')='BULLISH'
                  THEN json_extract(c.data,'$.close')<json_extract(p.data,'$.level')
                  ELSE json_extract(c.data,'$.close')>json_extract(p.data,'$.level') END)
        FROM nodes b
        LEFT JOIN edges ea ON ea.src=b.id AND ea.relation='active_structure'
        LEFT JOIN nodes a ON a.id=ea.dst
        LEFT JOIN edges ep ON ep.src=a.id AND ep.relation='protected' LEFT JOIN nodes p ON p.id=ep.dst
        LEFT JOIN edges ec ON ec.src=b.id AND ec.relation='cut' LEFT JOIN nodes c ON c.id=ec.dst
        WHERE b.kind='BIAS' AND b.t>=? AND b.t<? AND json_extract(b.data,'$.state') IN ('BULLISH','BEARISH')
        GROUP BY b.method,b.frame"""
    return {f"{m}/{f}":{"checks":n,"violations":bad} for m,f,n,bad in db.execute(sql,(START,END))}


def clusters(db):
    # Count distinct week/reopening observations rather than correlated frames.
    group=defaultdict(Counter)
    blind=defaultdict(list)
    sql="""SELECT b.frame,b.t,json_extract(c.data,'$.open_broker_epoch')
           FROM nodes b JOIN edges e ON b.id=e.src AND e.relation='observed' JOIN nodes c ON c.id=e.dst
          WHERE b.method='C' AND b.kind='BOUNDARY' AND json_extract(b.data,'$.label')=?
          AND b.t>=? AND b.t<? ORDER BY b.t,b.frame"""
    for frame,t,opened in db.execute(sql,(EXPECTED,START,END)):
        group[week(opened)]["observed_"+frame]+=1
    sql="""SELECT a.method,a.frame,a.t,a.kind,json_extract(a.data,'$.direction'),p.t,
          json_extract(p.data,'$.level'),c.data
          FROM nodes a
          JOIN edges e ON e.src=a.id AND e.relation='current_boundary' JOIN nodes b ON b.id=e.dst
          JOIN edges ep ON ep.src=a.id AND ep.relation='broken' JOIN nodes p ON p.id=ep.dst
          JOIN edges ec ON ec.src=a.id AND ec.relation='break_close' JOIN nodes c ON c.id=ec.dst
          WHERE json_extract(b.data,'$.label')=? AND a.t>=? AND a.t<?
           AND (a.kind='REOPEN_JUMP' OR (a.kind='BOS' AND json_extract(a.data,'$.accepted')=1))
          ORDER BY a.method,a.frame,a.t,p.id"""
    for m,f,t,k,side,known,level,raw in db.execute(sql,(EXPECTED,START,END)):
        c=json.loads(raw)
        opened=c["open_broker_epoch"]
        bucket=week(opened)
        gap=(c["open"]>level if side=="UP" else c["open"]<level)
        group[bucket][f"{m}/{k}/"+("ALREADY_BEYOND" if gap else "OPEN_NOT_BEYOND")]+=1
        if known<=opened and bucket!="2025-04-07":
            prev=db.execute("""SELECT t,json_extract(data,'$.close') FROM nodes WHERE method='C'
              AND frame=? AND kind='CANDLE' AND t<? ORDER BY t DESC LIMIT 1""",(f,t)).fetchone()
            if prev:
                case={"t":t,"frame":f,"side":side,"known":known,"level":level,
                      "previous_t":prev[0],"previous_close":prev[1], "bar":{k:c[k] for k in
                      ("open_broker_epoch","open","high","low","close")}}
                identifier=sha256(encode(["c2-controls-v1",case])).hexdigest()[:16]
                blind[bucket].append((identifier,case,k,gap))
    # Max one packet case per reopening; no result/variant leaks into the reviewer view.
    panel=[]
    for b,choices in sorted(blind.items()):
        ident,case,_,_=min(choices,key=lambda x:x[0])
        panel.append({"id":ident,"week_on_broker_axis":b,"observation":case})
    return dict(group),panel


def historical_audit(source,dest):
    receipt=json.loads((source/"recibo.json").read_bytes())
    path=source/"estructura.sqlite3"
    if digest(path)!=receipt["sqlite_sha256"] or set(receipt["variants"])!={"C","C2"}:
        raise ValueError("Wrong or changed lab graph.")
    summary={}
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        guard=protection_audit(db)
        active_guard=active_checks(db)
        cohort,controls=clusters(db)
        for m in ("C","C2"):
            cards=list(daily_rows(db,m))
            overlay=layer(cards,receipt["scales"]["D1"])
            # Strong prefix check: every historical decision yields the same receipt
            # even if the input sequence is cut immediately at that decision.
            for i,n in enumerate(overlay):
                if n["known_at"]>=START and layer(cards[:i+1],receipt["scales"]["D1"])[-1]!=n:
                    raise ValueError("D1 overlay used future information.")
            current=[x for x in overlay if x["known_at"]>=START]
            durations=[]
            elapsed=0
            for x in current:
                if x["bias"]=="TRANSITION":
                    elapsed+=1
                elif elapsed:
                    durations.append(elapsed)
                    elapsed=0
            if elapsed:
                durations.append(elapsed)
            if len(current)!=259 or any(x["reason"]=="unexplained" for x in current):
                raise ValueError("Unexplained daily state or incorrect replay bounds.")
            summary[m]={"daily":259,"transition_runs":durations,"movement":dict(Counter(x["activity"] for x in current)),
                        "uncertainty":dict(Counter(x["reason"] for x in current if x["bias"]=="UNKNOWN")),
                        "unknown_replay_dates":[date_only(x["known_at"]) for x in current if x["bias"]=="UNKNOWN"]}
            freeze(dest/f"overlay_{m}_D1.json",encode(overlay))
    aggregates=Counter()
    for counts in cohort.values():
        aggregates.update(counts)
    clustered_hits={k:sum(v[k]>0 for v in map(Counter,cohort.values())) for k in aggregates if "/" in k}
    result={"week_count":len(cohort),"frame_boundaries":{k:v for k,v in aggregates.items() if k.startswith("observed")},
        "reopening_marks":{k:v for k,v in aggregates.items() if "/" in k},
        "clusters_by_mark":clustered_hits,"protected_checks":guard,"active_protection_checks":active_guard,"D1":summary,
        "blind_control_weeks_excluding_april7":len(controls),"independent_labels_complete":False,
        "entry_authorized":False,"opened_oos":False,"source_sha256":receipt["sqlite_sha256"]}
    freeze(dest/"control_ciego_local.json",encode({"cases":controls}))
    freeze(dest/"grupos_reapertura_local.json",encode(cohort))
    freeze(dest/"recibo_metodologia.json",encode(result))
    return result


def date_only(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%Y-%m-%d")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("destination",type=Path)
    a=p.parse_args()
    a.destination.mkdir(parents=True,exist_ok=True)
    print(json.dumps(historical_audit(a.source.resolve(),a.destination.resolve()),sort_keys=True))
