"""Read-only E05/E06 separation of structural detection and setup admission."""
from bisect import bisect_right
from collections import Counter
from contextlib import closing
from itertools import groupby
import argparse
import json
from pathlib import Path
import sqlite3
import sys

from ensayar_fractal_estructural import ROOT, END, SPLIT, sealed, FROZEN_DEVELOPMENT_CAPTURE
from preparar_revision_c2 import digest,encode,freeze
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from construir_memoria import empty, integrate, streams
from expectativas import advance,initial
from replay import m15_gap


def graph_context(folder):
    p=folder/"estructura.sqlite3"
    seal=json.loads((folder/"recibo.json").read_bytes())
    if digest(p)!=seal["sqlite_sha256"] or seal["entry_authorized"]:
        raise ValueError("Unverified C/C2 comparison graph.")
    with closing(sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)) as db:
        r=db.execute("""SELECT t,json_extract(data,'$.state') FROM nodes WHERE method='C2'
                        AND frame='D1' AND kind='BIAS' ORDER BY t""").fetchall()
        stats=db.execute("""SELECT frame, kind, count(*) FROM nodes WHERE method='C2' AND t>=? AND t<?
          AND (kind IN ('EXTREME','FVG') OR (kind IN ('BOS','CHoCH') AND json_extract(data,'$.accepted')=1))
          GROUP BY frame,kind ORDER BY frame,kind""",(SPLIT,END)).fetchall()
    return [t for t,_ in r],[s for _,s in r],stats,seal


def strip_daily(batch,bars):
    return [e for e in batch if e["frame"]!="D1"],{f:r for f,r in bars.items() if f!="D1"}


def run(source,graph_dir,out):
    closes,states,structure,seal=graph_context(graph_dir)
    if digest(source)!=seal["capture_sha256"]:
        raise ValueError("Setup source is not the same development symbol/capture.")
    cap=sealed.validate(json.loads(source.read_bytes()))
    if cap["symbol"]!="EURUSD" or cap["capture_id"]!=FROZEN_DEVELOPMENT_CAPTURE:
        raise ValueError("Cannot audit an unrelated or reserved capture.")
    index={f:{r["closed_by_broker_epoch"]:r for r in v["rows"] if r["closed_by_broker_epoch"]<END}
           for f,v in cap["frames"].items()}
    orig,masked=initial("EURUSD"),initial("EURUSD")
    integrated=empty()
    directions={}
    cases={}
    changed=0
    setup_h4=Counter()
    m15=Counter()
    seen_before=set()
    gaps=Counter()
    for t,group in groupby(streams(cap,END-1),key=lambda e:e["available_at"]):
        events=[integrate(integrated,e) for e in group]
        bars={e["frame"]:index[e["frame"]][t] for e in events if e["kind"]=="CANDLE"}
        batch=m15_gap(events,orig["frames"]["M15"])
        actual=advance(orig,batch,bars)
        cut,no_d1=strip_daily(batch,bars)
        shadow=advance(masked,cut,no_d1) if cut else {"changes":[],"m15":False}
        if actual!=shadow and (actual["changes"]!=shadow["changes"] or actual["m15"]!=shadow["m15"]):
            changed+=1
        if t<SPLIT:
            seen_before.update(e["case_id"] for e in actual["changes"])
            continue
        pos=bisect_right(closes,t)-1
        if pos<0:
            raise ValueError("No valid past daily status.")
        ctx=states[pos]
        if actual["m15"]:
            m15[ctx]+=1
        for e in batch:
            if e["frame"]=="H4":
                k,p=e["kind"],e["payload"]
                if k=="STRUCTURE" and p["type"]=="BOS":
                    setup_h4["BOS_H4"]+=1
                if k=="OBJECT_CREATED" and p["type"]=="FVG":
                    setup_h4["FVG_H4"]+=1
                if k=="SCENARIO" and p["state"]=="ZONA":
                    setup_h4["ZONA_H4_PROPUESTA"]+=1
        for e in actual["changes"]:
            ident=e["case_id"]
            if ident in seen_before:
                continue
            stage=e["state"]
            if stage=="EN_ESPERA":
                case=orig["pending"][ident]
                directions[ident]=case["direction"]
                cases[ident]={"phases":[],"context_at_birth":ctx,"actual_direction":case["direction"]}
            if ident not in cases:
                raise ValueError("Case missing auditable birth.")
            cases[ident]["phases"].append(stage)
            if stage=="SIN_EVIDENCIA":
                gaps[e["evidence"]["frame"]]+=1
    if changed or masked["daily"]["bias"]!="UNKNOWN" or any(orig["frames"][f]!=masked["frames"][f]
                                                            for f in ("H4","H1","M15")):
        raise ValueError("D1 ablation affected setup transitions.")
    outcome=Counter(x["phases"][-1] for x in cases.values())
    if outcome!=Counter({"CONFIRMADO":7,"INVALIDADO":19,"SIN_EVIDENCIA":6}) or sum(m15.values())!=24855:
        raise ValueError("Did not reproduce the frozen 2025 comparison.")
    def strict(x):
        return x["context_at_birth"]==("BULLISH" if x["actual_direction"]=="UP" else "BEARISH")
    result={"lower_frame_structure":{f:{k:n for ff,k,n in structure if ff==f} for f in ("H4","H1","M15")},
          "h4_zone_funnel":dict(setup_h4),"replay_cuts_m15":sum(m15.values()),
          "starts":len(cases),"h1_touches":sum("TOCADO_H1" in x["phases"] for x in cases.values()),
          "terminal":dict(outcome),"no_evidence_by_frame":dict(gaps),
          "birth_context":dict(Counter(x["context_at_birth"] for x in cases.values())),
          "confirmed_context_at_birth":dict(Counter(x["context_at_birth"] for x in cases.values() if x["phases"][-1]=="CONFIRMADO")),
          "d1_remove_changed_transitions_or_m15_ticks":changed,
          "counterfactual_confirmed_kept_if_d1_direction_mandatory_at_birth":sum(strict(x) and x["phases"][-1]=="CONFIRMADO" for x in cases.values()),
          "counterfactual_starts_kept_if_d1_direction_mandatory_at_birth":sum(strict(x) for x in cases.values()),
          "graph_source_sha256":seal["sqlite_sha256"],"opened_oos":False,"entry_authorized":False}
    out.mkdir(parents=True,exist_ok=True)
    freeze(out/"recibo_e05_e06.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("graph_dir",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.source.resolve(),a.graph_dir.resolve(),a.output.resolve()),sort_keys=True))
