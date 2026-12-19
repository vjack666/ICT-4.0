
"""Frozen H4 replay audit: price jumps and clock gaps are not synonyms."""
from collections import Counter
from pathlib import Path
import argparse

from auditar_ciclo_autoridad_h4 import load
from auditar_autoridad_h4 import (SPLIT,SYMBOLS,O,STEP,boundary,genealogy_index,read_states,
                                 private_root,dump,digest)


def geometry(side, price, prior_close, opened, closed):
    sign=1 if side=="DOWN" else -1
    a,b,c=(sign*(v-price) for v in (prior_close,opened,closed))
    if a>=0>b:
        return "JUMP_COMPROMISED" if c<0 else "JUMP_RECOVERED_IN_BAR"
    if a>=0 and b>=0>c:
        return "BODY_CROSS"
    return "OTHER"


def run(frames, mirror=False):
    nodes,refs,at,bars=genealogy_index(frames)
    states=read_states(frames)
    timeline=[]
    p0=None
    for i,f in enumerate(frames):
        cut=f["cut"]; bar=bars[cut]["payload"]
        cur=states[cut][1]["outer"]
        if p0 is not None:
            prev_cut=frames[i-1]["cut"]
            before=states[prev_cut][1]["outer"]
            pr=before["protection"]
            if pr:
                pr=nodes[pr["id"]]
                assert pr["kind"]=="FRACTAL_CONFIRMED" and pr["at"]<=bar[O]
            cont=boundary(p0,bar,STEP,tolerate_96h=True)
        else:
            before={}; pr=None; cont="START"
        def v(x):
            return 1/x if mirror else x
        side=pr["payload"]["side"] if pr else None
        if mirror and side is not None:side="UP" if side=="DOWN" else "DOWN"
        sign=1 if side=="DOWN" else -1
        raw=(v(p0["close"]),v(bar["open"]),v(bar["close"])) if p0 else None
        tag=geometry(side,v(pr["price"]),*raw) if pr else "OTHER"
        kinds=[]
        live=[]
        for ident in at[cut]:
            n=nodes[ident]
            if n["lane"]!="outer":continue
            if n["kind"] in {"BOS","CHOCH"}:kinds.append(n["kind"])
            if n["kind"]=="H4_AUTHORITY" and n["payload"]["validity"]=="ACTIVE":
                r=refs[ident]; cause=nodes[r["h4_structural_cause"]]
                assert cause["kind"]=="BOS" and cause["at"]==cut
                assert max(nodes[r[k]]["at"] for k in ("h4_target","h4_leg","h4_new_protection"))<=bar[O]
                live.append(ident)
        timeline.append(dict(cut=cut,boundary=cont,tag=tag,prior=before.get("authority"),after=cur["authority"],
            prior_guard=pr["id"] if pr else None,after_status=cur["status"],raw=raw,live=live,kinds=kinds,
            target=v(pr["price"]) if pr else None,sign=sign if pr else None))
        p0=bar
    return timeline


def episodes(timeline):
    """Single-state overlay, chronological only. A uses actual and never rewrites.
    B release requires new independent BOS; C can explicitly restore surviving incumbent.
    Separate same-candle return, which never triggers this suspension rule."""
    score=Counter()
    records=[]
    suspended={}
    snapshots=[]
    for i,f in enumerate(timeline):
        t=f["cut"]; eligible=t>=SPLIT
        if eligible:
            if f["tag"]!="OTHER":
                score[f["tag"]+"_"+f["boundary"]]+=1
                score["variant_active_levels_tested"]+=bool(f["prior_guard"])
            if f["prior_guard"]:score["has_protector_at_open"]+=1
        for rule,case in list(suspended.items()):
            d=case["sign"];p=case["target"];raw=f["raw"]
            # Evaluate a later cut only. An already-beyond open cannot fabricate a crossing into the old regime.
            independent=next((grant for grant in f["live"] if grant!=case["previous"]),None)
            continuous_return=(rule=="C" and f["boundary"]=="CONTINUOUS" and raw and
                               d*(raw[0]-p)<=0 and d*(raw[1]-p)<=0<d*(raw[2]-p)
                               and f["after"]==case["previous"] and f["after_status"]=="ACTIVE")
            if rule=="B" and continuous_return:raise AssertionError("B lacks an OHLC-only release")
            if rule=="C" and raw and d*(raw[2]-p)<0:
                case["later_closes_beyond"]+=1
            if independent or continuous_return:
                resolution="NEW_BOS" if independent else "RETURN_SAME_AUTHORITY"
                if case["start"]>=SPLIT:
                    score[rule+"_RESOLVED_"+resolution]+=1
                    records.append(dict(**case,rule=rule,finished=t,elapsed_rows=i-case["i"],resolution=resolution))
                del suspended[rule]
        if f["tag"]=="JUMP_COMPROMISED":
            if eligible:
                score["FROZEN_AT_TRIGGER_"+f["after_status"]]+=1
                score["jump_and_choch"]+="CHOCH" in f["kinds"]
            for rule in "BC":
                if rule not in suspended:
                    suspended[rule]=dict(start=t,i=i,previous=f["prior"],protection=f["prior_guard"],
                                         sign=f["sign"],target=f["target"],later_closes_beyond=0)
                    if eligible: score[rule+"_START"]+=1
        if eligible:
            for rule in "BC":
                score[rule+"_SUSPENDED_CUTS"]+=rule in suspended
                score[rule+"_DIFF_WHILE_BASELINE_ACTIVE"]+=rule in suspended and f["after_status"]=="ACTIVE"
        snapshots.append((t, f["tag"],tuple((k,v["start"]) for k,v in sorted(suspended.items())),
                          tuple(sorted((x["rule"],x["start"],x["finished"],x["resolution"])
                                       for x in records if x["finished"]==t))))
    for rule,case in suspended.items():
        if case["start"]>=SPLIT:
            score[rule+"_UNRESOLVED_AT_END"]+=1
            records.append(dict(**case,rule=rule,finished=None,elapsed_rows=None,resolution="CENSORED"))
    return score,records,snapshots


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    base=private_root(a.base); out=private_root(a.out)
    out.mkdir(exist_ok=False,parents=True)
    res={};visual=[];physical={}
    for symbol in SYMBOLS:
        res[symbol]={};physical[symbol]={}
        db=base/symbol/"MSG_V2_AUTORIDAD_H4.sqlite3"
        sig=digest(db)
        for meth in "ABCD":
            frames=load(db,meth)
            timeline=run(frames)
            score,detail,full=episodes(timeline)
            mirrored,_,mirrored_steps=episodes(run(frames,True))
            assert score==mirrored and full==mirrored_steps
            ix={len(frames)//2,len(frames)-9}
            events=[i for i,f in enumerate(timeline) if f["cut"]>=SPLIT and f["tag"].startswith("JUMP")]
            for i in events:
                ix.update(j for j in (i-1,i,i+1) if 0<j<len(frames))
            for i in sorted(ix):
                short=run(frames[:i+1])
                assert short==timeline[:i+1] and episodes(short)[2]==full[:i+1]
            graph,links,_,_=genealogy_index(frames)
            for i in events:
                f=timeline[i];key=f["cut"]
                physical[symbol].setdefault(key,set()).add((f["tag"],f["boundary"]))
                if not (0<i<len(frames)-1):continue
                selected=any(x["symbol"]==symbol and x["tag"].startswith(f["tag"].lower()+"_"+f["boundary"].lower()) for x in visual)
                if selected:continue
                event=next((k for k,n in graph.items() if n["at"]==key and n["lane"]=="outer"
                           and links[k].get("h4_target")==f["prior_guard"] and n["kind"]=="H4_INTERACTION"),None)
                visual.append(dict(symbol=symbol,view=meth,cut=key,
                   tag=f["tag"].lower()+"_"+f["boundary"].lower(),
                   event=event or f["prior"],old=f["prior"],new=f["after"],
                   explanation="La apertura ya estaba al otro lado del protector. El visor muestra el motor congelado; las alternativas de suspensión se comparan sólo en el recibo."))
            res[symbol][meth]={"counts":dict(score),"prefix_checks":len(ix),"mirrored_cuts":len(frames)}
            dump(out/f"EPISODIOS_{symbol}_{meth}_PRIVADO.json",detail)
            print(symbol,meth,len(events),len(ix),flush=True)
        assert digest(db)==sig
    unique={s:{"cut_count":len(rows),"tags":dict(Counter("/".join(k) for tags in rows.values() for k in tags))}
            for s,rows in physical.items()}
    dump(out/"SALTOS_H4_AGREGADO.json",dict(entry_authorized=False,scope="2024_CONTEXT_2025_DEV",pairs=res,unique_clock_cuts=unique))
    dump(out/"FICHAS_CONCILIACION_VISUAL_PRIVADO.json",visual)


if __name__=="__main__":
    main()
