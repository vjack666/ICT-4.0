"""C4 lab annotation over frozen C2; it cannot emit a BOS, CHoCH or order."""
from collections import Counter
from contextlib import closing
from decimal import Decimal
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sqlite3

from preparar_revision_c2 import digest, encode, freeze, START, END
from metodologia_causal_c2 import week, EXPECTED

REPLAY_BEGIN = 1704067200
RECROSS = "REOPEN_RECROSS_OBSERVED"
JUMP = "REOPEN_JUMP_NO_RECROSS"
UNKNOWN = "REOPEN_GEOMETRY_UNVERIFIED"


def describe(bar, level, side, prior, level_known, continuity):
    """An observation at bar close only. Equality is a touch, not a recross."""
    if (continuity!=EXPECTED or side not in {"UP","DOWN"} or
        not prior["known"]<=bar["open_broker_epoch"]<bar["closed_by_broker_epoch"] or
        level_known>bar["open_broker_epoch"]):
        return UNKNOWN
    num=lambda x:Decimal(str(x))
    o,h,l,c,p,n=map(num,(bar["open"],bar["high"],bar["low"],bar["close"],prior["close"],level))
    if min(o,c)<l or max(o,c)>h or l>h:
        raise ValueError("Inconsistent OHLC.")
    if side=="UP":
        return (RECROSS if l<n else JUMP) if p<=n<min(o,c) else UNKNOWN
    return (RECROSS if h>n else JUMP) if p>=n>max(o,c) else UNKNOWN


def level_id(level):
    return sha256(str(Decimal(str(level)).normalize()).encode()).hexdigest()


def nodes_at(db, cut):
    """One directed evidence graph; read only events known by the cut."""
    sql="""SELECT j.id,j.frame,j.t,j.data,c.id,c.data,p.id,p.t,p.data,q.id,q.data,
                  prior.id,prior.t,prior.data,g.id,g.data
           FROM nodes j
           JOIN edges ec ON ec.src=j.id AND ec.relation='break_close' JOIN nodes c ON c.id=ec.dst
           JOIN edges ep ON ep.src=j.id AND ep.relation='broken' JOIN nodes p ON p.id=ep.dst
           JOIN edges eg ON eg.src=j.id AND eg.relation='current_boundary' JOIN nodes g ON g.id=eg.dst
           JOIN edges ed ON ed.src=g.id AND ed.relation='previous' JOIN nodes prior ON prior.id=ed.dst
           LEFT JOIN nodes q ON q.id='C2:'||j.frame||':BIAS:'||prior.t||':0'
           WHERE j.method='C2' AND j.kind='REOPEN_JUMP' AND j.t>=? AND j.t<=?
           ORDER BY j.t,j.frame,j.id"""
    result=[]
    for jid,frame,t,j,cid,c,pid,pt,p,qid,q,prid,prt,pr,gid,g in db.execute(sql,(REPLAY_BEGIN,cut)):
        a,bar,level,prev,b=map(json.loads,(j,c,p,pr,g))
        context=json.loads(q) if q else {}
        if a["accepted"] is not False or bar["closed_by_broker_epoch"]!=t or pt>t or prt>t:
            raise ValueError("Pre-existing graph event is not a causal provisional jump.")
        classification=describe(bar,level["level"],a["direction"],{"known":prt,"close":prev["close"]},pt,b["label"])
        result.append({"id":"C4:"+jid,"at":t,"week":week(bar["open_broker_epoch"]),"frame":frame,
            "side":a["direction"],"level_fingerprint":level_id(level["level"]),"kind":classification,"prior_state":context.get("state","UNKNOWN"),
            "close_confirmation_only":True,"accepted_as_bos":False,"market_continuity_certified":False,
            "entry_authorized":False,
            "parents":{"opening_event":jid,"closed_candle":cid,"known_level":pid,"prior_candle":prid,
                       "continuity_hypothesis":gid,**({"prior_structure":qid} if q is not None else {})}})
    return result


def run(input_dir, out):
    graph=input_dir/"estructura.sqlite3"
    orig=json.loads((input_dir/"recibo.json").read_bytes())
    if digest(graph)!=orig["sqlite_sha256"] or set(orig["variants"])!={"C","C2"} or orig["entry_authorized"]:
        raise ValueError("Unexpected lab input.")
    with closing(sqlite3.connect(graph.as_uri()+"?mode=ro",uri=True)) as db:
        events=nodes_at(db,END-1)
        for i in sorted({e["at"] for e in events}):
            for cut in (i-1,i):
                if nodes_at(db,cut)!=[e for e in events if e["at"]<=cut]:
                    raise ValueError("Reclassification used future bars.")
        held=[e for e in events if e["at"]>=START]
        # Confirm every new node points back to real known evidence.
        for e in events:
            for p in e["parents"].values():
                item=db.execute("SELECT t FROM nodes WHERE id=?",(p,)).fetchone()
                if not item or item[0]>e["at"]:
                    raise ValueError("Incomplete/future edge.")
        # Cross-check classifications against the previously sealed blind panel
        # must be done after the overlay is frozen; this module reads only C2.
        counters=Counter(e["kind"] for e in held)
        by_frame=Counter(f'{e["kind"]}/{e["frame"]}' for e in held)
    if digest(graph)!=orig["sqlite_sha256"]:
        raise ValueError("Input changed during observation.")
    out.mkdir(parents=True,exist_ok=True)
    fingerprint=freeze(out/"overlay_grafo_c4.json",encode({"events":events,"source_sha256":orig["sqlite_sha256"]}))
    summary={"events_2025":len(held),"counts":dict(counters),"by_frame":dict(by_frame),
             "recross_weeks":len({e["week"] for e in held if e["kind"]==RECROSS}),
             "recross_prior_states":dict(Counter(e["prior_state"] for e in held if e["kind"]==RECROSS)),
             "prefix_cut_checks":2*len({e["at"] for e in events}),"added_bos":0,"changed_bias":0,
             "source_sha256":orig["sqlite_sha256"],"overlay_sha256":fingerprint,"entry_authorized":False}
    freeze(out/"recibo_c4.json",encode(summary))
    return summary


def crosscheck(out, blind):
    overlay=json.loads((out/"overlay_grafo_c4.json").read_bytes())["events"]
    labels=json.loads((blind/"etiquetas_geometria_selladas.json").read_bytes())
    panel=json.loads((blind/"panel_sin_marcas.json").read_bytes())["cases"]
    wanted=[x for x in panel if labels[x["id"]]=="APERTURA_MAS_ALLA_CON_RECRUCE_OBSERVABLE"]
    matched=[]
    for case in wanted:
        o=case["observation"]
        hits=[e for e in overlay if (e["at"],e["frame"],e["side"],e["level_fingerprint"],e["kind"])==
              (o["t"],o["frame"],o["side"],level_id(o["level"]),RECROSS)]
        if len(hits)!=1:
            raise ValueError("Blind recross was not uniquely reproduced.")
        matched.append(case["id"])
    result={"blind_matches":len(matched),"blind_recrosses":len(wanted),
            "no_structural_acceptance_inferred":True}
    freeze(out/"control_ciego_c4.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--blind",type=Path)
    a=p.parse_args()
    result=run(a.input_dir.resolve(),a.out.resolve())
    if a.blind:
        result["blind"]=crosscheck(a.out.resolve(),a.blind.resolve())
    print(json.dumps(result,sort_keys=True))
