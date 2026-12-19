"""Four-case D1 gate receipt. Reuse frozen sources and MSG V2; no certification."""
import argparse
from math import log
from statistics import median
import json
from pathlib import Path

from adjudicar_episodios_d1 import SPLIT, context, read_case
from contrastar_transferencia_d1 import inspect, O, T
from contrastar_fractales_sin_corredor_hsi import extract, lane
from grafo_estructural_msg import journal
from proyectar_msg_v2 import LIFECYCLE

CASES = {
    "F-0FEFBCD4":("USDJPY",1466121600,"fixed",True),
    "F-1D812822":("AUDUSD",1333497600,"displacement",False),
    "F-48A05379":("USDJPY",1462147200,"fixed",True),
    "F-92C84F2D":("AUDUSD",1402617600,"displacement",True),
}


def close_gate(manifest):
    findings={}
    for alias,(symbol,cut,method,control) in CASES.items():
        bars,sha=read_case(manifest,symbol,cut)
        scale=median(log(b["high"]/b["low"]) for b in bars if b[T]<SPLIT)
        v=inspect(bars,symbol,method,scale,True,hierarchy=control)
        a=v["old"]; b=v["new"]; target=v["new_target"]
        events=journal(bars,context(bars,scale),method,scale,symbol=symbol,tolerate_96h=True)
        topology={e["id"]:e for e in events}
        inner=next((e for e in reversed(events) if e["lane"]=="inner" and e["kind"] in LIFECYCLE
                    and e["at"]<=bars[-1][O]),None)
        anchor_grant=next((e for e in reversed(events) if inner and e["object_id"]==inner["object_id"] and
                           e["lane"]=="inner" and e["at"]<=bars[-1][O] and e["kind"] in {"ACQUIRED","RESUMED"}),None)
        original_target=None
        if anchor_grant:
            cause=topology.get(anchor_grant["references"]["evidence"])
            if cause and cause["kind"]=="BOS":
                at=next(i for i,row in enumerate(bars) if row[T]==cause["at"])
                pivots,seg,labels=extract(bars,method,False,scale,tolerate_96h=True)
                original_target=lane(bars,pivots,seg,labels)[at-1]["cap"] if at else None
        original=v.get("parent_test") or {}
        # A newly granted protector must already be known at the opening of its BOS bar.
        if b and (b["payload"]["point"]["known"]>v["case_open"] or target["available_at"]>v["case_open"]):
            raise ValueError("Retrospective authority")
        strict=all(original.get(k,False) for k in ("eligible_live_parent_and_higher_bos",
                                                   "closes_beyond_original_cap","higher_target_at_or_beyond_original_cap"))
        findings[alias]={"source_sha256":sha,"symbol":symbol,"method":method,"previous_external":a,"new_external":b,
            "prior_internal_pivot":inner,"was_internal_active":bool(inner and inner["payload"]["validity"]=="ACTIVE"),
            "original_external_target":original_target,"target_at_open":v["cap_at_open"],
            "decisive_candle":bars[-1],"qualifying_target":target,"authority_trace":v["cut_events"],
            "strict_lab_witness":strict,"parent_and_original_target_check":original,
            "immutable_prefix_and_msg_parity":v["projection_verified"]}
    return {"findings":findings,"engine_changed":False,"promotion_certified":False,
            "d1_freeze_eligible":False,"holdout_opened":False,"entry_authorized":False}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest",type=Path)
    cli.add_argument("private_report",type=Path)
    args=cli.parse_args()
    receipt=close_gate(args.manifest)
    with args.private_report.open("x",encoding="utf8") as f:json.dump(receipt,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:(v["previous_external"]["price"] if v["previous_external"] else None,
                         v["new_external"]["price"] if v["new_external"] else None,v["strict_lab_witness"])
                      for k,v in receipt["findings"].items()}))
