"""Development-only falsification of authority transfer, using the existing MSG V2 journal."""
import argparse
import json
from math import log
from pathlib import Path
from statistics import median

from adjudicar_episodios_d1 import CASES, SPLIT, context, read_case
from contrastar_fractales_sin_corredor_hsi import extract, lane
from contrastar_msg_exploratorio_d1 import reciprocal_rows
from grafo_estructural_msg import journal, validate
from proyectar_msg_v2 import LIFECYCLE, project, structural_states
from reconstruir_autoridad_sla_d1 import hierarchy_liquidity_case, O, T

HIERARCHY = {
    "JER-01": ("AUDUSD",1395792000), "JER-02": ("USDJPY",1471392000),
    "JER-03": ("USDJPY",1466121600), "JER-04": ("USDJPY",1462147200),
    "JER-05": ("USDJPY",1459900800), "JER-06": ("AUDUSD",1402617600),
    "JER-07": ("USDJPY",1508889600), "JER-08": ("USDJPY",1522022400),
}
# One-bar-before states in the same ten prefixes are matched no-lookahead controls.


def severity(bars, point, grant_at):
    low = point["side"] == "DOWN"
    price = point["level"]
    beyond = (lambda p: p < price) if low else (lambda p: p > price)
    relevant = [b for b in bars if b[O] >= grant_at]
    return {
        "opening_beyond": [b[T] for b in relevant if beyond(b["open"])],
        "closing_beyond": [b[T] for b in relevant if beyond(b["close"])],
        "wick_only": [b[T] for b in relevant if
            beyond(b["low" if low else "high"]) and not beyond(b["open"]) and not beyond(b["close"])],
    }


def inspect(rows, symbol, method, scale, wide, *, hierarchy=False):
    cut, opened = rows[-1][T], rows[-1][O]
    snap=context(rows,scale)
    events=journal(rows,snap,method,scale,symbol=symbol,tolerate_96h=wide)
    validate(events)
    pre = rows[:-1]
    pre_events = journal(pre,context(pre,scale),method,scale,symbol=symbol,tolerate_96h=wide)
    if pre_events != [e for e in events if e["at"]<=pre[-1][T]]:
        raise ValueError("prefix mismatch")
    states,labels=structural_states(rows,method,scale,tolerate_96h=wide)
    frames,_=project(events,[pre[-1][T],cut],states,labels,split_bias=True)
    prefix_states,prefix_labels=structural_states(pre,method,scale,tolerate_96h=wide)
    prefix,_=project(pre_events,[pre[-1][T]],prefix_states,prefix_labels,split_bias=True)
    single,_=project(events,[cut],states,labels,split_bias=True)
    if (prefix[0]!=frames[0] or single[0]["dashboard"]!=frames[-1]["dashboard"] or
        any(single[0]["delta"][k]!=frames[0]["delta"][k]+frames[1]["delta"][k] for k in single[0]["delta"])):
        raise ValueError("MSG V2 mismatch")
    points,seg,_=extract(rows,method,False,scale,tolerate_96h=wide)
    stream=lane(rows,points,seg,labels)
    byid={e["id"]:e for e in events}
    outer=[e for e in events if e["lane"]=="outer" and e["kind"] in LIFECYCLE]
    old=next((e for e in reversed(outer) if e["at"]<=opened),None)
    last=outer[-1] if outer else None
    acquired=[e for e in outer if e["at"]==cut and e["kind"]=="ACQUIRED"]
    if len(acquired)>1:
        raise ValueError("Ambiguous allocation")
    new=acquired[0] if acquired else None
    hist=None
    if old:
        born=next((e for e in reversed(outer) if e["at"]<=opened and
                   e["object_id"]==old["object_id"] and e["kind"]=="ACQUIRED"),None)
        hist=severity(rows,old["payload"]["point"],born["at"]) if born else None
    bos=byid[new["references"]["evidence"]] if new else None
    tgt=byid[bos["references"]["target"]] if bos else None
    cap=stream[-2]["cap"]
    old_alloc=next((e for e in reversed(outer) if old and e["at"]<=opened and
                    e["object_id"]==old["object_id"] and e["kind"]=="ACQUIRED"),None)
    old_bos=byid[old_alloc["references"]["evidence"]] if old_alloc else None
    old_target=byid[old_bos["references"]["target"]] if old_bos else None
    # Check the independent close and the actual pivot provenance, not only the BOS label.
    if bos and (bos["kind"]!="BOS" or tgt["available_at"]>opened or
                byid[bos["references"]["protection"]]["available_at"]>opened or
                bos["payload"]["scope"]!="EXTERNAL_CANDIDATE"):
        raise ValueError("Unexpected provisional grant")
    active=bool(old and old["payload"]["validity"]=="ACTIVE")
    same=(old["payload"]["point"]["side"]==new["payload"]["point"]["side"]) if old and new else None
    clear=hist is not None and not any(hist.values())
    status=("ACTIVE_REPLACEMENT_INTACT" if active and new and clear else
            "ACTIVE_REPLACEMENT_WITH_INTERACTION" if active and new else
            "NEW_AFTER_SUSPENSION_OR_INVALIDATION" if old and new else
            "NEW_WITHOUT_PRIOR" if new else
            "RETAINS_ACTIVE" if active and last["id"]==old["id"] else
            "UNCHANGED_NON_ACTIVE" if old and last["id"]==old["id"] else "NO_NEW_GRANT")
    detail=hierarchy_liquidity_case(rows,snap,method,scale) if hierarchy and new and wide else None
    return {"status":status,"old":old,"new":new,"new_bos":bos,"current":last,
            "previous_grant_target":old_target,"cap_at_open":cap,"new_target":tgt,
            "integrity_since_old_grant":hist,"same_direction":same,
            "case_cut":cut,"case_open":opened,"boundary":labels[cut],
            "cut_events":[e for e in events if e["at"]==cut and e["kind"]!="CANDLE"],
            "parent_test":detail,"projection_verified":True}


def run(manifest):
    cases={}
    decisive = {"D1-002-BOS":("GBPUSD",1360108800), "D1-022-BOS":("EURGBP",1479945600)}
    for cid,(symbol,cut) in {**CASES,**decisive,**HIERARCHY}.items():
        rows,sha=read_case(manifest,symbol,cut)
        scale=median(log(b["high"]/b["low"]) for b in rows if b[T]<SPLIT)
        method="fixed" if symbol=="USDJPY" else "displacement"
        variants={}
        for mirrored,bars in ((False,rows),(True,reciprocal_rows(rows))):
            for wide in (False,True):
                name=("mirror_" if mirrored else "")+("96h" if wide else "conservative")
                variants[name]=inspect(bars,symbol,method,scale,wide,hierarchy=cid in HIERARCHY)
        cases[cid]={"symbol":symbol,"method":method,"source_sha256":sha,"variants":variants}
    for info in cases.values():
        v=info["variants"]
        for policy in ("96h","conservative"):
            original, mirror=v[policy], v["mirror_"+policy]
            label=lambda e:e["payload"]["point"]["side"] if e else None
            flipped=lambda e:{"UP":"DOWN","DOWN":"UP",None:None}[label(e)]
            if (original["status"],original["same_direction"],label(original["old"]),label(original["new"])) != (
                    mirror["status"],mirror["same_direction"],flipped(mirror["old"]),flipped(mirror["new"])):
                raise ValueError("Paired authority outcome is not direction-symmetric")
    return {"cases":cases,"entry_authorized":False,"holdout_opened":False,"read_only_diagnostic":True}


if __name__=="__main__":
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("report",type=Path)
    args=parser.parse_args()
    # Private evidence must never be written under tracked paths.
    with args.report.open("x",encoding="utf-8") as f:
        json.dump(run(args.manifest),f,ensure_ascii=False,indent=2)
        f.write("\n")
