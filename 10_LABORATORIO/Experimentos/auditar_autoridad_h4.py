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

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("audit_matrix",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--verificar-sqlite",action="store_true",help="Contrastar la autoridad y FVG desde SQLite existente.")
    cli.add_argument("--browser",action="store_true",help="Exportar la película privada al visor local existente.")
    args=cli.parse_args()
    source=private_root(args.source)
    matrix=private_root(args.audit_matrix)
    out=private_root(args.output)
    demand(source.name=="ForexClub_5Pares_PreReserva_20261218","Única fuente histórica autorizada")
    receipt=source/"MANIFIESTO_5_PARES_RECUPERACION.json"
    manifest=json.loads(receipt.read_bytes())
    demand(manifest["cutoff_exclusive"]==END and manifest["entry_authorized"] is False,"Guardas de fuente inválidas")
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
