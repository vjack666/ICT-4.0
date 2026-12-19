
"""Matched continuation-role audit, read-only on frozen historical views."""
from collections import Counter,defaultdict
from contextlib import closing
from math import log
from pathlib import Path
from statistics import median
import argparse,json,sqlite3

from auditar_autoridad_h4 import O,T,SPLIT,STEP,boundary,ancestry_nodes,read_states,genealogy_index,digest,dump,private_root,reconstruct,encode
from auditar_ciclo_autoridad_h4 import load,verify_prefix


def decision(result, asserted_role):
    # The experimental label alone can add geometry, not a live protector or external authority.
    return dict(structural_info="candidate" if asserted_role else "not asserted",
      scope_evidence=bool(result["candidate_role_witnesses"]),
      exact_transfer=bool(result["exact_grants"]),
      incumbent=result["old"],after=result["new"])


def inspect(row, branch, frames, cut):
    ix=genealogy_index(frames);nodes,refs,cuts,bars=ix
    detail=branch["views"][row["view"]]
    targets=[nodes[x["id"]] for x in detail["target_nodes"] if x["confirmed_at"]<branch["candle_open"]]
    protection=[nodes[x["id"]] for x in detail["protector_nodes"] if x["confirmed_at"]<branch["candle_open"]]
    assert len(targets)==len(protection)==1,(len(targets),len(protection))
    target,guard=targets[0],protection[0]
    assert target["origin"]<guard["origin"] and max(target["at"],guard["at"])<branch["candle_open"]
    bar=bars[cut]["payload"]; p=bars[row["opening_cut"]]["payload"]
    assert boundary(p,bar,STEP,tolerate_96h=True)=="CONTINUOUS"
    s=1 if target["payload"]["side"]=="UP" else -1
    states=read_states(frames)
    old=states[row["opening_cut"]][1]["outer"]
    new=states[cut][1]["outer"]
    assert old["authority"]==new["authority"]==row["old_external_authority"]
    assert old["status"]==new["status"]=="ACTIVE" and old["protection"]["id"]==new["protection"]["id"]
    incumbent=nodes[old["authority"]]; r=refs[incumbent["id"]]
    cap=nodes[r["h4_target"]];prior_guard=nodes[r["h4_new_protection"]];inc_leg=nodes[r["h4_leg"]]
    assert incumbent["at"]<=bar[O] and max(cap["at"],prior_guard["at"],inc_leg["at"])<=bar[O]
    assert prior_guard["object_id"]!=guard["object_id"]
    assert incumbent["payload"]["direction"]==target["payload"]["side"]
    def geom(price, prev, op, close, sign):
        return sign*(prev-price)<=0 and sign*(op-price)<=0<sign*(close-price)
    q=[target["price"],p["close"],bar["open"],bar["close"]]
    assert geom(*q,s) and geom(*(1/k for k in q),-s)
    assert s*(bar["close"]-cap["price"])>0
    assert s*(target["price"]-cap["price"])>0 and s*(guard["price"]-prior_guard["price"])<0
    assert -s*(1/target["price"]-1/cap["price"])>0 and -s*(1/guard["price"]-1/prior_guard["price"])<0
    assert (s*(bar["close"]-cap["price"])>0)==(-s*(1/bar["close"]-1/cap["price"])>0)
    assert not any(s*(b["payload"]["close"]-guard["price"])<0 for t,b in bars.items() if guard["origin"]<t<=cut)
    anchored=[]
    allowed_parent=inc_leg["id"]
    candidate_nodes=set()
    for ident,n in nodes.items():
        if n["at"]>bar[O] or n["kind"]!="HIERARCHY_LEG":continue
        e=refs[ident]
        if guard["id"] not in (e.get("hierarchy_start"),e.get("hierarchy_end")):continue
        candidate_nodes.add(ident)
        if n["payload"].get("classification") in {"RETRACEMENT","NESTED_INTERNAL"} and allowed_parent in ancestry_nodes(ix,[ident],bar[O]):
            anchored.append(ident)
    same_protector_witnesses=[n["id"] for n in nodes.values() if n["kind"]=="H4_AUTHORITY" and n["lane"]=="outer"
                       and n["payload"]["validity"]=="ACTIVE" and n["at"]<=bar[O]
                       and refs[n["id"]].get("h4_new_protection")==guard["id"]]
    events=[nodes[z] for z in cuts[cut] if nodes[z]["kind"] in ("BOS","CHOCH","H4_AUTHORITY","H4_INTERACTION")]
    exact=[z["id"] for z in events if z["kind"]=="H4_AUTHORITY" and z["lane"]=="outer"
            and z["payload"]["validity"]=="ACTIVE" and
            refs[z["id"]].get("h4_target")==target["id"] and refs[z["id"]].get("h4_new_protection")==guard["id"]]
    evidence_nodes=set(ancestry_nodes(ix,[target["id"],guard["id"],old["authority"],new["authority"],*anchored,*candidate_nodes,*exact],cut))
    out=dict(old=old["authority"],new=new["authority"],cap=cap["id"],prior_guard=prior_guard["id"],
             formal_candidate=guard["id"],target=target["id"],exact_grants=exact,
             candidate_role_witnesses=anchored,other_candidate_legs=sorted(candidate_nodes),
             already_protected=same_protector_witnesses,refs={k:refs[k] for k in sorted(evidence_nodes)},
             evidence={k:nodes[k] for k in sorted(evidence_nodes)},at_open=bar[O],cut=cut,
             geometric_class=detail["frozen_target_legs"],
             incumbent_signature=(incumbent["at"],cap["origin"],cap["at"],prior_guard["origin"],prior_guard["at"],s),
             mirror=True)
    y,z=(decision(out,k) for k in (False,True))
    assert y["incumbent"]==z["incumbent"] and y["after"]==z["after"] and y["exact_transfer"]==z["exact_transfer"]
    out["counterfactual"]={"without_role":y,"with_role":z}
    out["classification"]="ADDITIONAL_SCOPE_NOT_TRANSFER" if anchored else "GEOMETRY_WITHOUT_ADDITIONAL_SCOPE"
    return out


def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument("base",type=Path);c.add_argument("out",type=Path);a=c.parse_args()
    base=private_root(a.base);out=private_root(a.out)
    out.mkdir(exist_ok=False,parents=True)
    private=base/"GENEALOGIA_H4_FINAL"/"RONDA_CAUSAL_H4"
    pilot=private/"CONTRASTE_ORDEN_PIVOTES_H4_RECIBO_PRIVADO.json"
    prior=private/"CONCILIACION_RAMAS_H4_RECIBO_PRIVADO.json"
    r=json.loads(pilot.read_bytes());b=json.loads(prior.read_bytes())
    assert digest(pilot)=="7848374b072c5778c6048d3f1f796d55acbe41fc4d3729069dced470e0dd1b75"
    assert digest(prior)=="12d0180fca72637c5a40032fca5b277bccfbb5277ce48520a315caf744f17e5c"
    branches={x["tag"]:x for x in b["seven_branches"]}
    focus=[x for x in r["branch_results"] if x["role_supported"] and x["stage_outer"]=="LIVE_SAME_DIRECTION"]
    controls=[x for x in r["branch_results"] if x not in focus]
    assert len(focus)==10 and len(controls)==32 and all(not x["authority_granted"] for x in controls)
    by_market=defaultdict(list); by_line=defaultdict(list); ledger=[]
    reruns=prefixes=0
    for row in focus:
        sym,v,cut=row["symbol"],row["view"],row["cut"];meth=v[0]
        br=branches[row["tag"]]
        key=(sym,cut,br["target_origin"],br["protector_origin"],br["target_side"])
        db=base/"E01_Confirmado_bcc20b7"/f"{sym}_{v}.sqlite3" if v.endswith("_E01") else base/sym/"MSG_V2_AUTORIDAD_H4.sqlite3"
        sig=digest(db)
        all_frames=load(db,meth)
        idx=next(i for i,frame in enumerate(all_frames) if frame["cut"]==cut)
        with closing(sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
            shortened=reconstruct(cx,meth,cut)
            assert shortened==all_frames[:idx+1]
        full=inspect(row,br,all_frames,cut)
        confined=inspect(row,br,shortened,cut)
        assert full==confined
        prefixes+=1
        if not by_market[key]:
            _,_,_,bars=genealogy_index(all_frames)
            data=[bars[f["cut"]]["payload"] for f in all_frames]
            scale=median(log(x["high"]/x["low"]) for x in data if x[T]<SPLIT)
            reruns+=verify_prefix(data,all_frames,sym,v,[idx-1,idx,idx+1],scale)
        assert digest(db)==sig
        by_market[key].append((v,full["classification"]))
        by_line[(key,*full["incumbent_signature"])].append(v)
        ledger.append(dict(symbol=sym,view=v,tag=row["tag"],**full))
        print(sym,row["tag"],v,full["classification"],len(full["candidate_role_witnesses"]),len(full["other_candidate_legs"]),flush=True)
    modes=Counter()
    for variants in by_market.values():
        choices={label for _,label in variants}
        modes[next(iter(choices)) if len(choices)==1 else "UNRESOLVED_SCOPE_DISAGREEMENT"]+=1
    result={"entry_authorized":False,"views":len(ledger),"unique_market_cuts":len({(k[0],k[1]) for k in by_market}),
            "unique_pivot_episodes":len(by_market),"unique_episode_incumbent_lineages":len(by_line),
            "classifications_by_episode":dict(modes),"unique_candidate_protectors":len({(k[0],k[3],k[4]) for k in by_market}),
            "global_incumbent_lineages":len({(k[0][0],*k[1:]) for k in by_line}),
            "candidate_previous_authority_views":sum(bool(x["already_protected"]) for x in ledger),
            "view_scope_witnesses":sum(bool(x["candidate_role_witnesses"]) for x in ledger),
            "view_any_candidate_leg":sum(bool(x["other_candidate_legs"]) for x in ledger),
            "exact_transfers":sum(bool(x["exact_grants"]) for x in ledger),
            "prefixes_sqlite_checked":prefixes,"fresh_prefixes_checked":reruns,"mirror_checks":len(ledger),
            "controls_views":len(controls),"jump_unique_control":4,
            "pair_episodes":dict(Counter(key[0] for key in by_market))}
    dump(out/"CONTINUACION_H4_AGREGADO.json",result)
    dump(out/"CONTINUACION_H4_PRIVADO.json",dict(ledger=ledger,episodes=[{"key":k,"views":v} for k,v in by_market.items()],
                                               lineages=[{"key":k,"views":v} for k,v in by_line.items()],controls=controls))
    print(json.dumps(result,ensure_ascii=True),flush=True)


if __name__=="__main__":
    main()
