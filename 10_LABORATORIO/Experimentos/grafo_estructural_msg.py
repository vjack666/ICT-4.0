"""MSG D1 laboratory journal. Consume sealed development evidence; never consult reserve."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import time

from auditar_linaje_sla_d1 import METHODS
from contrastar_fractales_sin_corredor_hsi import END, O, SPLIT, T, digest, encode, extract, freeze, records
from evidencia_cruce_hsi import CONTINUOUS, TOLERATED
from fractal_estructural import missing_duration
from contrastar_fractales_sin_corredor_hsi import compromised_at_reopening
from memoria_jerarquica_hsi import identify
from reconstruir_autoridad_sla_d1 import replay

VERSION="MSG_D1_V1"
MODE="OBSERVE_ONLY_NO_ORDER"


def hypotheses(event, pivots, segment):
    """Compare causal nominations, never vote them into structural truth."""
    p=event["protection"]
    t=event["target"]
    eligible=[x for x in pivots if x["side"]==p["side"] and x["known"]<=event["opened"] and
              segment[x["origin"]]==segment[event["opened"]]]
    before=[x for x in eligible if x["origin"]<t["origin"]]
    after=[x for x in eligible if t["origin"]<x["origin"]<event["opened"]]
    extreme=(min if p["side"]=="DOWN" else max)([x["level"] for x in after],default=None)
    matches=[x for x in after if x["level"]==extreme]
    return {"swing_origin":max(before,key=lambda x:x["origin"])["id"] if before else None,
            "displacement_origin":matches[0]["id"] if len(matches)==1 else None,
            "break_confirmed":p["id"] if event["scope"]!="UNKNOWN" else None}


def lifecycle(prior, kind, point, cut, scope, parent_id=None, evidence_fresh=False):
    """State change only, never infer trend or use a future follow-up."""
    actions=[]
    if kind in ("GAP","PARENT_LOST"):
        if prior and prior["validity"]=="ACTIVE":
            new={**prior,"validity":"SUSPENDED","suspended_at":cut}
            return new,[("SUSPENDED",new,"CONTINUITY_UNVERIFIED" if kind=="GAP" else "PARENT_NOT_ACTIVE_IN_MSG")]
        return prior,actions
    if kind=="CHOCH":
        if prior and prior["point"]["id"]==point["id"] and prior["validity"] in ("ACTIVE","SUSPENDED","UNKNOWN"):
            new={**prior,"validity":"INVALIDATED"}
            return new,[("INVALIDATED",new,"OWN_CLOSED_CROSS")]
        return prior,actions
    if kind!="BOS":
        raise ValueError("Unknown lifecycle input")
    same=prior and prior["point"]["id"]==point["id"] and prior["validity"] not in ("INVALIDATED","REPLACED")
    if same:
        if prior["validity"]=="SUSPENDED" and scope!="UNKNOWN" and evidence_fresh:
            new={**prior,"validity":"ACTIVE","scope":scope,"parent_id":parent_id}
            return new,[("RESUMED",new,"FRESH_CLOSED_EVIDENCE_AFTER_GAP")]
        if prior["validity"]=="UNKNOWN" and scope!="UNKNOWN":
            new={**prior,"validity":"ACTIVE","scope":scope,"parent_id":parent_id}
            return new,[("ACQUIRED",new,"SCOPE_FIRST_JUSTIFIED")]
        if prior["validity"]=="ACTIVE" and (scope=="UNKNOWN" or parent_id!=prior["parent_id"]):
            new={**prior,"validity":"SUSPENDED","suspended_at":cut}
            return new,[("SUSPENDED",new,"PARENT_SCOPE_NO_LONGER_SUPPORTED")]
        return prior,actions
    if prior and prior["validity"] not in ("INVALIDATED","REPLACED"):
        old={**prior,"validity":"REPLACED"}
        actions.append(("REPLACED",old,"DIFFERENT_PROTECTION_AT_OWN_BOS"))
    new={"point":point,"validity":"ACTIVE" if scope!="UNKNOWN" else "UNKNOWN","scope":scope,
         "parent_id":parent_id,"suspended_at":None}
    actions.append(("ACQUIRED" if scope!="UNKNOWN" else "AUTHORITY_UNKNOWN",new,"BOS_SCOPE_EVIDENCE"))
    return new,actions


def journal(rows, snaps, method, scale, source=None, *, resume_gate=None, resume_evidence=None, preserve_on_pause=None, calendar_fact=None, symbol=None, tolerate_96h=False):
    observed,labels=replay(rows,method,scale,snaps,tolerate_96h=tolerate_96h) if source is None else source
    by_cut={(x["lane"],x["cut"]):x for x in observed}
    levels={}
    contexts={}
    book=defaultdict(list)
    for side in ("outer","inner"):
        points,segments,_=extract(rows,method,side=="inner",scale,tolerate_96h=tolerate_96h)
        contexts[side]=(points,segments)
        for p in points:
            book[p["known"]].append((side,p))
    out=[]; active={}; basis={}; parent_points={}
    origin_cuts={b[O]:b[T] for b in rows}
    last_pause_open=prior_candle=None
    def emit(kind,side,cut,obj,origin,price,refs,payload):
        item={"symbol":symbol or "EURUSD","frame":"D1","method":method,"version":VERSION,"kind":kind,
              "lane":side,"object_id":obj,"at":cut,"available_at":cut,"origin":origin,
              "price":price,"references":refs,"payload":payload}
        item["id"]=identify(*( (symbol,) if symbol is not None else () ),VERSION,method,side,kind,cut,obj)
        out.append(item)
        return item["id"]
    for i,b in enumerate(rows):
        cut,opened=b[T],b[O]
        if i and labels[cut]!=CONTINUOUS:
            last_pause_open=opened
        candle=emit("CANDLE","data",cut,str(cut),opened,b["close"],{},b)
        for side,point in sorted(book[cut],key=lambda x:(x[0],x[1]["id"])):
            # The detector exposes the pivot origin only when confirmed. No backdated candidate.
            levels[point["id"]]=emit("FRACTAL_CONFIRMED",side,cut,point["id"],point["origin"],point["level"],
                                     {"confirmation_candle":candle,"origin_candle_cut":origin_cuts[point["origin"]]},
                                     {"side":point["side"]})
        for side in ("outer","inner"):
            previous=active.get(side)
            def states(changes, supporting):
                for tag,state,reason in changes:
                    p=state["point"]
                    emit(tag,side,cut,p["id"],p["origin"],p["level"],
                         {"level":levels[p["id"]],"evidence":supporting,"parent":state["parent_id"]},
                         {**state,"reason":reason})
            if i and labels[cut]!=CONTINUOUS:
                keep=(preserve_on_pause is not None and previous and previous["validity"]=="ACTIVE"
                      and preserve_on_pause(side,previous,rows[i-1],b,labels[cut]))
                if tolerate_96h:
                    if preserve_on_pause is not None:
                        raise ValueError("Do not mix continuity policies.")
                    keep=bool(labels[cut]==TOLERATED and previous and previous["validity"]=="ACTIVE"
                              and not compromised_at_reopening(b,previous["point"]))
                if side=="outer" and (calendar_fact is not None or tolerate_96h):
                    detail=(calendar_fact(rows[i-1],b,labels[cut]) if calendar_fact else {
                        "boundary":labels[cut],"missing_interval_seconds":missing_duration(rows[i-1],b,86400),
                        "actual_cause":"UNVERIFIED","possible_causes":["WEEKEND","HOLIDAY","MAINTENANCE","DATA_GAP"],
                        "first_candle_open_jump_is_not_a_break":True})
                    point=previous["point"] if previous else None
                    decision=(("PRESERVED_TOLERATED_96H" if tolerate_96h else "PRESERVED_EXPERIMENTALLY") if keep else
                              ("SUSPENDED_REOPENING_COMPROMISED" if tolerate_96h and labels[cut]==TOLERATED else "SUSPENDED_IF_ACTIVE")
                              if previous and previous["validity"]=="ACTIVE" else "NO_ACTIVE_LEVEL")
                    emit("CALENDAR_EVIDENCE",side,cut,str(cut),opened,b["close"],
                         {"close":candle,"prior_calendar_candle":prior_candle,
                          "level":levels[point["id"]] if point else None},
                         {**detail,"decision":decision,"historical_schedule_verified":False})
                if not keep:
                    active[side],changes=lifecycle(previous,"GAP",None,cut,"UNKNOWN")
                    states(changes,candle)
            current=active.get(side)
            outer_state=active.get("outer")
            if side=="inner" and current and current["parent_id"]:
                parent_point=parent_points[current["parent_id"]]
                if not outer_state or outer_state["point"]["id"]!=parent_point or outer_state["validity"]!="ACTIVE":
                    active[side],changes=lifecycle(current,"PARENT_LOST",None,cut,"UNKNOWN")
                    states(changes,candle)
            x=by_cut.get((side,cut))
            if not x:
                continue
            p,t=x["protection"],x["target"]
            parent=x["parent"]
            pg=basis[parent["allocation_event_id"]] if parent else None
            origin=emit("MOVEMENT",side,cut,x["id"],p["origin"],p["level"],
                        {"start":levels[p["id"]],"target":levels[t["id"]],"close":candle},x["impulse"])
            bid=emit(x["kind"],side,cut,x["id"],t["origin"],t["level"],
                     {"movement":origin,"close":candle,"target":levels[t["id"]],"protection":levels[p["id"]],
                      "parent":pg,"previous_allocation":basis.get(x["last_allocation_event"])},
                     {"scope":x["scope"],"reason":x["reason"],
                      "hypotheses":hypotheses(x,*contexts[side]) if x["kind"]=="BOS" else {}})
            basis[x["id"]]=bid
            if side=="outer" and x["kind"]=="BOS":
                parent_points[bid]=p["id"]
            current=active.get(side)
            accepted=x["scope"]
            if side=="inner" and (not pg or not outer_state or
                outer_state["point"]["id"]!=parent_points[pg] or outer_state["validity"]!="ACTIVE"):
                accepted="UNKNOWN"
            fresh=bool(current and current["suspended_at"] is not None and
                       x["target"]["known"]>current["suspended_at"] and
                       labels[cut]==CONTINUOUS and accepted!="UNKNOWN")
            if (resume_gate is not None and fresh and x["kind"]=="BOS" and
                    current["validity"]=="SUSPENDED" and current["point"]["id"]==p["id"]):
                fresh=resume_gate(last_pause_open,t,b)
            if (resume_evidence is not None and fresh and x["kind"]=="BOS" and
                    current["validity"]=="SUSPENDED" and current["point"]["id"]==p["id"]):
                fresh=resume_evidence(last_pause_open,x,b)
            active[side],changes=lifecycle(current,x["kind"],p,cut,accepted,pg,fresh)
            states(changes,bid)
        prior_candle=candle
    return out

def persist(path, histories):
    with closing(sqlite3.connect(path)) as cx, cx:
        cx.executescript("""
        CREATE TABLE IF NOT EXISTS events(
            seq INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE,
            method TEXT NOT NULL, at INTEGER NOT NULL, data TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS by_cut ON events(method,at,seq);
        CREATE TRIGGER IF NOT EXISTS no_event_replace BEFORE INSERT ON events
            WHEN EXISTS(SELECT 1 FROM events WHERE id=NEW.id OR seq=NEW.seq)
            BEGIN SELECT RAISE(ABORT,'Append-only journal'); END;
        CREATE TRIGGER IF NOT EXISTS no_event_update BEFORE UPDATE ON events
            BEGIN SELECT RAISE(ABORT,'Append-only journal'); END;
        CREATE TRIGGER IF NOT EXISTS no_event_delete BEFORE DELETE ON events
            BEGIN SELECT RAISE(ABORT,'Append-only journal'); END;
        """)
        existing=list(cx.execute("SELECT id,data FROM events ORDER BY seq"))
        incoming=[(e["id"],encode(e).decode("utf-8")) for m in METHODS for e in histories[m]]
        if existing:
            if existing!=incoming:
                raise ValueError("Refuse to overwrite an existing journal; choose a new artifact.")
        else:
            cx.executemany("INSERT INTO events(id,method,at,data) VALUES(?,?,?,?)",
                           [(eid,json.loads(data)["method"],json.loads(data)["at"],data) for eid,data in incoming])


def as_of(cx, method, cut):
    return [json.loads(data) for data, in cx.execute(
        "SELECT data FROM events WHERE method=? AND at<=? ORDER BY at,seq",(method,cut))]


def validate(events):
    known=set()
    for e in events:
        if e["id"] in known or not e["origin"]<=e["available_at"]==e["at"]:
            raise ValueError("Duplicate or backdated event")
        for name,ref in e["references"].items():
            if ref is not None and name!="origin_candle_cut" and ref not in known:
                raise ValueError("Absent or forward reference")
            if name=="origin_candle_cut" and ref>e["at"]:
                raise ValueError("Future origin candle")
        known.add(e["id"])


def audit(bundle,dest):
    start=time.perf_counter()
    path=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    if seal["entry_authorized"] is not False or digest(path)!=seal["sqlite_sha256"]:
        raise ValueError("Unexpected or executable source")
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        rows,snaps=records(db,"D1")
    cuts=[i for i,b in enumerate(rows) if SPLIT<=b[T]<END]
    if len(cuts)!=259 or any(x[T]>=END for x in rows):
        raise ValueError("Unexpected development interval")
    scale=seal["scales"]["D1"]
    history={m:journal(rows,snaps,m,scale) for m in METHODS}
    for items in history.values():
        validate(items)
    dest.mkdir(parents=True,exist_ok=True)
    db_path=dest/"MSG_D1_PRIVADO.sqlite3"
    persist(db_path,history)
    receipt={"version":VERSION,"mode":MODE,"entry_authorized":False,"holdout_opened":False,
             "source_sha256":seal["sqlite_sha256"],"methods":{}}
    with closing(sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        for m,events in history.items():
            checks=0
            for i in cuts:
                actual=as_of(cx,m,rows[i][T])
                partial=journal(rows[:i+1],snaps,m,scale)
                if actual!=partial:
                    raise ValueError("Future leak or restart mismatch")
                checks+=1
            available=Counter(); agree=Counter(); boxes=Counter()
            level_coords={e["object_id"]:(e["origin"],e["price"],e["payload"]["side"])
                          for e in events if e["kind"]=="FRACTAL_CONFIRMED"}
            for e in events:
                if e["at"]<SPLIT:
                    continue
                boxes[e["kind"]]+=1
                if e["kind"]=="BOS":
                    candidates=e["payload"]["hypotheses"]
                    available.update(k for k,v in candidates.items() if v is not None)
                    keys=tuple(candidates)
                    for i,a in enumerate(keys):
                        for b in keys[i+1:]:
                            if candidates[a] and candidates[b]:
                                agree[f"{a}/{b}/both"]+=1
                                if level_coords[candidates[a]]==level_coords[candidates[b]]:
                                    agree[f"{a}/{b}/same"]+=1
            receipt["methods"][m]={"checked_prefixes":checks,"event_counts_2025":dict(boxes),
                                   "candidates_available":dict(available),"candidate_agreement":dict(agree)}
    freeze(dest/"recibo_msg_d1.json",encode(receipt))
    freeze(dest/"MSG_EVENTOS_D1_PRIVADO.json",encode(history))
    return receipt,round(time.perf_counter()-start,2),db_path.stat().st_size


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bundle",type=Path)
    cli.add_argument("dest",type=Path)
    a=cli.parse_args()
    result,seconds,size=audit(a.bundle,a.dest)
    print(json.dumps({"receipt":result,"elapsed_seconds":seconds,"db_bytes":size},sort_keys=True,indent=2))

# Extensión D1 aislada: usa el diario y la geometría ya existentes.
def replay_five_development(manifest_path, output, *, compare_96h=False, audit_episodes=False):
    """Run the preregistered development cut only; no validation or holdout rows enter the engine."""
    import csv
    import gzip
    from datetime import datetime, timezone
    from math import log
    from statistics import median
    from fractal_estructural import run_frame
    from contrastar_msg_exploratorio_d1 import proof_gate, reciprocal_rows
    from proyectar_msg_v2 import LIFECYCLE, compare_bias_authority, project, render, structural_states
    from itertools import groupby
    symbols=("EURUSD","GBPUSD","USDJPY","AUDUSD","EURGBP")
    def epoch(y): return int(datetime(y,1,1,tzinfo=timezone.utc).timestamp())
    lower,split,stop=map(epoch,(2011,2012,2019))
    manifest_path=Path(manifest_path).resolve(strict=True)
    manifest=json.loads(manifest_path.read_bytes())
    output=Path(output).resolve()
    archive=manifest_path.parent.parent
    if not output.is_relative_to(manifest_path.parent) or manifest.get("entry_authorized") is not False:
        raise ValueError("Use the existing private OBSERVE_ONLY archive.")
    output.mkdir(exist_ok=True)
    results={}
    for symbol in symbols:
        meta=manifest["series"][symbol+"_D1"]
        file=(archive/meta["file"]).resolve(strict=True)
        if not file.is_relative_to(archive) or digest(file)!=meta["sha256"]:
            raise ValueError("Unverified source")
        rows=[]
        with gzip.open(file,"rt",newline="",encoding="utf-8") as f:
            for record in csv.DictReader(f):
                opened=int(record[O])
                if opened>=stop:
                    break
                if opened<lower:
                    continue
                closed=int(record[T]) if record[T] else None
                if closed is None or not opened<closed<stop:
                    continue
                rows.append({O:opened,T:closed,**{k:float(record[k]) for k in ("open","high","low","close")}})
        warm=[r for r in rows if r[T]<split]
        cuts=[r[T] for r in rows if r[T]>=split]
        if len(warm)<200 or not cuts or len({r[O] for r in rows})!=len(rows):
            raise ValueError("Insufficient independently bounded development data")
        scale=median(log(r["high"]/r["low"]) for r in warm)
        if not 0<scale<1:
            raise ValueError("Invalid warm-up scale")
        def c2_context(bars):
            with closing(sqlite3.connect(":memory:")) as db:
                db.executescript("CREATE TABLE nodes(id TEXT PRIMARY KEY,method TEXT,frame TEXT,kind TEXT,t INTEGER,data TEXT); CREATE TABLE edges(src TEXT,relation TEXT,dst TEXT);")
                def emit(ref,m,frame,kind,t,val,edges):
                    db.execute("INSERT INTO nodes VALUES (?,?,?,?,?,?)",(ref,m,frame,kind,t,encode(val).decode()))
                    db.executemany("INSERT INTO edges VALUES (?,?,?)",[(ref,rel,dst) for rel,dst in edges])
                run_frame(bars,86400,scale,"C2","D1",split,emit)
                return records(db,"D1")[1]
        base=c2_context(rows)
        mirror_rows=reciprocal_rows(rows)
        mirror_base=c2_context(mirror_rows)
        baselines={}; report={}; paired={}; panels={}
        for method in METHODS:
            prior=journal(rows,base,method,scale,symbol=symbol)
            candidate=journal(rows,base,method,scale,resume_evidence=proof_gate(rows),symbol=symbol)
            probes=[len(warm)+1,len(rows)//2,len(rows)-1,len(rows)]
            for n in sorted(set(probes)):
                sample=rows[:n]
                state=c2_context(sample)
                for name,full in (("baseline",prior),("new_evidence",candidate)):
                    partial=journal(sample,state,method,scale,
                        resume_evidence=proof_gate(sample) if name=="new_evidence" else None,symbol=symbol)
                    if partial!=[e for e in full if e["at"]<=sample[-1][T]]:
                        raise ValueError(f"Prefix mismatch {symbol}/{method}/{name}/{n}")
            validate(prior); validate(candidate)
            states,labels=structural_states(rows,method,scale)
            project(prior,[cuts[0],cuts[-1]],states,labels)
            selected=lambda events:Counter(f'{e["lane"]}:{e["kind"]}' for e in events if e["at"]>=split and e["kind"]!="CANDLE")
            report[method]={"baseline":dict(selected(prior)),"requires_new_evidence":dict(selected(candidate)),"prefixes_per_policy":len(set(probes))}
            def markers(events, invert=False):
                lookup={e["id"]:e for e in events}
                result=set()
                for e in events:
                    if e["at"]<split or e["kind"] not in LIFECYCLE|{"BOS","CHOCH"}:
                        continue
                    side=(e["payload"]["point"]["side"] if e["kind"] in LIFECYCLE
                          else lookup[e["references"]["target"]]["payload"]["side"])
                    if invert: side={"UP":"DOWN","DOWN":"UP"}[side]
                    result.add((e["at"],e["lane"],e["kind"],e["origin"],side,
                                e["payload"].get("scope"),e["payload"].get("validity")))
                return result
            def promotion_candidates(events):
                from itertools import groupby
                index={e["id"]:e for e in events}; previous_inner=None
                matches=0; external=0
                geom=lambda s:(s["origin"],s["side"],s["level"])
                for cut, group in groupby(events,key=lambda e:e["at"]):
                    start=previous_inner
                    for e in group:
                        if e["lane"]=="inner" and e["kind"] in LIFECYCLE:
                            previous_inner=e["payload"]
                        if cut<split or e["lane"]!="outer" or e["kind"]!="ACQUIRED":
                            continue
                        if index[e["references"]["evidence"]]["kind"]!="BOS":
                            raise ValueError("New external authority without BOS")
                        external+=1
                        if start and start["validity"]=="ACTIVE" and geom(start["point"])==geom(e["payload"]["point"]):
                            matches+=1
                return {"external_grants_after_bos":external,"same_previously_active_internal_level":matches}
            inverse=journal(mirror_rows,mirror_base,method,scale,symbol=symbol)
            a,b=markers(prior),markers(inverse,True)
            report[method]["baseline_reciprocal_symmetry"]={"original_events":len(a),"mirror_events":len(b),
                                                             "original_unmatched":len(a-b),"mirror_unmatched":len(b-a)}
            report[method]["baseline_promotion_candidates"]=promotion_candidates(prior)
            if compare_96h:
                shadow=journal(rows,base,method,scale,symbol=symbol,tolerate_96h=True)
                validate(shadow)
                states96,labels96=structural_states(rows,method,scale,tolerate_96h=True)
                significant={e["at"] for e in shadow if e["kind"]=="CALENDAR_EVIDENCE"}
                if any(e["kind"] in {"BOS","CHOCH"} and e["at"] in significant for e in shadow):
                    raise ValueError("Break asserted on discontinuous reopening candle")
                project(shadow,[cuts[0],cuts[-1]],states96,labels96)
                for n in sorted(set(probes)):
                    part=rows[:n]; verify=journal(part,c2_context(part),method,scale,symbol=symbol,tolerate_96h=True)
                    if verify!=[e for e in shadow if e["at"]<=part[-1][T]]:
                        raise ValueError("96h candidate prefix mismatch")
                mirror96=journal(mirror_rows,mirror_base,method,scale,symbol=symbol,tolerate_96h=True)
                c,d=markers(shadow),markers(mirror96,True)
                def authority_days(events):
                    groups={k:list(v) for k,v in groupby(events,key=lambda e:e["at"])}
                    current={}; totals=Counter()
                    for cut,es in groups.items():
                        for e in es:
                            if e["kind"] in LIFECYCLE:
                                current[e["lane"]]=e["payload"]["validity"]
                        if cut>=split:
                            for side in ("outer","inner"):
                                totals[side+":"+current.get(side,"ABSENT")]+=1
                    return dict(totals)
                report[method]["continuity_96h"]={
                    "events":dict(selected(shadow)), "candidate_bias":dict(Counter(states96["outer"][k] for k in cuts)),
                    "baseline_bias":dict(Counter(states["outer"][k] for k in cuts)),
                    "baseline_authority":authority_days(prior),"candidate_authority":authority_days(shadow),
                    "reopening_outcomes":dict(Counter(e["payload"]["decision"] for e in shadow
                        if e["kind"]=="CALENDAR_EVIDENCE" and e["at"]>=split)),
                    "significant_interruptions":sum(labels96[k]=="UNRESOLVED_GAP" for k in cuts),
                    "tolerated_interruptions":sum(labels96[k]==TOLERATED for k in cuts),
                    "causal_prefix_checks":len(set(probes)),"reopening_breaks":0,
                    "reciprocal_symmetry":{"events":len(c),"mirror_events":len(d),
                                           "original_unmatched":len(c-d),"mirror_unmatched":len(d-c)}}
                if audit_episodes:
                    audit=compare_bias_authority({"conservative":prior,"tolerated96":shadow},
                        {"conservative":states,"tolerated96":states96},rows,cuts)
                    paired[method]=audit
                    chosen={}
                    for ep in audit["episodes"]:
                        kind=ep["type"]
                        if kind not in chosen or ep["closes"]>chosen[kind]["closes"]:
                            chosen[kind]=ep
                    pick=sorted({e["first_cut"] for e in chosen.values()}|{e["last_cut"] for e in chosen.values()})
                    p0,_=project(prior,cuts,states,labels,split_bias=True)
                    p1,_=project(shadow,cuts,states96,labels96,split_bias=True)
                    counters={}
                    for key,projection,row_key in (("conservative",p0,"baseline"),("tolerated96",p1,"candidate")):
                        tally=Counter()
                        for row,frame in zip(audit["cuts"],projection,strict=True):
                            code=frame["dashboard"]["Evidencia del sesgo"]
                            if frame["cut"]!=row["cut"] or (code=="SUPPORTED_BY_OWN_GRAPH")!=row[row_key]["supported"]:
                                raise ValueError("Engine and projected accreditation disagree.")
                            tally[code]+=1
                        counters[key]=dict(tally)
                    panels[method]=project(shadow,pick,states96,labels96,split_bias=True)[0]
                    audit["layer_projection_parity"]=counters
                    report[method]["episode_audit"]={k:v for k,v in audit.items() if k not in ("episodes","cuts","reacquisitions_after_invalidation")}
                    report[method]["episode_audit"]["reacquisition_checks"]={k:len(v) for k,v in audit["reacquisitions_after_invalidation"].items()}
            baselines[method]=prior
        if audit_episodes:
            freeze(output/(symbol+"_EPISODIOS_ACREDITACION_PRIVADO.json"),encode(paired)+b"\n")
            freeze(output/(symbol+"_MSG_V2_CAPAS_PRIVADO.json"),encode({"schema":"MSG_V2","synthetic":False,"frames":panels}))
            freeze(output/"VISOR_MSG_V2.html",render())
        dest=output/(symbol+"_MSG_D1.sqlite3")
        persist(dest,baselines)
        results[symbol]={"source_sha256":meta["sha256"],"graph_sha256":digest(dest),"context_bars":len(warm),
                         "cuts":len(cuts),"first_cut":cuts[0],"last_cut":cuts[-1],"scale_context_only":scale,"methods":report}
        print(json.dumps({symbol:results[symbol]},sort_keys=True),flush=True)
    receipt={"mode":MODE,"entry_authorized":False,"applied_scope":"D1_DEVELOPMENT_ONLY","validation_opened":False,
             "holdout_opened":False,"manifest_sha256":digest(manifest_path),"symbols":results}
    freeze(output/("D1_DESARROLLO_5_PARES_CONTINUIDAD96.json" if compare_96h and not audit_episodes else "D1_ACREDITACION_5_PARES_AGREGADO.json" if audit_episodes else "D1_DESARROLLO_5_PARES_AUTORIDAD.json"),encode(receipt)+b"\n")
    return receipt
