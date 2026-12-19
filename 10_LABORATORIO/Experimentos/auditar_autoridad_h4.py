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


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("audit_matrix",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--verificar-sqlite",action="store_true",help="Contrastar la autoridad y FVG desde SQLite existente.")
    cli.add_argument("--browser",action="store_true",help="Exportar la película privada al visor local existente.")
    cli.add_argument("--atomico-desde",type=Path,help="Comparar experimento E01 con SQLite congelado.")
    args=cli.parse_args()
    source=private_root(args.source)
    matrix=private_root(args.audit_matrix)
    out=private_root(args.output)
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
