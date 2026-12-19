"""Audit H4 lifecycle over immutable, pre-reserve MSG V2 databases."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import argparse
import sqlite3

from auditar_autoridad_h4 import (START, SPLIT, END, O, T, STEP, SYMBOLS, ancestry_nodes, boundary,
    demand, digest, dump, genealogy_index, genealogy_metrics, private_root, read_states, reconstruct,
    symmetry_probe, trace_authority)
from replay_fractal_h4 import packet
from statistics import median
from math import log


def audit(frames):
    ix=genealogy_index(frames)
    nodes, refs, at, bc=ix
    bars=[bc[f["cut"]]["payload"] for f in frames]
    _, standard, _, _=genealogy_metrics(frames,bars)
    series=trace_authority(frames)
    stats=Counter(cuts=0)
    picks={}
    outer_id=None
    seen=False
    out_sites={}
    last_lost=None
    prev=None
    retired=set()
    for i,row in enumerate(series):
        cut=row["cut"]
        dev=cut>=SPLIT
        stats["cuts"]+=dev
        raw=bars[i]
        state={**row}
        new=[nodes[uid] for uid in at[cut]]
        outer=[n for n in new if n["kind"]=="H4_AUTHORITY" and n["lane"]=="outer"]
        previous=outer_id
        def record(tag,event=None):
            if not dev: return
            stats[tag]+=1
            if 0<i<len(series)-1:
                ident=event["id"] if event else row["outer"] or row["reading"]
                # First eligible cut by category. No selection by agreement or magnitude.
                if tag not in picks:
                    assert nodes[ident]["at"]<=cut
                    links=ancestry_nodes(ix,[ident,previous,row["outer"],row["reading"]],cut)
                    picks[tag]=dict(index=i,cut=cut,event=ident,old=previous,new=row["outer"],
                                    nodes={k:nodes[k] for k in links},
                                    edges={k:{a:b for a,b in refs[k].items() if b in links} for k in links},
                                    candles=[dict(bars[j]) for j in (i-1,i,i+1)])
        for n in outer:
            d=n["payload"]; r=refs[n["id"]]; status=d["validity"]
            prior=r.get("h4_previous_authority")
            if status!="ACTIVE":
                if prior!=outer_id:
                    raise ValueError("Loss did not reference current authority")
                outer_id=None
                last_lost=n
                record(status.lower(),n)
                if status=="INVALIDATED":
                    assert nodes[r["h4_structural_cause"]]["kind"]=="CHOCH"
                    retired.add(nodes[r["h4_previous_protection"]]["object_id"])
                    if not any(x["payload"]["validity"]=="ACTIVE" for x in outer):
                        record("choch_no_new_same_cut",n)
                continue
            a=nodes[r["h4_structural_cause"]]
            target=nodes[r["h4_target"]]; guard=nodes[r["h4_new_protection"]]; leg=nodes[r["h4_leg"]]
            assert a["kind"]=="BOS" and a["at"]==cut
            assert refs[leg["id"]]["hierarchy_end"]==target["id"] and refs[leg["id"]]["hierarchy_start"]==guard["id"]
            assert max(target["at"],guard["at"],leg["at"])<=raw[O] and guard["object_id"] not in retired
            assert prior==outer_id
            suffix="up" if d["direction"]=="UP" else "down"
            if dev: stats["grants_"+suffix]+=1
            if not seen:
                record("first_development",n)
                if not dev: stats["first_warmup"]+=1
                stats["first_lineage_strict"]+=max(target["at"],guard["at"],leg["at"])<raw[O]
                stats["first_lineage_at_open"]+=max(target["at"],guard["at"],leg["at"])==raw[O]
                if i<len(series)-1:
                    links=ancestry_nodes(ix,[n["id"],row["reading"]],cut)
                    picks["initial_context_or_dev"]=dict(index=i,cut=cut,event=n["id"],old=None,new=n["id"],
                            nodes={k:nodes[k] for k in links},edges={k:{a:b for a,b in refs[k].items() if b in links} for k in links},
                            candles=[dict(bars[j]) for j in (i-1,i,i+1)])
            seen=True
            if prior:
                old_grant=nodes[prior]; old_guard=nodes[refs[prior]["h4_new_protection"]]
                old_target=nodes[refs[prior]["h4_target"]]
                s=1 if suffix=="up" else -1
                assert d["direction"]==old_grant["payload"]["direction"] and s*(target["price"]-old_target["price"])>0
                record("replacement",n)
                if old_guard["object_id"]!=guard["object_id"]:
                    record("replacement_distinct_guard",n)
                    p=old_guard["price"]
                    if raw["low"]>p if s>0 else raw["high"]<p:
                        record("replacement_without_touch_"+suffix,n)
                    if all(s*(b["close"]-p)>=0 for b in bars[out_sites[prior]:i+1]):
                        record("replacement_without_prior_close_breach",n)
            elif last_lost:
                prev_auth=nodes[refs[last_lost["id"]]["h4_previous_authority"]]
                if prev_auth["payload"]["direction"]!=d["direction"]:
                    record("opposite_after_"+last_lost["payload"]["validity"].lower(),n)
                    assert last_lost["at"]<cut, "Opposite grant not shown to be later"
                    assert refs[n["id"]]["h4_structural_cause"]!=refs[last_lost["id"]].get("h4_structural_cause")
            outer_id=n["id"]
            out_sites[outer_id]=i
            last_lost=None
        # Stronger than comparing names: compare the actual authority ID across the bar.
        if row["persists_without_grant"] and previous==row["outer"]==outer_id and not outer:
            record("persistence",nodes[outer_id])
        for n in new:
            if n["kind"]=="BOS" and n["lane"]=="inner":
                record("internal_bos",n)
                if not outer:
                    record("internal_without_transfer",n)
                    if previous and previous==row["outer"]:
                        record("internal_with_intact_external",n)
        if row["competing"]:
            assert len(row["competing"])>=2
            if not outer:
                record("unresolved_without_outer_change",nodes[row["competing"][0]["proposal"]])
            else:
                record("unresolved_with_independent_outer_event",nodes[row["competing"][0]["proposal"]])
                conflict_targets={c["target"] for c in row["competing"]}
                assert not any(refs[n["id"]].get("h4_target") in conflict_targets for n in outer if n["payload"]["validity"]=="ACTIVE")
        assert (row["outer"] if row["protector"] else None)==outer_id
        prev=raw
    return stats,picks,bars,standard,series


def load(db, method):
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)) as c:
        lo,hi=c.execute("select min(cut),max(cut) from frames where method=?",(method,)).fetchone()
        demand(lo is not None and START<=lo<SPLIT<=hi<END,"Source not bounded to 2024–2025")
        result=reconstruct(c,method,END-1)
        return result


def verify_prefix(rows, frames, symbol, view, indices, scale):
    method=view[0]
    for i in indices:
        p,_=packet(rows[:i+1],method,scale,symbol,closed_through=rows[i][T],
                   include_zones=True,atomic_hierarchy=view.endswith("_E01"))
        fresh=p["frames"][method]
        demand(fresh==frames[:i+1],f"Prefix mismatch {symbol} {view} index {i}")
    return len(indices)


def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument("base",type=Path)
    c.add_argument("out",type=Path)
    a=c.parse_args()
    base=private_root(a.base)
    out=private_root(a.out)
    out.mkdir(parents=True,exist_ok=False)
    all_rows={}; selection={}
    for sym in SYMBOLS:
        all_rows[sym]={}; selection[sym]={}
        for view in ("A","B","C","D","A_E01","B_E01"):
            method=view[0]; atomic=view.endswith("_E01")
            db=base/"E01_Confirmado_bcc20b7"/f"{sym}_{view}.sqlite3" if atomic else base/sym/"MSG_V2_AUTORIDAD_H4.sqlite3"
            sig=digest(db); frames=load(db,method)
            stats,picks,bars,recorded,series=audit(frames)
            scale=median(log(x["high"]/x["low"]) for x in bars if x[T]<SPLIT)
            assert symmetry_probe(frames,series)==0, f"Audit not symmetric: {sym} {view}"
            idx={0,len(frames)//2,len(frames)-1}
            # C is the predeclared primary visual view. A/B E01 illustrate abstention where observed.
            if view=="C":
                idx.update(p["index"] for p in picks.values())
            if atomic and "unresolved_without_outer_change" in picks:
                idx.add(picks["unresolved_without_outer_change"]["index"])
            count=verify_prefix(bars,frames,sym,view,sorted(idx),scale)
            with closing(sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
                for i in idx:
                    assert reconstruct(cx,method,frames[i]["cut"])==frames[:i+1]
            assert digest(db)==sig
            all_rows[sym][view]={"counts":dict(stats),"historical_authority_audit":recorded,
                                  "sqlite_sha256":sig,"prefixes_verified":count,"mirrored_cuts":len(frames)}
            selection[sym][view]=picks
            dump(out/"AGREGADO_CICLO_H4.json",{"scope":"2024_CONTEXT_2025_DEV","pairs":all_rows,"entry_authorized":False})
            dump(out/"INDICE_CASOS_PRIVADO.json",selection)
            print(sym,view,len(frames),count,flush=True)


if __name__=="__main__":
    main()
