"""Investigación causal H4 sobre el replay y MSG V2 existentes (solo laboratorio)."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
import gzip
from hashlib import file_digest
from itertools import combinations
import json
from math import log, isclose
from pathlib import Path
import sqlite3
from statistics import median

from fractal_estructural import O, T, boundary
from proyectar_msg_v2 import fold_h4_readings, persist_frames, reconstruct
from replay_fractal_h4 import packet
from revision_ciega_hsi04 import private_root

START, SPLIT, END = [int(datetime(y,1,1,tzinfo=timezone.utc).timestamp()) for y in (2024,2025,2026)]
SYMBOLS = ("EURUSD","GBPUSD","USDJPY","AUDUSD","EURGBP")
DIR = {"BULLISH","BEARISH"}
STEP = 14400
MIRROR = {"BULLISH":"BEARISH","BEARISH":"BULLISH"}
AUTH = {"H4_AUTHORITY","BOS","CHOCH","H4_INTERACTION","HIERARCHY_LEG","HIERARCHY_PHASE",
        "FRACTAL_CONFIRMED","FRACTAL_CANDIDATE","FRACTAL_DISCARDED","H4_READING","CANDLE"}

def demand(value, message):
    if not value:
        raise ValueError(message)

def digest(p):
    with p.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()

def encode(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()

def dump(p,value):
    p.write_bytes(encode(value)+b"\n")

def ingest(source,symbol,manifest):
    proof=manifest["series"][symbol+"_H4"]
    path=(source.parent/proof["file"]).resolve()
    demand(path.parent==source and path.name.startswith(symbol+"_H4") and path.name.endswith(".csv.gz"),"Ruta H4 no autorizada")
    signature=digest(path)
    demand(signature==proof["sha256"],"La serie H4 no concuerda con el manifiesto")
    rows=[]
    prior=None
    with gzip.open(path,"rb") as f:
        demand(next(f).strip().split(b",")[:6]==[O.encode(),T.encode(),b"open",b"high",b"low",b"close"],"CSV inesperado")
        for raw in f:
            op=int(raw.partition(b",")[0])
            demand(prior is None or op>prior,"Duplicado o retroceso de tiempo")
            prior=op
            if op<START:
                continue   # Solo examinar el primer campo, nunca decodificar OHLC excluido.
            demand(op<END,"Fila reservada en archivo pre-reserva")
            bits=raw.strip().split(b",")
            if not bits[1]:
                demand(op+STEP>=END,"Falta hora de cierre dentro del desarrollo")
                continue
            t=int(bits[1])
            if t>=END:
                continue
            demand(op<t,"Intervalo de vela inválido")
            o,h,l,c=map(float,bits[2:6])
            rows.append({O:op,T:t,"open":o,"high":h,"low":l,"close":c})
    warm=sum(r[T]<SPLIT for r in rows)
    demand(1400<=warm<=1700 and 1400<=len(rows)-warm<=1700,"Cobertura insuficiente para comparación")
    return rows,dict(sha256=signature,warmup=warm,development=len(rows)-warm,first_open=rows[0][O],
                     final_close=rows[-1][T],scale=median(log(x["high"]/x["low"]) for x in rows[:warm]))

def packet_at(rows,method,scale,symbol):
    return packet(rows,method,scale,symbol,closed_through=rows[-1][T],include_zones=True)[0]["frames"][method]

def read_states(frames):
    return {t:(n["id"],n["payload"]) for t,n in fold_h4_readings(frames)}

def extract(frames):
    nodes={}; refs=defaultdict(dict); at=defaultdict(list)
    for f in frames:
        demand(not f["delta"]["unresolved"],"Referencia no resuelta")
        for n in f["delta"]["nodes"]:
            demand(n["at"]<=f["cut"], "Fuga temporal en MSG")
            if n["kind"] in AUTH:
                nodes[n["id"]]=n
                at[f["cut"]].append(n["id"])
        for e in f["delta"]["edges"]:
            refs[e["from"]][e["relation"]]=e["to"]
    return nodes,refs,at

def genealogy_metrics(frames,rows):
    nodes,refs,at=extract(frames)
    events=sorted((x for x in nodes.values() if x["kind"] in ("H4_AUTHORITY","BOS","CHOCH","H4_INTERACTION")),
                  key=lambda x:x["at"])
    candles={r[T]:(rows[i-1] if i else None,r) for i,r in enumerate(rows)}
    inner_active=set(); ext_states={}; retired=set()
    last=None
    loss=None
    score=Counter()
    logs=[]
    for n in events:
        t=n["at"]; isdev=t>=SPLIT; nref=refs[n["id"]]; lane=n["lane"]
        prev,bar=candles[t]
        kind=n["kind"]
        if kind in ("BOS","CHOCH"):
            pt=nodes[nref["h4_target"]]
            side=pt["payload"]["side"]
            p=pt["price"]
            cross=prev and boundary(prev,bar,STEP,tolerate_96h=True)=="CONTINUOUS" and (
                prev["close"]<=p and bar["open"]<=p<bar["close"] if side=="UP"
                else prev["close"]>=p and bar["open"]>=p>bar["close"])
            demand(pt["kind"]=="FRACTAL_CONFIRMED" and pt["at"]<=bar[O] and cross,
                   f"Ruptura sin evidencia causal {n['id']}")
            if isdev:
                score[kind+"_"+lane]+=1
                score["valid_rupture"]+=1
        if kind!="H4_AUTHORITY":
            continue
        status=n["payload"]["validity"]
        identity_link="h4_new_protection" if status=="ACTIVE" else "h4_previous_protection"
        guard=nodes[nref[identity_link]]
        obj=guard["object_id"]
        if isdev:
            score[lane+"_"+status]+=1
        if status=="ACTIVE":
            cause=nodes[nref["h4_structural_cause"]]
            target=nodes[nref["h4_target"]]
            leg=nodes[nref["h4_leg"]]
            expected=(guard["at"]<=bar[O] and target["at"]<=bar[O] and leg["at"]<=bar[O] and
                      cause["kind"]=="BOS" and cause["at"]==t and cause["lane"]==lane and
                      (guard["price"]<=min(bar["open"],bar["close"]) if guard["payload"]["side"]=="DOWN"
                       else guard["price"]>=max(bar["open"],bar["close"])))
            demand(expected and (lane,obj) not in retired,"Asignación sin causa, protector comprometido o nivel retirado")
            if lane=="inner":
                inner_active.add(obj)
            if lane=="outer":
                previous=nref.get("h4_previous_authority")
                prior=ext_states.get(previous)
                reason=cause["payload"]["transition"]
                side=n["payload"]["direction"]
                if isdev:
                    score["outer_"+reason]+=1
                    score["outer_prior_inner_same_identity"]+=obj in inner_active
                    score["outer_new_after_suspension"]+=loss=="SUSPENDED" and reason=="ACQUIRE"
                    score["outer_new_after_invalidation"]+=loss=="INVALIDATED" and reason=="ACQUIRE"
                    if last and last!=side:
                        score["outer_opposite_new"]+=1
                        score["outer_opposite_after_"+str(loss)]+=1
                if prior:
                    old=nodes[refs[prior["id"]]["h4_target"]]
                    demand(prior["payload"]["direction"]==side and
                           (target["price"]>old["price"] if side=="UP" else target["price"]<old["price"]),
                           "Sustitución externa sin objetivo más allá o de dirección contraria")
                last=side
                loss=None
                ext_states[n["id"]]=n
        else:
            if status=="INVALIDATED":
                retired.add((lane,obj))
                cause=nodes[nref["h4_structural_cause"]]
                demand(cause["kind"]=="CHOCH" and cause["at"]==t,"Invalidación no respaldada por CHoCH")
            if lane=="outer":
                loss=status
        if isdev:
            logs.append(dict(id=n["id"],t=t,status=status,lane=lane,protection_id=guard["id"],refs=nref))
    active_by_t=read_states(frames)
    lives=[]
    prior=None
    for t,(rid,s) in active_by_t.items():
        if t<SPLIT: continue
        p=s["outer"]["protection"]
        state=(s["bias"],p["object_id"] if p else None)
        score["state_"+s["bias"]]+=1
        score["unsupported_direction"]+=s["bias"] in DIR and not p
        score["direction_conflict_with_momentum"]+=s["bias"] in DIR and s["momentum"]==MIRROR[s["bias"]]
        score["protection_present"]+=bool(p)
        if state!=prior:
            lives.append([t,t,1,*state])
            prior=state
        else:
            lives[-1][1]=t
            lives[-1][2]+=1
    demand(not score["unsupported_direction"],"Sesgo acreditado sin protector")
    lengths=[s[2] for s in lives if s[4] is not None]
    score["protected_episode_count"]=len(lengths)
    score["protected_episode_max_bars"]=max(lengths,default=0)
    score["state_changes"]=max(0,len(lives)-1)
    return active_by_t,dict(score),logs,(nodes,refs,at)

def episodes(states,graph,logs):
    def expand(index, seeds):
        nodes,edges,_=index
        found=set()
        todo=list(seeds)
        while todo:
            uid=todo.pop()
            if uid in found or uid not in nodes:continue
            found.add(uid)
            todo.extend(v for k,v in edges.get(uid,{}).items() if k not in {
                "h4_state_previous","candidate_replaces","hierarchy_release"})
        return sorted(found,key=lambda uid:(nodes[uid]["at"],uid))
    data={}
    tally={}
    for a,b in combinations("ABCD",2):
        seq=[]; active=None
        for t in states[a]:
            if t<SPLIT:continue
            sa,sb=(states[m][t][1]["bias"] for m in (a,b))
            if sa==sb:
                active=None
                continue
            sig=(sa,sb)
            if active is None or tuple(active["directions"])!=sig:
                active=dict(start=t,end=t,span=0,directions=list(sig),opposite=sa in DIR and sb in DIR)
                seq.append(active)
            active["end"]=t
            active["span"]+=1
        for item in seq:
            lo,hi=item["start"],item["end"]
            if not item["opposite"]:continue
            item["evidence"]={}
            for m in (a,b):
                ix=graph[m]
                seeds={states[m][lo][0],states[m][hi][0]}
                roots={}
                for t,(rid,state) in states[m].items():
                    if lo<=t<=hi:
                        key=state["outer"]["authority"]
                        if key:
                            roots.setdefault(key,dict(first=t,last=t))["last"]=t
                seeds.update(roots)
                seeds.update(x["id"] for x in logs[m] if lo<=x["t"]<=hi)
                seeds.update(uid for t in ix[2] if lo<=t<=hi for uid in ix[2][t]
                             if ix[0][uid]["kind"] in {"BOS","CHOCH","H4_INTERACTION"})
                lineage=expand(ix,seeds)
                item["evidence"][m]=dict(outer_allocations=roots,
                    opening_reading=states[m][lo][1],closing_reading=states[m][hi][1],
                    genealogy=lineage)
                demand(all(ix[0][uid]["at"]<=hi for uid in lineage),"Linaje posterior al episodio")
        label=a+"/"+b
        data[label]=seq
        tally[label]=dict(changed_cuts=sum(v["span"] for v in seq),opposed_cuts=sum(v["span"] for v in seq if v["opposite"]),
                          changed_episodes=len(seq),opposed_episodes=sum(v["opposite"] for v in seq))
    return data,tally

def check_synthetic_prior(matrix):
    data=json.loads(matrix.read_bytes())
    require_base=data["comparison"]["candidate"]
    demand(require_base=="bbb9992435117ebf4ee298c90db27107058e5d8c","Matriz de otra revisión")
    groups=Counter(); decision_changes=0
    for case in data["comparison"]["cases"]:
        maps=[case["variants"][m]["zone_comparison"] for m in "ABCD"]
        make=lambda m:{tuple(z["identity"]):[(x["at"],x["payload"]["classification"]) for x in z["engine"]] for z in m}
        decision_changes+=any(make(m)!=make(maps[0]) for m in maps[1:])
        for z in maps[0]:
            if z["category"]=="Acuerdo":continue
            first=z["reviewer"]["primera_mitigacion_observada"]
            if first==z["engine_invalidation"] and first is not None:
                groups["same_candle_priority"]+=1
            elif any(x["payload"]["classification"]=="SUSPENDED" for x in z["engine"]):
                groups["reopening_delayed_invalidation"]+=1
            elif any(first==gap["next_close"] for gap in case["continuity"]):
                groups["opening_contact_delayed"]+=1
            else:groups["unresolved"]+=1
    demand(sum(groups.values())==16,"No se encontraron las 16 divergencias")
    return dict(matrix_sha256=digest(matrix),groups=dict(groups),variant_lifecycle_differences=decision_changes)

def run_symbol(source,root,manifest,symbol,browser_artifact):
    rows,info=ingest(source,symbol,manifest)
    scale=info["scale"]
    at={r[T]:i for i,r in enumerate(rows)}
    methods={}; state={}; graphs={}; logs={}; original={}
    dest=root/symbol
    dest.mkdir()
    db=dest/"MSG_V2_AUTORIDAD_H4.sqlite3"
    for m in "ABCD":
        frames=packet_at(rows,m,scale,symbol)
        persist_frames(db,{m:frames})
        with closing(sqlite3.connect(db)) as cx:
            durable=reconstruct(cx,m,rows[-1][T])
        demand(durable==frames,"Persistencia desigual")
        s,metrics,l,ix=genealogy_metrics(durable,rows)
        original[m]=frames
        state[m],methods[m],logs[m],graphs[m]=s,metrics,l,ix
    data,pair=episodes(state,graphs,logs)
    opposed=sorted({t for t in state["A"] if t>=SPLIT and {state[m][t][1]["bias"] for m in "ABCD"}>=DIR})
    endpoints=sorted({e["start"] for seq in data.values() for e in seq if e["opposite"]})
    fixed=[rows[i][T] for i in (info["warmup"]-1,info["warmup"],len(rows)//2,len(rows)-1)]
    sample=set(fixed+endpoints[::max(1,len(endpoints)//8)][:9])
    pref=0
    for m in "ABCD":
        for t in sorted(sample):
            i=at[t]+1
            demand(packet_at(rows[:i],m,scale,symbol)==original[m][:i],f"Prefijo divergente {symbol} {m} {t}")
            pref+=1
    reciprocal=[{O:r[O],T:r[T],"open":1/r["open"],"close":1/r["close"],"high":1/r["low"],"low":1/r["high"]} for r in rows]
    for m in "ABCD":
        mirrored=packet_at(reciprocal,m,scale,symbol)
        ms=read_states(mirrored)
        normal=state[m]
        methods[m]["mirror_comparisons"]=info["development"]
        methods[m]["mirror_bias_exact"]=sum(MIRROR.get(r["bias"],r["bias"])==ms[t][1]["bias"] for t,(_,r) in normal.items() if t>=SPLIT)
        methods[m]["mirror_protection_exact"]=sum((r["outer"]["protection"] is None and ms[t][1]["outer"]["protection"] is None) or (
            r["outer"]["protection"] is not None and ms[t][1]["outer"]["protection"] is not None and
            isclose(1/r["outer"]["protection"]["price"],ms[t][1]["outer"]["protection"]["price"],rel_tol=1e-12))
            for t,(_,r) in normal.items() if t>=SPLIT)
    raw=dict(schema="MSG_V2",synthetic=False,frame="H4",symbol=symbol,mode="OBSERVE_ONLY_NO_ORDER",entry_authorized=False,frames=original)
    if browser_artifact:
        dump(dest/"H4_LECTURA_REPLAY_PRIVADO.json",raw)
    dump(dest/"EPISODIOS_H4_PRIVADOS.json",dict(episodes=data,
             genealogy_nodes={m:{uid:graphs[m][0][uid] for uid in sorted({u for seq in data.values() for e in seq
                              if e["opposite"] and m in e["evidence"] for u in e["evidence"][m]["genealogy"]})} for m in "ABCD"},
             graph_edges={m:{uid:rel for uid,rel in graphs[m][1].items() if uid in graphs[m][0]} for m in "ABCD"}))
    del raw,original
    stats=dict(symbol=symbol,input=info,pairwise=pair,opposed_unique_cuts=len(opposed),methods=methods,
               prefix_matches=pref,sqlite_frames=len(rows)*4,sqlite_sha256=digest(db))
    dump(dest/"RESUMEN_AUTORIDAD_H4.json",stats)
    return stats

def tie_order_probe(rows,scale,symbol):
    """Falsify simultaneous-pivot ordering by feeding the same facts in reverse."""
    from itertools import groupby
    from memoria_jerarquica_hsi import hierarchy_h4, authority_h4, reading_h4
    from replay_fractal_h4 import trajectory
    sides={"UP":"DOWN","DOWN":"UP",**MIRROR}
    rec=[{O:x[O],T:x[T],"open":1/x["open"],"close":1/x["close"],"high":1/x["low"],"low":1/x["high"]} for x in rows]
    baseline=trajectory(rows,"A",scale,symbol,closed_through=rows[-1][T])[0]
    inverse=trajectory(rec,"A",scale,symbol,closed_through=rec[-1][T])[0]
    altered=[]
    ties=[]
    for cut,g in groupby(inverse,key=lambda x:x["at"]):
        group=list(g)
        ix=[i for i,x in enumerate(group) if x["kind"]=="FRACTAL_CONFIRMED"]
        if len(ix)>1:
            ties.append(cut)
        for i,v in zip(ix,[group[i] for i in reversed(ix)]):
            group[i]=v
        altered.extend(group)

    def stages(events):
        h=hierarchy_h4(events)
        a=authority_h4(events,h)
        r=reading_h4(events,h,a)
        return dict(pivots=events,hierarchy=h,authority=a,reading=r)

    def per_cut(trace,kinds,flip):
        result=defaultdict(list)
        for n in trace:
            if n["kind"] not in kinds:continue
            p=n["payload"]
            k=p.get("side",p.get("direction",p.get("bias","")))
            if flip:k=sides.get(k,k)
            result[n["at"]].append((n["kind"],n["origin"],k,p.get("classification",""),p.get("reason","")))
        return {k:sorted(v) for k,v in result.items()}

    families={"pivots":{"FRACTAL_CONFIRMED"},"hierarchy":{"HIERARCHY_LEG","HIERARCHY_PHASE"},
              "authority":{"H4_AUTHORITY"},"reading":{"H4_READING"}}
    report={}
    base=stages(baseline)
    for label,inputs in (("inverse_fixed_order",inverse),("inverse_reversed_confirmations_only",altered)):
        variant=stages(inputs)
        report[label]={}
        for stage,kinds in families.items():
            x=per_cut(base[stage],kinds,False); y=per_cut(variant[stage],kinds,True)
            differing=sorted(t for t in x.keys()|y.keys() if x.get(t)!=y.get(t))
            report[label][stage]=dict(count=len(differing),development=sum(t>=SPLIT for t in differing),
                                       first=differing[0] if differing else None)
    return dict(simultaneous_confirmation_cuts=len(ties),comparison=report)

def followup(database_root,source,manifest):
    """Audit authority lineage and FVG state from the durable MSG V2 replay alone."""
    totals={}
    for symbol in SYMBOLS:
        directory=database_root/symbol
        loaded={}
        promotion={}
        with closing(sqlite3.connect((directory/"MSG_V2_AUTORIDAD_H4.sqlite3").as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
            for m in "ABCD":
                frames=reconstruct(cx,m,END-1)
                history={}
                scoped=set()
                authority_events=[]
                confirmed={}
                links={}
                inner_by_id={}
                used_internal=[]
                refs_seen=Counter()
                for f in frames:
                    for e in f["delta"]["edges"]:
                        links.setdefault(e["from"],{})[e["relation"]]=e["to"]
                    for n in f["delta"]["nodes"]:
                        if n["kind"]=="FRACTAL_CONFIRMED":
                            confirmed[n["id"]]=n
                        if n["kind"]=="H4_AUTHORITY":
                            authority_events.append(n)
                        if n["kind"]=="BOS" and n["lane"]=="inner":
                            used_internal.append(n)
                        if n["kind"]!="H4_FVG":
                            continue
                        p=n["payload"]; when=n["at"]
                        if p["birth_at"]<SPLIT:continue
                        key=(p["birth_at"],p["direction"],p["low"],p["high"])
                        history.setdefault(key,[]).append((when,p["classification"],p["reason"]))
                        if p["scope"]!="UNKNOWN":
                            scoped.add(key)
                            demand("h4_zone_bos" in links[n["id"]] or when!=p["birth_at"],"FVG sin vínculo con BOS")
                promotions=[]
                outer_same=set()
                for n in authority_events:
                    if n["payload"]["validity"]!="ACTIVE":
                        continue
                    guard=confirmed[links[n["id"]]["h4_new_protection"]]
                    gid=guard["object_id"]; t=n["at"]
                    if n["lane"]=="inner":
                        inner_by_id.setdefault(gid,n)
                    if n["lane"]=="outer":
                        outer_same.add((t,gid))
                    prev=inner_by_id.get(gid)
                    if n["lane"]=="outer" and t>=SPLIT and prev and prev["at"]<t:
                        promotions.append(dict(outer=n["id"],inner=prev["id"],outer_cut=t,inner_cut=prev["at"],
                            guard=guard,external_target=confirmed[links[n["id"]]["h4_target"]],
                            old_internal_target=confirmed[links[prev["id"]]["h4_target"]],
                            distinct_target=links[n["id"]]["h4_target"]!=links[prev["id"]]["h4_target"],
                            prior_external_active=links[n["id"]].get("h4_previous_authority") is not None,
                            previous_external_level=confirmed.get(links.get(links[n["id"]].get("h4_previous_authority"),{}).get("h4_target"))))
                inner_count=sum(n["at"]>=SPLIT for n in used_internal)
                for n in used_internal:
                    if n["at"]<SPLIT:continue
                    gid=confirmed[links[n["id"]]["h4_new_protection"]]["object_id"]
                    if (n["at"],gid) in outer_same: refs_seen["simultaneous_promotion"]+=1
                loaded[m]=(history,scoped)
                promotion[m]=dict(internal_bos=inner_count,simultaneous=refs_seen["simultaneous_promotion"],
                                  confirmed_exact_identity=promotions)
        rows,proof=ingest(source,symbol,manifest)
        totals[symbol]=dict(tie_sequence=tie_order_probe(rows,proof["scale"],symbol),zone_geometries=len(loaded["A"][0]),
            same_zone_histories=all(loaded[m][0]==loaded["A"][0] for m in "BCD"),
            scoped={m:len(loaded[m][1]) for m in "ABCD"},promotion=promotion)
    return totals

def compare_recorded_lineage(reference, atomic, output):
    """Check existing genealogies without ingesting or replaying any candles."""
    def authority_exposure(frames):
        nodes,links,_=extract(frames)
        active={}; prior_inner={}; counts=Counter()
        for f in frames:
            opened=active.copy()
            candle=next(n for n in f["delta"]["nodes"] if n["kind"]=="CANDLE")
            t=f["cut"]; op=candle["origin"]
            for n in f["delta"]["nodes"]:
                if n["kind"]!="H4_AUTHORITY": continue
                r=links[n["id"]]; state=n["payload"]["validity"]; lane=n["lane"]
                if state!="ACTIVE":
                    active.pop(lane,None)
                    continue
                protector=nodes[r["h4_new_protection"]]
                obj=protector["object_id"]
                if lane=="outer" and t>=SPLIT and obj in prior_inner:
                    counts["same_identity_ever_previously_internal"]+=1
                    old=opened.get("inner")
                    ext=opened.get("outer")
                    exact=bool(old and nodes[links[old["id"]]["h4_new_protection"]]["object_id"]==obj
                               and old["at"]<=op and old["at"]<t)
                    counts["same_identity_active_internal_at_open"]+=exact
                    inner_target=links[(old if exact else prior_inner[obj])["id"]]["h4_target"]
                    distinct=inner_target!=r["h4_target"]
                    counts["same_identity_distinct_target_and_external_lineage"]+=bool(
                        distinct and ext and r.get("h4_previous_authority")==ext["id"])
                    counts["strict_active_inner_distinct_target_external_lineage"]+=bool(
                        exact and distinct and ext and r.get("h4_previous_authority")==ext["id"])
                if lane=="inner": prior_inner[obj]=n
                active[lane]=n
        return dict(counts)

    summary={}
    for symbol in SYMBOLS:
        base=reference/symbol
        def open_frames(path,m):
            with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
                return reconstruct(db,m,END-1)
        states={}; result={}; old_index={}
        for method in "ABCD":
            original=open_frames(base/"MSG_V2_AUTORIDAD_H4.sqlite3",method)
            current=open_frames(atomic/(symbol+"_"+method+"_E01.sqlite3"),method) if method in "AB" else original
            states[method]=read_states(current)
            old_index[method]=read_states(original)
            result[method]={"frozen":authority_exposure(original),"atomic":authority_exposure(current)}
        explain=[]
        # Use the existing report's exact per-close opposition rather than episode counts.
        def signature(s,t):
            return sorted(a+b for a,b in combinations("ABCD",2) if {s[a][t][1]["bias"],s[b][t][1]["bias"]}==DIR)
        for t in states["A"]:
            if t<SPLIT: continue
            old=signature(old_index,t)
            if not old: continue
            cur=signature(states,t)
            evidence={}
            for m in "ABCD":
                old_id,older=old_index[m][t]; new_id,new=states[m][t]
                evidence[m]={"before":old_id,"after":new_id,
                              "bias_before":older["bias"],"bias_after":new["bias"],
                              "phase_before":older["classification"],"phase_after":new["classification"],
                              "momentum_before":older["momentum"],"momentum_after":new["momentum"],
                              "protection_before":older["outer"]["protection"],
                              "protection_after":new["outer"]["protection"]}
            explain.append(dict(cut=t,paired_before=old,paired_after=cur,evidence=evidence))
        summary[symbol]={"prior_opposed":len(explain),"same_opposition_pairs":sum(x["paired_before"]==x["paired_after"] for x in explain),
                         "strict_authority":result,"causal_rows":explain}
    dump(output,summary)
    return summary


def atomic_comparison(source, manifest, reference, output):
    """E01/E06/E08/E09: frozen history vs opt-in common-snapshot replay."""
    from itertools import groupby
    from unittest.mock import patch
    from memoria_jerarquica_hsi import hierarchy_h4, authority_h4, reading_h4
    from replay_fractal_h4 import trajectory

    def reverse_facts(raw):
        result=[]; cuts=[]
        for cut,group in groupby(raw,key=lambda e:e["at"]):
            seq=list(group); positions=[i for i,e in enumerate(seq) if e["kind"]=="FRACTAL_CONFIRMED"]
            if len(positions)>1: cuts.append(cut)
            for i,v in zip(positions,[seq[j] for j in reversed(positions)]): seq[i]=v
            result.extend(seq)
        return result,cuts

    def reversed_trajectory(*args,**kwargs):
        raw,points,sources=trajectory(*args,**kwargs)
        return reverse_facts(raw)[0],points,sources

    def stages(raw):
        h=hierarchy_h4(raw,atomic=True); a=authority_h4(raw,h,atomic=True)
        return h+a+reading_h4(raw,h,a)

    def signature(frames, flip):
        # Normalize only serialization IDs, never target, protector, start or parent identity.
        from hashlib import sha256
        flip_side={"UP":"DOWN","DOWN":"UP",**MIRROR}
        indexed={}; result={}
        families={"FRACTAL_CONFIRMED","HIERARCHY_LEG","HIERARCHY_PHASE","H4_READING","H4_AUTHORITY","BOS","CHOCH"}
        fields=("side","direction","bias","internal_direction","momentum","phase","classification","validity","reason",
                "batch_decision","batch_proposed_classification","batch_proposed_reason")
        for f in frames:
            edges=defaultdict(list)
            for edge in f["delta"]["edges"]: edges[edge["from"]].append((edge["relation"],edge["to"]))
            signed=[]
            pending=list(f["delta"]["nodes"])
            for n in pending:
                q=n["payload"]; values=[]
                for k in fields:
                    v=q.get(k)
                    values.append((k,flip_side.get(v,v) if flip and isinstance(v,str) else v))
                # Parent, target and protector tokens include their exact pivot origin,
                # side, and confirmation as well as the recursively referenced ancestry.
                refs=sorted((rel,indexed[target]) for rel,target in edges[n["id"]])
                token=sha256(encode([n["kind"],n["lane"],n["at"],n["origin"],values,refs])).hexdigest()
                indexed[n["id"]]=token
                if n["kind"] in families: signed.append(token)
            result[f["cut"]]=sorted(signed)
        return result

    def zone_history(frames):
        return [(n["at"],n["origin"],n["payload"]["low"],n["payload"]["high"],
                 n["payload"]["classification"],n["payload"]["reason"])
                for f in frames for n in f["delta"]["nodes"] if n["kind"]=="H4_FVG"]

    aggregate={}
    for symbol in SYMBOLS:
        rows,proof=ingest(source,symbol,manifest); scale=proof["scale"]
        inverse=[{O:x[O],T:x[T],"open":1/x["open"],"close":1/x["close"],"high":1/x["low"],"low":1/x["high"]} for x in rows]
        symbol_result={}; state={}; frozen_state={}
        reference_path=reference/symbol/"MSG_V2_AUTORIDAD_H4.sqlite3"
        with closing(sqlite3.connect(reference_path.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
            for method in "ABCD":
                def replay(data,atomic=True,zones=True):
                    return packet(data,method,scale,symbol,closed_through=data[-1][T],include_reading=True,
                                  include_zones=zones,atomic_hierarchy=atomic)[0]["frames"][method]
                frozen=reconstruct(cx,method,END-1)
                frames=replay(rows)
                state[method]=read_states(frames); frozen_state[method]=read_states(frozen)
                _,g,_,_=genealogy_metrics(frames,rows)
                assert zone_history(frames)==zone_history(frozen), "Authority experiment altered FVG geometry or lifecycle"
                if method in "CD": demand(frames==frozen,"Non-simultaneous reference changed")
                changes=sum(state[method][t][1]["bias"]!=frozen_state[method][t][1]["bias"] for t in state[method] if t>=SPLIT)
                stats=dict(bias_changes=changes,authority=g,period_cuts=proof["development"])
                if method in "AB":
                    ev=trajectory(rows,method,scale,symbol,closed_through=rows[-1][T])[0]
                    _,ties=reverse_facts(ev)
                    # Full graph paths are compared, normalizing input node presentation only.
                    with patch("replay_fractal_h4.trajectory",reversed_trajectory):
                        perm=replay(rows)
                    demand(all(sorted(a["delta"]["nodes"],key=lambda n:n["id"])==sorted(b["delta"]["nodes"],key=lambda n:n["id"])
                        and sorted(a["delta"]["edges"],key=encode)==sorted(b["delta"]["edges"],key=encode)
                        and {k:v for k,v in a.items() if k!="delta"}=={k:v for k,v in b.items() if k!="delta"}
                        and {k:v for k,v in a["delta"].items() if k not in {"nodes","edges"}}==
                            {k:v for k,v in b["delta"].items() if k not in {"nodes","edges"}}
                        for a,b in zip(frames,perm,strict=True)), "Atomic permutation mismatch")
                    del perm
                    h=stages(ev)
                    selected=set(ties); selected.add(next(r[T] for r in rows if r[T]>=SPLIT))
                    for cut in sorted(selected):
                        raw_prefix=trajectory(rows,method,scale,symbol,closed_through=cut)[0]
                        demand(stages(raw_prefix)==[e for e in h if e["at"]<=cut],"Atomic hierarchy/authority prefix mismatch")
                    check=replay(rows,zones=False); inv=replay(inverse,zones=False)
                    left=signature(check,False); right=signature(inv,True)
                    diffs=[t for t in left if left[t]!=right[t]]
                    mirror_bias=read_states(inv)
                    positions=[f for f in frames if f["cut"] in ties]
                    batches=Counter(n["payload"]["batch_decision"] for f in positions for n in f["delta"]["nodes"]
                                    if n["kind"]=="HIERARCHY_LEG" and "batch_decision" in n["payload"])
                    dest=output/(symbol+"_"+method+"_E01.sqlite3")
                    persist_frames(dest,{method:frames})
                    with closing(sqlite3.connect(dest.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
                        demand(reconstruct(db,method,END-1)==frames,"SQLite/replay mismatch")
                    stats.update(ties=len(ties),ties_dev=sum(t>=SPLIT for t in ties),permuted_graph_cuts=len(frames),
                                 prefix_cuts=len(selected),sqlite_frames=len(frames),mirror_graph_differences=len(diffs),
                                 mirror_first_divergence=diffs[0] if diffs else None,
                                 mirror_bias_differences=sum(MIRROR.get(v[1]["bias"],v[1]["bias"])!=mirror_bias[t][1]["bias"]
                                    for t,v in state[method].items() if t>=SPLIT),batch_decisions=dict(batches))
                    del check,inv
                symbol_result[method]=stats
                del frames,frozen
        oppositions=lambda st,t: tuple((a,b) for a,b in combinations("ABCD",2)
                      if {st[a][t][1]["bias"],st[b][t][1]["bias"]}==DIR)
        cuts=[t for t in state["A"] if t>=SPLIT]
        old=[t for t in cuts if oppositions(frozen_state,t)]
        symbol_result["prior_opposed"]=len(old)
        symbol_result["prior_opposed_exact_pairs_unchanged"]=sum(oppositions(state,t)==oppositions(frozen_state,t) for t in old)
        symbol_result["still_opposed_from_prior"]=sum(bool(oppositions(state,t)) for t in old)
        symbol_result["new_opposed"]=sum(bool(oppositions(state,t)) and not oppositions(frozen_state,t) for t in cuts)
        aggregate[symbol]=symbol_result
        dump(output/"RECIBO_MULTIESCALA_H4_PRIVADO.json",aggregate)
        print(symbol, symbol_result["A"], flush=True)
    return aggregate


# E07/E08: diagnostic overlays on immutable, already verified MSG V2.
GATES=("PERSISTENCIA","CONTENCION","PROMOCION","BOS_EXTERNO","LINAJE")
PATHS="ACD"  # A/B are both checked, but aggregated once.

def allowed_after_removal(blockers, removed=()):
    if blockers-set(GATES) or set(removed)-set(GATES):
        raise ValueError("Unregistered authority gate")
    return not blockers.difference(removed)

def causal_level(node, opened):
    return bool(node and node["kind"]=="FRACTAL_CONFIRMED"
                and node["origin"]<node["at"]<=opened)

def trace_authority(frames):
    from evidencia_cruce_hsi import classify
    catalog={}; edge_map=defaultdict(dict); linked_leg={}
    prev=None; prior_state=None; retired=set(); inactive_legs=set(); history=[]
    warm_lengths=[]; scale=None; calibrated=False
    for f,(t,reading) in zip(frames,fold_h4_readings(frames),strict=True):
        if not START<=t<END: raise ValueError("Cut outside approved period")
        now=f["delta"]["nodes"]
        for n in now:
            if n["at"]!=t: raise ValueError("Noncausal delta")
            catalog[n["id"]]=n
        for edge in f["delta"]["edges"]:
            if edge["from"] not in catalog or edge["to"] not in catalog:
                raise ValueError("Unavailable reference")
            edge_map[edge["from"]][edge["relation"]]=edge["to"]
        candle=next(n for n in now if n["kind"]=="CANDLE")
        raw=candle["payload"]; op=raw[O]
        if t>=SPLIT and not calibrated:
            scale=median(warm_lengths) if warm_lengths else None
            calibrated=True
        for n in now:
            if n["kind"]!="HIERARCHY_LEG": continue
            r=edge_map[n["id"]]; d=n["payload"]
            if "hierarchy_start" not in r: continue
            lo,hi=d.get("lower"),d.get("upper")
            if lo and hi and 0<lo<hi:
                span=log(hi/lo)
                if t<SPLIT: warm_lengths.append(span)
                linked_leg.setdefault(r["hierarchy_end"],[]).append((n,span))
        prior_outer=prior_state["outer"] if prior_state else None
        prior_protect=prior_outer["protection"] if prior_outer else None
        current=reading["payload"]
        cal=boundary(prev,raw,STEP,tolerate_96h=True) if prev else "START"
        def crossing(node):
            if not prev or not causal_level(node,op): return "NOT_PREKNOWN"
            return classify(prev,raw,dict(id=node["id"],origin=node["origin"],known=node["at"],
                          side=node["payload"]["side"],level=node["price"]),cal,STEP)["classification"]
        def protection_state(p):
            if not p: return "NO_PROTECTION"
            n=catalog[p["id"]]; tag=crossing(n)
            if tag=="CLOSE_CROSS": return "CONTINUOUS_BREACH"
            if tag=="NOT_PREKNOWN": return tag
            beyond=(raw["close"]<n["price"] if n["payload"]["side"]=="DOWN"
                    else raw["close"]>n["price"])
            if tag=="OPEN_JUMP" or beyond: return "COMPROMISED_NOT_CERTIFIED"
            if cal!="CONTINUOUS": return "GAP_NO_DECISION"
            return "INTACT_THIS_CUT"
        protect=protection_state(current["outer"]["protection"])
        old_protect=protection_state(prior_protect)
        bos={(n["lane"],edge_map[n["id"]].get("h4_target")):n for n in now if n["kind"]=="BOS"}
        candidates=defaultdict(list)
        for n in now:
            r=edge_map[n["id"]]; k=n["kind"]
            if (k=="H4_INTERACTION" and n["payload"].get("evidence")=="CLOSE_CROSS") or k=="BOS":
                if n["payload"].get("classification")!="REPEATED_CROSS" and "h4_target" in r:
                    candidates[r["h4_target"]].append(n)
        probes=[]; conflicts=[]
        for target, witnesses in sorted(candidates.items()):
            pivot=catalog[target]
            if crossing(pivot)!="CLOSE_CROSS": raise ValueError("Unreproducible claimed crossing")
            side=pivot["payload"]["side"]; direction="BULLISH" if side=="UP" else "BEARISH"
            external=bos.get(("outer",target))
            inner=bos.get(("inner",target))
            available=linked_leg.get(target,[])
            viable=[]
            for leg,span in available:
                d=leg["payload"]; refs=edge_map[leg["id"]]; pp=catalog[refs["hierarchy_start"]]
                if not d["classification"].startswith("EXTERNAL") or not leg["at"]<=op or leg["id"] in inactive_legs: continue
                if not causal_level(pp,op) or pp["payload"]["side"]==side or pp["object_id"] in retired: continue
                clean=min(raw["open"],raw["close"])>=pp["price"] if side=="UP" else max(raw["open"],raw["close"])<=pp["price"]
                if clean: viable.append((leg,span,pp))
            # An official witness is stronger than a merely admissible geometry.
            # Alone, such geometry is not an authority grant.
            if external:
                e_refs=edge_map[external["id"]]
                pp=catalog[e_refs["h4_new_protection"]]
                lg=catalog[e_refs["h4_leg"]]
                if not (causal_level(pp,op) and lg["at"]<=op and pp["object_id"] not in retired
                        and edge_map[lg["id"]].get("hierarchy_end")==target
                        and edge_map[lg["id"]].get("hierarchy_start")==pp["id"]):
                    raise ValueError("Published BOS missing exact opening lineage")
            tags=set()
            if prior_protect and prior_outer["direction"]!=direction and old_protect!="CONTINUOUS_BREACH":
                tags.add("PERSISTENCIA")
            internal_seen=bool(inner or any(n["lane"]=="inner" for n in witnesses))
            if internal_seen and not external: tags.add("CONTENCION")
            if inner and not external: tags.add("PROMOCION")
            if not external: tags.add("BOS_EXTERNO")
            if not (viable or external): tags.add("LINAJE")
            if external and tags: raise ValueError("Recorded grant contradicts immutable guard")
            # Target identity joins an exact causal leg if one exists. 2025 cannot
            # change the frozen 2024 threshold. Earliest prior evidence only.
            geom=next(((leg,span) for leg,span in available if leg["at"]<=op),None)
            big=None if not geom or scale is None else (geom[1]>=scale or isclose(geom[1],scale,rel_tol=1e-12))
            probes.append(dict(target=target,witnesses=sorted(n["id"] for n in witnesses),
                              leg=geom[0]["id"] if geom else None,eligible_legs=sorted(n["id"] for n,_,_ in viable),
                              direction=direction, blockers=sorted(tags),external=bool(external),large=big,
                              witness_labels=sorted({n["payload"]["classification"] for n in witnesses}),
                              only_protection=all(n["payload"].get("role")=="PROTECTION" for n in witnesses)))
        for n in now:
            if n["kind"]=="HIERARCHY_LEG" and n["payload"].get("batch_decision")=="UNRESOLVED":
                r=edge_map[n["id"]]
                end=catalog[r["hierarchy_end"]]
                if end["at"]!=t or end["at"]<=op: raise ValueError("Ambiguous batch must start at close")
                conflicts.append(dict(proposal=n["id"], target=end["id"], known=end["at"],
                                      prior_parent=r.get("hierarchy_proposed_parent"),
                                      opposite_start=r.get("hierarchy_start"),
                                      proposed_classification=n["payload"]["batch_proposed_classification"]))
            if n["kind"]=="HIERARCHY_PHASE":
                tag=n["payload"]["classification"]
                if tag in {"INVALIDATED","REOPEN_COMPROMISED","REFERENCE_REPLACED"}:
                    inactive_legs.add(edge_map[n["id"]].get("hierarchy_parent"))
                elif tag=="DISCONTINUITY":
                    inactive_legs.update(k for k,v in catalog.items()
                                         if v["kind"]=="HIERARCHY_LEG" and v["at"]<t)
            if n["kind"]=="H4_AUTHORITY" and n["lane"]=="outer" and n["payload"]["validity"]=="INVALIDATED":
                ptr=edge_map[n["id"]]["h4_previous_protection"]
                retired.add(catalog[ptr]["object_id"])
        persistence=bool(prior_protect and current["outer"]["protection"] and
                         prior_outer["authority"]==current["outer"]["authority"]
                         and old_protect!="CONTINUOUS_BREACH")
        history.append(dict(cut=t,op=op,index=len(history),continuity=cal,reading=reading["id"],bias=current["bias"],
                         phase=current["classification"],momentum=current["momentum"],inner=current["inner"]["direction"],
                         status=current["outer"]["status"],conflict=current["conflict"],
                         protector=current["outer"]["protection"]["id"] if current["outer"]["protection"] else None,
                         outer=current["outer"]["authority"],protection_status=protect, probes=probes,
                         open_bias=prior_outer["direction"] if prior_protect else "UNKNOWN",
                         open_protector=prior_protect["id"] if prior_protect else None,
                         open_protection_status=old_protect,
                         competing=conflicts,persists_without_grant=persistence))
        prev=raw; prior_state=current
    return history

def fold_episodes(rows,key, *, step=None):
    episodes=[]; last=None
    for x in rows:
        label=key(x)
        contiguous=bool(last and (x["op"]-last["op"]==step and x["index"]==last["index"]+1
                                  if step is not None else last["cut"]==x["op"]))
        if contiguous and episodes[-1]["signature"]==label:
            episodes[-1]["end"]=x["cut"]; episodes[-1]["closes"]+=1
        else:
            episodes.append(dict(start=x["cut"],end=x["cut"],signature=label,closes=1))
        last=x
    return episodes

def ablation_rates(states):
    tallies=Counter(); removal=Counter(); pair_additional=Counter(); patterns=Counter()
    by_direction=defaultdict(Counter)
    tests=[a for order in range(1, len(GATES)+1) for a in combinations(GATES,order)]
    for x in states:
        if x["cut"]<SPLIT: continue
        tallies["retired_if_requires_fresh_grant_every_close"]+=x["persists_without_grant"]
        if x["competing"]:
            tallies["conflicting_batches"]+=1
            tallies["ambiguous_candidates_if_admitted_without_abstention"]+=len(x["competing"])
        for p in x["probes"]:
            blockers=set(p["blockers"]); ok=allowed_after_removal(blockers)
            tallies["opportunities"]+=1
            if p.get("only_protection",False):
                tallies["protection_only_opportunities"]+=1
                tallies["protection_only_if_remove_external_bos"]+=int(
                    bool(blockers) and allowed_after_removal(blockers,("BOS_EXTERNO",)))
            tallies["accredited"]+=ok
            patterns["+".join(sorted(blockers)) or "NONE"]+=1
            by_direction[p["direction"]]["opportunities"]+=1
            if p["large"] is not None:
                tallies["above_cutoff_"+("accredited" if ok else "unaccredited") if p["large"]
                        else "below_cutoff_"+("accredited" if ok else "unaccredited")]+=1
            else: tallies["size_unavailable"]+=1
            if ok: continue
            for a in tests:
                if allowed_after_removal(blockers,a):
                    k="+".join(a); removal[k]+=1; by_direction[p["direction"]][k]+=1
                    if len(a)==2 and all(not allowed_after_removal(blockers,(g,)) for g in a):
                        pair_additional[k]+=1
    return dict(counts=dict(tallies),blocker_patterns=dict(patterns),
                extra_unsupported_if_removed={"+".join(a):removal["+".join(a)] for a in tests},
                unique_pair_interactions=dict(pair_additional),by_direction={k:dict(v) for k,v in by_direction.items()})

def reflect_authority_frames(frames):
    """Reciprocal prices, mirrored sides, same typed evidence and clocks."""
    from copy import deepcopy
    flip={**MIRROR,"UP":"DOWN","DOWN":"UP"}
    def side(item):
        if isinstance(item,dict):
            if isinstance(item.get("price"),(float,int)): item["price"]=1/item["price"]
            if all(isinstance(item.get(k),(float,int)) for k in ("lower","upper")):
                item["lower"],item["upper"]=1/item["upper"],1/item["lower"]
            if all(k in item for k in ("open","high","low","close")):
                item["open"],item["high"],item["low"],item["close"]=(
                    1/item["open"],1/item["low"],1/item["high"],1/item["close"])
            for k,v in item.items():
                if k in {"side","direction","bias","momentum","remembered"} and isinstance(v,str):
                    item[k]=flip.get(v,v)
                elif isinstance(v,dict):
                    side(v)
    for f in frames:
        copied={**f,"delta":{**f["delta"],"nodes":deepcopy(f["delta"]["nodes"])}}
        for n in copied["delta"]["nodes"]: side(n)
        yield copied

def symmetry_probe(frames,normal):
    inverse=trace_authority(list(reflect_authority_frames(frames)))
    def key(x,mirror=False):
        d=lambda v:MIRROR.get(v,v) if mirror else v
        return (x["cut"],d(x["bias"]),d(x["momentum"]),d(x["inner"]),x["protector"],
                x["protection_status"],x["competing"],x["persists_without_grant"],
                [(p["target"],d(p["direction"]),p["blockers"],p["external"],p["large"]) for p in x["probes"]])
    return sum(key(a)!=key(b,True) for a,b in zip(normal,inverse,strict=True))

def compare_authority_rules(reference,atomic,out):
    def opened(path,method):
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
            earliest,latest=db.execute("SELECT min(cut),max(cut) FROM frames WHERE method=?",(method,)).fetchone()
            demand(earliest is not None and START<=earliest<SPLIT<=latest<END,"SQLite outside authorized dates")
            return reconstruct(db,method,END-1)
    report={}
    for sym in SYMBOLS:
        ref=reference/sym/"MSG_V2_AUTORIDAD_H4.sqlite3"
        rates={}; state={}; test={}; rec={}; inputs={}; changes=[]
        for m in "ABCD":
            path=atomic/(sym+"_"+m+"_E01.sqlite3") if m in "AB" else ref
            inputs[m]=digest(path)
            frames=opened(path,m)
            series=trace_authority(frames)
            for at in (len(frames)//2+1, len(frames)-17):
                demand(trace_authority(frames[:at])==series[:at],"E07/E08 prefix changed")
            test[m]=2
            rec[m]=symmetry_probe(frames,series)
            rates[m]=ablation_rates(series)
            state[m]={x["cut"]:x for x in series}
            if m=="A":
                initial=read_states(opened(ref,m))
                changes=[dict(cut=x["cut"],op=x["op"],index=x["index"],before=initial[x["cut"]][1]["bias"],after=x["bias"],
                              old_reading=initial[x["cut"]][0],new_reading=x["reading"],
                              new_protector=x["protector"],phase=x["phase"],momentum=x["momentum"],
                              old_status=initial[x["cut"]][1]["outer"]["status"],new_status=x["status"],
                              old_phase=initial[x["cut"]][1]["classification"],old_momentum=initial[x["cut"]][1]["momentum"],
                              old_conflict=initial[x["cut"]][1]["conflict"],new_conflict=x["conflict"],
                              old_authority=initial[x["cut"]][1]["outer"]["authority"],new_authority=x["outer"])
                         for x in series if x["cut"]>=SPLIT and x["bias"]!=initial[x["cut"]][1]["bias"]]
        demand(rates["A"]==rates["B"],"A/B ablation differs; cannot collapse")
        opposed=[]; opening_opposed=[]
        for t in state["A"]:
            if t<SPLIT: continue
            reads={m:state[m][t] for m in PATHS}
            opening_pairs=tuple(a+b for a,b in combinations(PATHS,2) if {reads[a]["open_bias"],reads[b]["open_bias"]}==DIR)
            if opening_pairs:
                breach=set()
                for a,b in opening_pairs:
                    for loser,kept in ((a,b),(b,a)):
                        if (reads[loser]["open_protection_status"]=="CONTINUOUS_BREACH" and
                                reads[kept]["open_protection_status"]=="INTACT_THIS_CUT"):
                            breach.add((loser,kept))
                opening_opposed.append(dict(cut=t,pairs=opening_pairs,refutations=sorted(breach),
                                          reading={m:{k:v[k] for k in ("reading","open_bias","open_protector",
                                                       "open_protection_status","status","bias")} for m,v in reads.items()}))
            pairs=tuple(a+b for a,b in combinations(PATHS,2) if {reads[a]["bias"],reads[b]["bias"]}==DIR)
            if not pairs: continue
            exact=set()
            for a,b in pairs:
                for breached,intact in ((a,b),(b,a)):
                    if reads[breached]["protection_status"]=="CONTINUOUS_BREACH" and reads[intact]["protection_status"]=="INTACT_THIS_CUT":
                        exact.add((breached,intact))
            conclusion="DIRECT_COMPARATIVE_REFUTATION" if exact else "UNRESOLVED_FOR_COMMON_AUTHORITY"
            opposed.append(dict(cut=t,op=reads["A"]["op"],index=reads["A"]["index"],signature=pairs,decision=conclusion,
                                refutations=sorted(exact),alternative_readings={m:{k:x[k] for k in
                                ("reading","bias","phase","momentum","outer","protector","protection_status","status","conflict")} for m,x in reads.items()}))
        batches=[dict(cut=x["cut"],open=x["op"],proposals=x["competing"]) for x in state["A"].values() if x["competing"]]
        def simple(x):
            return (x["signature"],x["decision"],tuple(v["bias"] for v in x["alternative_readings"].values()))
        def material(x):
            return (simple(x),tuple((v["phase"],v["momentum"],v["outer"],v["status"],v["conflict"])
                                    for v in x["alternative_readings"].values()))
        def diff_material(x):
            return tuple(x[k] for k in ("before","after","old_status","new_status","old_phase","phase",
                                        "old_momentum","momentum","old_authority","new_authority","old_conflict","new_conflict"))
        ledger={m:[dict(cut=t,reading=x["reading"],probes=x["probes"],continues_without_grant=x["persists_without_grant"])
                   for t,x in state[m].items() if t>=SPLIT and (x["probes"] or x["persists_without_grant"])] for m in PATHS}
        private=dict(opposition=opposed,episodes=fold_episodes(opposed,simple,step=STEP),
                     material_episodes=fold_episodes(opposed,material,step=STEP),changed=changes,
                     changed_episodes=fold_episodes(changes,lambda x:(x["before"],x["after"]),step=STEP),
                     material_changed_episodes=fold_episodes(changes,diff_material,step=STEP),batches=batches,
                     ablation_witnesses=ledger,opening_opposition_posthoc=opening_opposed)
        dump(out/(sym+"_E07_E08_PRIVADO.json"),private)
        report[sym]=dict(opposed=len(opposed),episodes=len(private["episodes"]),changes=len(changes),
                         changed_episodes=len(private["changed_episodes"]),batches=len(batches),
                         material_episodes=len(private["material_episodes"]),
                         material_changed_episodes=len(private["material_changed_episodes"]),
                         changes_by_status=dict(Counter(x["old_status"]+"->"+x["new_status"] for x in changes)),
                         opponents_protected_unresolved=sum(any(y["phase"]=="PROTECTED_UNRESOLVED"
                             for k,y in x["alternative_readings"].items() if any(k in pair for pair in x["signature"]))
                             for x in opposed),
                         decisions=dict(Counter(x["decision"] for x in opposed)),
                         opening_opposed_posthoc=len(opening_opposed),
                         opening_refuted_posthoc=sum(bool(x["refutations"]) for x in opening_opposed),
                         opening_refuted_pairs_posthoc=sum(len(x["refutations"]) for x in opening_opposed),
                         rival_protection=dict(Counter(x["alternative_readings"][m]["protection_status"]
                           for x in opposed for m in PATHS if x["alternative_readings"][m]["bias"] in DIR)),
                         rates=rates,prefix_checks=test,reciprocal_mismatches=rec,source_sha256=inputs)
        dump(out/"RESUMEN_E07_E08_PRIVADO.json",report)
        print(sym,{k:v for k,v in report[sym].items() if k not in {"rates","source_sha256"}},flush=True)
    demand(sum(r["opposed"] for r in report.values())==1512,"Unexpected opposition cohort")
    demand(sum(r["changes"] for r in report.values())==259,"Unexpected E01 changes cohort")
    demand(sum(r["batches"] for r in report.values())==4,"Unexpected simultaneous conflicts")
    return report

GENEALOGY_EDGES={"h4_target","h4_leg","h4_structural_cause","h4_previous_protection",
                 "h4_previous_authority","h4_new_protection","h4_reference_protection",
                 "hierarchy_start","hierarchy_end","hierarchy_parent","hierarchy_proposed_parent",
                 "hierarchy_witness","hierarchy_transition","candidate_prior",
                 "candidate_origin","candidate_evidence","candidate_replaces",
                 "h4_crossing_candle","hierarchy_candle"}

def genealogy_index(frames):
    nodes,refs,at=extract(frames)
    bar={n["at"]:n for n in nodes.values() if n["kind"]=="CANDLE"}
    for uid,n in nodes.items():
        if not START<=n["at"]<END: raise ValueError("Graph cut outside development source")
        for rel,dst in refs[uid].items():
            if rel not in GENEALOGY_EDGES: continue
            if dst not in nodes or nodes[dst]["at"]>n["at"]:
                raise ValueError("Genealogy has unavailable evidence")
    return nodes,refs,at,bar

def ancestry_nodes(ix,seed,cut):
    nodes,refs,_,_=ix
    result=set(); waiting=list(seed)
    while waiting:
        uid=waiting.pop()
        if not uid or uid in result: continue
        if uid not in nodes or nodes[uid]["at"]>cut: raise ValueError("Noncausal genealogy")
        result.add(uid)
        waiting.extend(dst for rel,dst in refs.get(uid,{}).items() if rel in GENEALOGY_EDGES)
    return sorted(result,key=lambda uid:(nodes[uid]["at"],uid))

def pivot_token(n):
    return n["origin"],n["at"],n["payload"]["side"],n["price"]

def structural_token(ix,n):
    nodes,refs,_,_=ix; r=refs[n["id"]]
    n0=n["payload"]
    def token(uid):
        m=nodes[uid]
        if m["kind"]=="FRACTAL_CONFIRMED": return pivot_token(m)
        ref=refs[uid]
        return (m["kind"],m["at"],m["origin"],m["payload"].get("classification"),
                tuple(pivot_token(nodes[ref[k]]) for k in ("hierarchy_start","hierarchy_end","h4_target",
                                      "h4_new_protection","h4_previous_protection") if k in ref))
    return (n["kind"],n["lane"],n["at"],n["origin"],n0.get("classification"),n0.get("reason"),
            tuple((rel,token(r[rel])) for rel in sorted(r) if rel in GENEALOGY_EDGES
                  and nodes[r[rel]]["kind"]!="CANDLE" and not rel.startswith("candidate")))

def earliest_hierarchy_difference(lhs,rhs,cut):
    left,right=(defaultdict(set),defaultdict(set))
    for ix,m in zip((lhs,rhs),(left,right),strict=True):
        nodes,_,_,_=ix
        for n in nodes.values():
            if n["kind"] in {"HIERARCHY_LEG","HIERARCHY_PHASE"} and n["at"]<=cut:
                m[n["at"]].add(structural_token(ix,n))
    return next((t for t in sorted(left.keys()|right.keys()) if left[t]!=right[t]),None)

def first_branch_difference(ix,ids,other,other_ids):
    k={"FRACTAL_CONFIRMED","HIERARCHY_LEG","HIERARCHY_PHASE","H4_AUTHORITY","BOS","CHOCH"}
    other_sig={structural_token(other,other[0][uid]) for uid in other_ids if other[0][uid]["kind"] in k}
    return next((uid for uid in ids if ix[0][uid]["kind"] in k and
                 structural_token(ix,ix[0][uid]) not in other_sig),None)

def shared_geometry_disagreements(a,b,a_ids,b_ids,cut):
    def geometry(ix,uid):
        n=ix[0][uid]; r=ix[1][uid]
        if n["kind"]!="HIERARCHY_LEG" or not {"hierarchy_start","hierarchy_end"}<=r.keys():
            return None
        return tuple(pivot_token(ix[0][r[k]]) for k in ("hierarchy_start","hierarchy_end"))
    related={g for ix,ids in ((a,a_ids),(b,b_ids)) for uid in ids if (g:=geometry(ix,uid))}
    def enroll(ix):
        return {g:uid for uid,n in ix[0].items() if n["at"]<=cut and (g:=geometry(ix,uid)) in related}
    lhs,rhs=enroll(a),enroll(b); result=[]
    for g in sorted(lhs.keys()&rhs.keys(),key=lambda g:(max(q[1] for q in g),g)):
        u,v=lhs[g],rhs[g]
        x,y=a[0][u],b[0][v]
        if structural_token(a,x)!=structural_token(b,y):
            result.append(dict(known=max(x["at"],y["at"]),geometry=g,
                               reference=dict(id=u,tag=x["payload"]["classification"],why=x["payload"]["reason"]),
                               e01=dict(id=v,tag=y["payload"]["classification"],why=y["payload"]["reason"])))
    return result

def lifecycle_until(index,authority,first):
    from evidencia_cruce_hsi import classify
    nodes,edges,by_cut,bars=index
    ref=nodes[authority]; r=edges[authority]
    protect=nodes[r["h4_new_protection"]]
    prev=None
    for t,c in bars.items():
        if t<=first: prev=c; continue
        cal=boundary(prev["payload"],c["payload"],STEP,tolerate_96h=True)
        obs=classify(prev["payload"],c["payload"],
                     dict(id=protect["id"],level=protect["price"],side=protect["payload"]["side"],
                          known=protect["at"],origin=protect["origin"]),cal,STEP)
        actions=[nodes[uid] for uid in by_cut[t] if (n:=nodes[uid])["kind"]=="H4_AUTHORITY"
                 and n["lane"]=="outer" and edges[n["id"]].get("h4_previous_authority")==authority]
        if actions:
            e=actions[0]; validity=e["payload"]["validity"]
            if validity=="INVALIDATED" and obs["classification"]!="CLOSE_CROSS":
                raise ValueError("Invalidation is not a continuous confirmed crossing")
            return dict(cut=t,event=e["id"],type=("REPLACED" if validity=="ACTIVE" else validity),
                        candle=c["id"],observation=obs["classification"],
                        ruling=("LOCAL_REFUTATION" if validity=="INVALIDATED" else "NOT_REFUTATION"))
        if obs["classification"]=="CLOSE_CROSS":
            return dict(cut=t,event=None,type="CLOSE_CROSS_UNRECORDED",candle=c["id"],ruling="REQUIRES_ADJUDICATION")
        prev=c
    return dict(cut=None,type="RIGHT_CENSORED",ruling="NOT_REFUTATION")

def audit_referenced_breaks(ix,ids):
    from evidencia_cruce_hsi import classify
    nodes,edges,_,bars=ix; sequence=list(bars)
    prev={t:bars[sequence[i-1]]["payload"] for i,t in enumerate(sequence) if i}
    mirror={"UP":"DOWN","DOWN":"UP"}
    def inv(b):
        return {**b,"open":1/b["open"],"high":1/b["low"],"low":1/b["high"],"close":1/b["close"]}
    count=0
    for uid in ids:
        e=nodes[uid]
        if e["kind"] not in {"BOS","CHOCH"}: continue
        t=e["at"]; c=bars[t]["payload"]; p=nodes[edges[uid]["h4_target"]]
        demand(causal_level(p,c[O]),"Referenced break uses a level unavailable at opening")
        pivot=dict(id=p["id"],level=p["price"],side=p["payload"]["side"],known=p["at"],origin=p["origin"])
        cal=boundary(prev[t],c,STEP,tolerate_96h=True)
        a=classify(prev[t],c,pivot,cal,STEP)
        b=classify(inv(prev[t]),inv(c),{**pivot,"level":1/pivot["level"],"side":mirror[pivot["side"]]},cal,STEP)
        demand(a["classification"]==b["classification"]=="CLOSE_CROSS","Genealogy breaks fail causal mirror")
        count+=1
    return count

def blind_genealogy_packet(destination, choices):
    from revision_ciega_hsi04 import svg
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
    from hashlib import sha256
    from html import escape
    cases={}; mapping={}
    # Opaque case IDs are stable for this private reproduction. No market symbol
    # or date is exposed; a new context changes IDs. This is blinding, not encryption.
    for (symbol,cut),(bars,labels) in sorted(choices.items()):
        case="HG-"+sha256(encode([symbol,cut,"965c46c",digest_identity(bars,cut)])).hexdigest()[:16].upper()
        prefix=[n["payload"] for t,n in bars.items() if t<=cut]
        demand(prefix and prefix[-1][T]==cut and prefix[0][O]>=START and prefix[-1][T]<END,"Blind prefix is not authorized")
        anchor=prefix[0]["open"]; origin=prefix[0][O]; local=946684800
        rows=[{O:p[O]-origin+local,T:p[T]-origin+local,**{k:p[k]/anchor*100 for k in ("open","high","low","close")}}
              for p in prefix]
        cases[case]=dict(cut=rows[-1][T],candles=rows)
        mapping[case]=dict(symbol=symbol,original_cut=cut,relative_origin=origin,normalization=anchor,strata=sorted(labels))
    cases=dict(sorted(cases.items())); mapping=dict(sorted(mapping.items()))
    rubric="""# Rúbrica ciega H4: genealogía y autoridad
Solo velas H4 normalizadas desde el contexto inicial; el reloj desplazado conserva intervalos, no es fecha/huso del proveedor. El gráfico muestra hasta 144 velas finales; JSON contiene todo el contexto disponible, nunca después del corte.

Sin consultar informes, mercado original u otras fichas por semejanza, documente en cada caso: (1) pivote/origen y primer cierre que lo confirma, (2) parentesco/alcance que puede justificar en ese momento, (3) ruptura por cierre, toque, mecha, salto o evidencia insuficiente, (4) protector y vigencia, (5) si dos estructuras pueden coexistir, (6) argumento alternativo con la misma evidencia, y (7) decisivo, parcialmente justificable o indeterminado. Cite tiempo relativo y precio normalizado. No deduzca trayectoria intravela a partir del OHLC.

Antes de conciliar, sellar la devolución por SHA-256. Criterios técnicos bloqueantes: pivote o testigo futuro, retrodatación, ruptura sin cierre frente a nivel preconocido, o transferencia sin causalidad. No se fija cuota de acuerdo, cobertura ni ganador. Un desacuerdo material no resuelto impide certificar H4; una abstención fundada no es un fallo.
"""
    page=["<!doctype html><meta charset=utf-8><title>H4 revisión privada</title>",
          "<style>body{background:#101929;color:#eef4fb;font:16px system-ui;margin:2rem}svg{width:100%;max-width:960px;background:#182539}</style>",
          "<h1>Fichas H4: revisión independiente</h1><p>Precio y reloj normalizados. El contexto completo está en EVIDENCIA_H4.json.</p>"]
    for k,c in cases.items():
        page.extend((f"<details><summary>{escape(k)}</summary>",
                     svg(dict(cut=c["cut"],candles=c["candles"][-144:],focus_level=None)),
                     "</details>"))
    files={"FICHAS_H4.html":"".join(page).encode("utf8"),
           "EVIDENCIA_H4.json":encode({"frame":"H4","cases":cases}),
           "RUBRICA_H4.md":rubric.encode("utf8"),
           "PLANTILLA_H4.json":encode({"cases":[dict(case_id=k,origin=None,confirmed_at=None,parent=None,
                event_type=None,protector=None,validity=None,alternative=None,judgment=None,evidence=[]) for k in cases]})}
    manifest={name:sha256(raw).hexdigest() for name,raw in files.items()}
    files["MANIFIESTO_H4.json"]=encode(dict(case_ids=list(cases),files=manifest))
    out=destination/"H4_REVISION_METODOLOGICA_CIEGA_PRIVADA.zip"
    with ZipFile(out,"x",compression=ZIP_DEFLATED) as z:
        for name,raw in sorted(files.items()):
            z.writestr(ZipInfo(name,date_time=(1980,1,1,0,0,0)),raw,compress_type=ZIP_DEFLATED)
    with ZipFile(out) as z:
        demand(z.testzip() is None and set(z.namelist())==set(files),"Unexpected material in blind ZIP")
        demand(all(sha256(z.read(name)).hexdigest()==value for name,value in manifest.items()),"Blind member altered")
    dump(destination/"CLAVE_SELLADA_NO_ENTREGAR_H4.json",
         dict(candidate_ref="965c46c98e678f514d244bdaff350fe42e0bb46f",separate=True,cases=mapping,zip_sha256=digest(out)))
    return dict(cases=len(cases),zip_sha256=digest(out),manifest_sha256=sha256(files["MANIFIESTO_H4.json"]).hexdigest())

def digest_identity(bars,cut):
    from hashlib import sha256
    return sha256(encode([n["payload"] for t,n in bars.items() if t<=cut])).hexdigest()

def audit_genealogy(reference, atomic, prior_rules, out):
    def load_graph(path,m,cut=END-1):
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
            start,end=db.execute("SELECT min(cut),max(cut) FROM frames WHERE method=?",(m,)).fetchone()
            demand(start is not None and START<=start<SPLIT<=end<END,"SQLite outside authorized partitions")
            return reconstruct(db,m,cut)
    aggregate={}; choices={}; diagnostics={}
    def choose(sym,bars,t,tag):
        if (sym,t) not in choices: choices[(sym,t)]=(bars,set())
        choices[(sym,t)][1].add(tag)
    for sym in SYMBOLS:
        ref=reference/sym/"MSG_V2_AUTORIDAD_H4.sqlite3"; opt=atomic/(sym+"_A_E01.sqlite3")
        fg=load_graph(ref,"A"); ag=load_graph(opt,"A")
        li,ri=genealogy_index(fg),genealogy_index(ag)
        old,new=read_states(fg),read_states(ag)
        ledger=json.loads((prior_rules/(sym+"_E07_E08_PRIVADO.json")).read_bytes())
        demand(len(old)==len(new) and old.keys()==new.keys(),"Replay cut divergence")
        for t in old: demand(li[3][t]["payload"]==ri[3][t]["payload"],"Raw candle input differs")
        exact=[]; pairs=defaultdict(list)
        for i,t in enumerate(old):
            if t<SPLIT: continue
            a,b=(v[t][1] for v in (old,new))
            if (a["outer"]["status"]==b["outer"]["status"]=="ACTIVE" and {a["bias"],b["bias"]}==DIR):
                signature=(a["outer"]["authority"],b["outer"]["authority"])
                pairs[signature].append(t)
                exact.append(dict(cut=t,op=li[3][t]["origin"],index=i,ids=signature,phase_a=a["classification"],phase_b=b["classification"],
                                  momentum_a=a["momentum"],momentum_b=b["momentum"]))
        episodes=fold_episodes(exact,lambda x:(x["ids"],x["phase_a"],x["phase_b"],x["momentum_a"],x["momentum_b"]),step=STEP)
        pair_ledgers=[]; mirror_matches=0; prefix=0
        for (aid,bid),cuts in pairs.items():
            start=cuts[0]; left=ancestry_nodes(li,[aid],start); right=ancestry_nodes(ri,[bid],start)
            mirror_matches+=audit_referenced_breaks(li,left)+audit_referenced_breaks(ri,right)
            for path,full,ids,grant in ((ref,li,left,aid),(opt,ri,right,bid)):
                truncated=genealogy_index(load_graph(path,"A",start))
                demand(ids==ancestry_nodes(truncated,[grant],start),"Genealogy is not prefix invariant")
                demand(all(truncated[0][uid]==full[0][uid] and truncated[1][uid]==full[1][uid]
                           for uid in ids),"Genealogy payload or link altered under truncation")
                prefix+=1
            term_a=lifecycle_until(li,aid,start); term_b=lifecycle_until(ri,bid,start)
            # Pairwise direction is genuinely external in both branches. Nested
            # momentum alone cannot explain two accredited outer allocations.
            aq,bq=li[0][aid],ri[0][bid]
            link_a,link_b=li[1][aid],ri[1][bid]
            pa,pb=li[0][link_a["h4_new_protection"]],ri[0][link_b["h4_new_protection"]]
            ta,tb=li[0][link_a["h4_target"]],ri[0][link_b["h4_target"]]
            xa=sorted((pa["price"],ta["price"])); xb=sorted((pb["price"],tb["price"]))
            relation=("A_CONTAINS_B" if xa[0]<xb[0]<xb[1]<xa[1] else "B_CONTAINS_A" if xb[0]<xa[0]<xa[1]<xb[1]
                      else "DISJOINT" if xa[1]<xb[0] or xb[1]<xa[0] else "OVERLAP_OR_TOUCH")
            choose(sym,ri[3],start,"RIVALIDAD_PRIORITARIA")
            pair_ledgers.append(dict(first=start,closes=len(cuts),last=cuts[-1],range_relation=relation,
                prior_global_geometry_divergence=earliest_hierarchy_difference(li,ri,start),state_a=old[start][1],
                state_b=new[start][1],first_a_only=first_branch_difference(li,left,ri,right),
                first_b_only=first_branch_difference(ri,right,li,left),terminal_a=term_a,terminal_b=term_b,
                shared_geometry=shared_geometry_disagreements(li,ri,left,right,start),
                grant_a=aid,grant_b=bid,graph_a={u:dict(event=li[0][u],refs=li[1][u]) for u in left},
                graph_b={u:dict(event=ri[0][u],refs=ri[1][u]) for u in right}))
        # Confirm previously reported contrast cohorts without making them a new
        # source of market evidence. The ID links still point into their own graph.
        def comparable(modes, rows, t, opening=False):
            result={}
            for m in sorted(rows):
                graph=modes[m][0]; states=modes[m][1]; ts=list(states)
                n=ts.index(t)
                point=states[ts[n-1] if opening else t][1]
                after=states[t][1]
                cause=[uid for uid in graph[2][t] if graph[0][uid]["kind"] in {"BOS","CHOCH","H4_AUTHORITY"}]
                ids=ancestry_nodes(graph,[point["outer"]["authority"],after["outer"]["authority"],*cause],t)
                result[m]=dict(before=point["outer"],after=after["outer"],
                            graph={u:dict(event=graph[0][u],refs=graph[1][u]) for u in ids},
                            checks=audit_referenced_breaks(graph,ids))
            return result
        modes={"A":(ri,new)}
        for m in "CD":
            frames=load_graph(ref,m)
            modes[m]=(genealogy_index(frames),read_states(frames))
            del frames
        cohorts={}
        if ledger["opposition"]:
            ex=ledger["opposition"][0]
            choose(sym,ri[3],ex["cut"],"OPOSICION_ENTRE_METODOS")
            cohorts["first_opposition"]=dict(cut=ex["cut"],branches=comparable(modes,set("".join(ex["signature"])),ex["cut"]))
        example=next((r for r in ledger["opening_opposition_posthoc"] if r["refutations"]),None)
        if example:
            t=example["cut"]
            choose(sym,ri[3],t,"REFUTACION_DE_PROTECCION")
            rivals=set(m for pair in example["refutations"] for m in pair)
            refuted=comparable(modes,rivals,t,opening=True)
            demand(all(refuted[a]["after"]["status"]=="INVALIDATED" and refuted[b]["after"]["status"]=="ACTIVE"
                       for a,b in example["refutations"]),"Refutation is not in the preserved lifecycle")
            cohorts["first_opening_refutation"]=dict(cut=t,branches=refuted)
        mirror_matches+=sum(v["checks"] for item in cohorts.values() for v in item["branches"].values())
        if ledger["changed"]:
            x=next((r for r in ledger["changed"] if r["old_status"]=="ACTIVE" and r["new_status"]=="INVALIDATED"),None)
            if x:
                choose(sym,ri[3],x["cut"],"INVALIDACION_TRAS_E01")
                branches=comparable({"old":(li,old),"E01":(ri,new)},{"old","E01"},x["cut"],opening=True)
                cohorts["first_e01_invalidation"]=dict(cut=x["cut"],branches=branches)
                mirror_matches+=sum(v["checks"] for v in branches.values())
        for batch in ledger["batches"]:
            t=batch["cut"]
            demand(all(kind not in {"H4_AUTHORITY","BOS","CHOCH"} for kind in
                       (ri[0][uid]["kind"] for uid in ri[2][t])),"Same-close control has authority allocation")
            choose(sym,ri[3],t,"ABSTENCION")
        # Confirm strict prior-active internal and external grants, same protector
        # identity, distinct target and an independently witnessed outer BOS.
        active={}; promotions=[]
        for frame in ag:
            opened=active.copy(); t=frame["cut"]; op=ri[3][t]["origin"]
            for n in frame["delta"]["nodes"]:
                if n["kind"]!="H4_AUTHORITY": continue
                r=ri[1][n["id"]]; lane=n["lane"]
                if n["payload"]["validity"]!="ACTIVE":
                    active.pop(lane,None); continue
                if lane=="outer" and t>=SPLIT and {"outer","inner"}<=opened.keys():
                    oldouter,oldinner=opened["outer"],opened["inner"]
                    x,y=ri[1][oldouter["id"]],ri[1][oldinner["id"]]
                    if (t>oldinner["at"]<=op and y["h4_new_protection"]==r["h4_new_protection"]
                        and y["h4_target"]!=r["h4_target"] and r.get("h4_previous_authority")==oldouter["id"]):
                        seeds=[oldinner["id"],oldouter["id"],n["id"]]
                        ids=ancestry_nodes(ri,seeds,t)
                        mirror_matches+=audit_referenced_breaks(ri,ids)
                        promotions.append(dict(at=t,promoted=n["id"],prior_inner=oldinner["id"],prior_outer=oldouter["id"],
                                               genealogy=ids))
                        choose(sym,ri[3],t,"ASCENSO_ESTRICTO")
                active[lane]=n
        dump(out/(sym+"_GENEALOGIA_PRIVADA.json"),dict(episode_rows=exact,material_episodes=episodes,
                  authority_pairs=pair_ledgers,contrast={"external_methods":ledger["opposition"],
                  "first_opening_refutation":example,"batches":ledger["batches"],"promotions":promotions,"crosschecks":cohorts}))
        diagnostics[sym]=dict(priority_closes=len(exact),authority_pairs=len(pairs),material_episodes=len(episodes),
               mirrored_referenced_breaks=mirror_matches,prefix_checks=prefix,promotions=len(promotions),
               batch_controls=len(ledger["batches"]),external_method_opposition=len(ledger["opposition"]),
               range_relation=Counter(x["range_relation"] for x in pair_ledgers),
               terminals=[(x["terminal_a"]["type"],x["terminal_b"]["type"]) for x in pair_ledgers],
               common_geometry_differences=sum(len(x["shared_geometry"]) for x in pair_ledgers))
        print(sym,diagnostics[sym],flush=True)
    demand(diagnostics["AUDUSD"]["priority_closes"]==63,"Missing AUDUSD priority controls")
    demand(sum(v["promotions"] for v in diagnostics.values())==2,"Strict promotion receipts differ")
    demand(sum(v["batch_controls"] for v in diagnostics.values())==4,"Batch receipts differ")
    aggregate.update(methods=diagnostics,blind=blind_genealogy_packet(out,choices))
    dump(out/"RESULTADO_GENEALOGIA_PRIVADO.json",aggregate)
    return aggregate


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("audit_matrix",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--verificar-sqlite",action="store_true",help="Contrastar la autoridad y FVG desde SQLite existente.")
    cli.add_argument("--browser",action="store_true",help="Exportar la película privada al visor local existente.")
    cli.add_argument("--atomico-desde",type=Path,help="Comparar experimento E01 con SQLite congelado.")
    cli.add_argument("--reglas-desde",type=Path,help="E07/E08 desde SQLite E01; source es la referencia SQLite original.")
    cli.add_argument("--genealogia-desde",type=Path,help="Auditoría H4 genealógica; audit_matrix apunta al recibo E07/E08.")
    args=cli.parse_args()
    source=private_root(args.source)
    matrix=private_root(args.audit_matrix)
    out=private_root(args.output)
    if args.genealogia_desde:
        atomic=private_root(args.genealogia_desde)
        out.mkdir()
        audit_genealogy(source,atomic,matrix,out)
        return
    if args.reglas_desde:
        atomic=private_root(args.reglas_desde)
        out.mkdir()
        compare_authority_rules(source,atomic,out)
        return
    demand(source.name=="ForexClub_5Pares_PreReserva_20261218","Única fuente histórica autorizada")
    receipt=source/"MANIFIESTO_5_PARES_RECUPERACION.json"
    manifest=json.loads(receipt.read_bytes())
    demand(manifest["cutoff_exclusive"]==END and manifest["entry_authorized"] is False,"Guardas de fuente inválidas")
    if args.atomico_desde:
        reference=private_root(args.atomico_desde)
        out.mkdir()
        atomic_comparison(source,manifest,reference,out)
        return
    if args.verificar_sqlite:
        dump(out/"CONTRASTE_AUTORIDAD_FVG_PRIVADO.json",followup(out,source,manifest))
        return
    out.mkdir()
    fvg=check_synthetic_prior(matrix)
    aggregate=dict(mode="OBSERVE_ONLY_NO_ORDER",entry_authorized=False,reserves_opened=False,manifest_sha256=digest(receipt),fvg=fvg,results={})
    dump(out/"RESUMEN_CINCO_PARES_H4.json",aggregate)
    for sym in SYMBOLS:
        stats=run_symbol(source,out,manifest,sym,args.browser)
        aggregate["results"][sym]=stats
        dump(out/"RESUMEN_CINCO_PARES_H4.json",aggregate)
        print(sym,stats["input"]["development"],stats["opposed_unique_cuts"],stats["prefix_matches"],flush=True)

if __name__=="__main__":
    main()
