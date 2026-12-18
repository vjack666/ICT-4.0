"""MSG V2 typed projection of private D1 archive. No reserved data or visual signal recomputation."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from auditar_linaje_sla_d1 import METHODS
from contrastar_fractales_sin_corredor_hsi import END, O, SPLIT, T, digest, encode, extract, freeze, lane, records
from grafo_estructural_msg import MODE, as_of, journal, persist
from visor_msg_d1 import VENDOR

SCHEMA="MSG_V2"
HERE=Path(__file__).resolve().parent
LIFECYCLE={"ACQUIRED","AUTHORITY_UNKNOWN","SUSPENDED","RESUMED","REPLACED","INVALIDATED"}
REFS={
    "confirmation_candle":("candle_event",{"CANDLE"}),
    "origin_candle_cut":("candle_timestamp",{"CANDLE"}),
    "close":("candle_event",{"CANDLE"}),
    "prior_calendar_candle":("candle_event",{"CANDLE"}),
    "start":("event",{"FRACTAL_CONFIRMED"}),
    "target":("event",{"FRACTAL_CONFIRMED"}),
    "level":("event",{"FRACTAL_CONFIRMED"}),
    "protection":("event",{"FRACTAL_CONFIRMED"}),
    "evidence":("event",{"BOS","CHOCH","CANDLE"}),
    "movement":("event",{"MOVEMENT"}),
    "parent":("parent_structure",{"BOS"}),
    "previous_allocation":("previous_authority_allocation",{"BOS"}),
}
LABEL={"CALENDAR_EVIDENCE":"Evidencia de calendario","CANDLE":"Vela","FRACTAL_CONFIRMED":"Fractal confirmado","BOS":"BOS","CHOCH":"CHoCH","MOVEMENT":"Movimiento",
       "ACQUIRED":"Autoridad adquirida","AUTHORITY_UNKNOWN":"Autoridad indeterminada","SUSPENDED":"Suspendido",
       "RESUMED":"Reanudado","REPLACED":"Reemplazado","INVALIDATED":"Invalidado"}


class Resolver:
    """One chronological, method-local registry. It never indexes the future."""
    def __init__(self):
        self.events={}
        self.candles={}
        self.pivots={}
        self.summary=Counter()

    def project(self,e):
        if e["id"] in self.events or not e["origin"]<=e["available_at"]==e["at"]:
            raise ValueError("Duplicate event or impossible availability")
        if self.events and self.last_cut>e["at"]:
            raise ValueError("Events out of order")
        self.last_cut=e["at"]
        refs=[(k,*REFS.get(k,("untyped",set())),v) for k,v in sorted(e["references"].items())]
        p=e["payload"]
        refs.extend(("hypothesis."+k,"structural_object",{"FRACTAL_CONFIRMED"},v)
                    for k,v in sorted(p.get("hypotheses",{}).items()))
        if e["kind"] in LIFECYCLE:
            refs.append(("lifecycle.point","structural_object",{"FRACTAL_CONFIRMED"},p["point"]["id"]))
            refs.append(("lifecycle.parent","parent_structure",{"BOS"},p["parent_id"]))
            refs.append(("lifecycle.suspended_at","candle_timestamp",{"CANDLE"},p["suspended_at"]))
        if e["kind"]=="MOVEMENT":
            refs.extend(("post_obstacle_confirmed_pivots","structural_object",{"FRACTAL_CONFIRMED"},x["id"])
                        for x in p["post_obstacle_confirmed_pivots"])
            refs.extend(("prior_wick_breach","candle_timestamp",{"CANDLE"},v) for v in p["interior_wick_breach_cuts"])
        edges=[]; unresolved=[]; unknown=[]
        for relation,ty,allowed,val in refs:
            base={"from":e["id"],"type":ty,"relation":relation,"value":val}
            if ty=="untyped":
                reason="RELATION_TYPE_NOT_REGISTERED"
            elif val is None:
                unknown.append({**base,"reason":"EXPLICIT_NULL"})
                self.summary[("null",ty,relation,"EXPLICIT_NULL")]+=1
                continue
            else:
                index=self.pivots if ty=="structural_object" else self.candles if ty=="candle_timestamp" else self.events
                target=index.get(val) if type(val) is (int if ty=="candle_timestamp" else str) else None
                if target is None:
                    reason="ABSENT_AT_CUTOFF" if type(val) is (int if ty=="candle_timestamp" else str) else "INVALID_VALUE_TYPE"
                elif target["kind"] not in allowed or (ty=="parent_structure" and target["lane"]!="outer"):
                    reason="WRONG_TARGET_KIND_OR_SCOPE"
                elif (ty in ("previous_authority_allocation","parent_structure") and
                      target["available_at"]>self.candles[e["at"]]["payload"][O]):
                    reason="ALLOCATION_NOT_KNOWN_AT_OPEN"
                else:
                    edges.append({**base,"to":target["id"],"target_object_id":target["object_id"]})
                    self.summary[("resolved",ty,relation,"OK")]+=1
                    continue
            unresolved.append({**base,"reason":reason})
            self.summary[("unresolved",ty,relation,reason)]+=1
        self.events[e["id"]]=e
        candle=None
        if e["kind"]=="CANDLE":
            if e["at"] in self.candles:
                raise ValueError("Ambiguous candle timestamp")
            self.candles[e["at"]]=e
            candle={"time":p[O],**{k:p[k] for k in ("open","high","low","close")}}
        elif e["kind"]=="FRACTAL_CONFIRMED":
            if e["object_id"] in self.pivots:
                raise ValueError("Ambiguous structural object")
            self.pivots[e["object_id"]]=e
        node={**{k:e[k] for k in ("id","kind","lane","origin","at","price","object_id","payload")},
              "label":LABEL[e["kind"]],"start_time":e["origin"],
              "end_time":self.candles[e["at"]]["payload"][O]}
        return node,edges,unresolved,unknown,candle


def structural_states(rows,method,scale,*,tolerate_96h=False):
    result={}
    for side in ("outer","inner"):
        ps,segments,labels=extract(rows,method,side=="inner",scale,tolerate_96h=tolerate_96h)
        result[side]={s["cut"]:s["bias"] for s in lane(rows,ps,segments,labels)}
    return result,labels


def dashboard(cut, states, labels, current, integrity):
    names={"BULLISH":"Alcista","BEARISH":"Bajista","TRANSITION":"En transición","UNKNOWN":"Indeterminado"}
    ob=states["outer"][cut]; ib=states["inner"][cut]
    active=lambda group: bool(current.get(group) and current[group]["payload"]["validity"]=="ACTIVE")
    def protect(group):
        node=current.get(group)
        states_es={"ACTIVE":"Activa","SUSPENDED":"Suspendida","UNKNOWN":"Indeterminada",
                   "REPLACED":"Reemplazada","INVALIDATED":"Invalidada"}
        return (f'{node["price"]:.5f} · {states_es[node["payload"]["validity"]]}' if node else "Sin protección")
    if ob=="TRANSITION" or ib=="TRANSITION":
        phase="Transición estructural"
    elif ob in ("BULLISH","BEARISH") and ib in ("BULLISH","BEARISH") and active("outer") and active("inner"):
        phase="Alineación" if ob==ib else "Retroceso compatible, no confirmado"
    else:
        phase="Sin evidencia suficiente"
    continuous=labels[cut]=="CONTINUOUS"
    return {"Sesgo externo":names.get(ob,ob)+(("" if active("outer") else " · no acreditado") if ob in ("BULLISH","BEARISH") else ""),
            "Momento interno (estructura)":names.get(ib,ib),"Fase de mercado":phase,
            "Protección externa":protect("outer"),"Protección interna":protect("inner"),
            "Autoridad estructural":"Candidata activa" if active("outer") or active("inner") else "Sin autoridad activa",
            "Evidencia disponible":"Cierre continuo" if continuous else "Interrupción tolerada; causa no verificada" if labels[cut]=="TOLERATED_INTERRUPTION_UNVERIFIED" else "Continuidad sin acreditar",
            "Incertidumbre":"Referencias sin resolver" if integrity else "Experimental; no certificada"}


def project(events,cuts,states,labels):
    index=0; resolver=Resolver(); frames=[]; current={}; integrity=0
    for cut in cuts:
        delta={k:[] for k in ("candles","nodes","edges","unresolved","unknown")}
        while index<len(events) and events[index]["at"]<=cut:
            node,edges,bad,null,candle=resolver.project(events[index])
            delta["nodes"].append(node); delta["edges"].extend(edges)
            delta["unresolved"].extend(bad); delta["unknown"].extend(null)
            integrity+=len(bad)
            if candle: delta["candles"].append(candle)
            if node["kind"] in LIFECYCLE: current[node["lane"]]=node
            index+=1
        frames.append({"cut":cut,"dashboard":dashboard(cut,states,labels,current,integrity),"delta":delta})
    return frames,resolver.summary


def persist_frames(path, frames):
    with closing(sqlite3.connect(path)) as cx, cx:
        cx.executescript("""
        CREATE TABLE IF NOT EXISTS frames(method TEXT, cut INTEGER, payload TEXT, PRIMARY KEY(method,cut));
        CREATE TRIGGER IF NOT EXISTS no_frame_update BEFORE UPDATE ON frames
          BEGIN SELECT RAISE(ABORT,'Immutable frame'); END;
        CREATE TRIGGER IF NOT EXISTS no_frame_delete BEFORE DELETE ON frames
          BEGIN SELECT RAISE(ABORT,'Immutable frame'); END;
        CREATE TRIGGER IF NOT EXISTS no_frame_replace BEFORE INSERT ON frames
          WHEN EXISTS(SELECT 1 FROM frames WHERE method=NEW.method AND cut=NEW.cut)
          BEGIN SELECT RAISE(ABORT,'Immutable frame'); END;
        """)
        for m in METHODS:
            for f in frames[m]:
                data=encode(f).decode("utf-8")
                prior=cx.execute("SELECT payload FROM frames WHERE method=? AND cut=?",(m,f["cut"])).fetchone()
                if prior is None: cx.execute("INSERT INTO frames VALUES(?,?,?)",(m,f["cut"],data))
                elif prior[0]!=data: raise ValueError("Existing frame differs")


def reconstruct(cx,method,cut):
    return [json.loads(v) for v, in cx.execute(
        "SELECT payload FROM frames WHERE method=? AND cut<=? ORDER BY cut",(method,cut))]


def audit(bundle,dest,archive):
    if dest.resolve()==archive.resolve() or dest.resolve() in archive.resolve().parents:
        raise ValueError("Keep the private complete archive outside the replay delivery directory")
    db=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    if seal["entry_authorized"] is not False or digest(db)!=seal["sqlite_sha256"]:
        raise ValueError("Not sealed observation-only evidence")
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        rows,snaps=records(cx,"D1")
    ix=[i for i,b in enumerate(rows) if SPLIT<=b[T]<END]
    if len(ix)!=259 or any(b[T]>=END for b in rows):
        raise ValueError("Unexpected development period")
    cuts=[rows[i][T] for i in ix]
    scale=seal["scales"]["D1"]
    historical={m:journal(rows,snaps,m,scale) for m in METHODS}
    archive.mkdir(parents=True,exist_ok=True); dest.mkdir(parents=True,exist_ok=True)
    archive_db=archive/"MSG_V2_HISTORIA_COMPLETA_PRIVADA.sqlite3"
    persist(archive_db,historical)
    receipt={"schema":SCHEMA,"mode":MODE,"entry_authorized":False,"holdout_opened":False,
             "source_sha256":seal["sqlite_sha256"],"methods":{}}
    packet={"schema":SCHEMA,"synthetic":False,"frames":{}}
    with closing(sqlite3.connect(archive_db.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        for m in METHODS:
            states,labels=structural_states(rows,m,scale)
            history=as_of(cx,m,cuts[-1])
            projected,tally=project(history,cuts,states,labels)
            packet["frames"][m]=projected
            checks=0
            for n,i in enumerate(ix):
                prefix=rows[:i+1]
                states_prefix,labels_prefix=structural_states(prefix,m,scale)
                check,_=project(journal(prefix,snaps,m,scale),[cuts[n]],states_prefix,labels_prefix)
                expected=projected[n]
                if (check[0]["dashboard"]!=expected["dashboard"] or
                    any(check[0]["delta"][k]!=[v for f in projected[:n+1] for v in f["delta"][k]]
                        for k in expected["delta"])):
                    raise ValueError(f"Causal prefix differs: {m} index {n}, dashboard={check[0]['dashboard']==expected['dashboard']}, fields={[k for k in expected['delta'] if check[0]['delta'][k]!=[v for f in projected[:n+1] for v in f['delta'][k]]]}")
                checks+=1
            lifecycle_counts=Counter(e["kind"]+"/"+e["payload"]["reason"] for e in history
                                      if e["kind"] in LIFECYCLE and e["at"]>=SPLIT)
            receipt["methods"][m]={"records":len(history),"verified_independent_prefixes":checks,
                "relation_counts":[{"status":s,"type":ty,"relation":rel,"reason":why,"count":v}
                                   for (s,ty,rel,why),v in sorted(tally.items())],
                "lifecycle_2025":dict(lifecycle_counts)}
    frame_db=archive/"MSG_V2_PROYECCIONES_PRIVADAS.sqlite3"
    persist_frames(frame_db,packet["frames"])
    with closing(sqlite3.connect(frame_db.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        for m in METHODS:
            for n,cut in enumerate(cuts):
                if reconstruct(cx,m,cut)!=packet["frames"][m][:n+1]:
                    raise ValueError("Restart reconstruction differs")
            receipt["methods"][m]["restart_checks"]=len(cuts)
    data=encode(packet)
    receipt["replay_sha256"]=sha256(data).hexdigest()
    freeze(dest/"MSG_V2_REPLAY_D1_PRIVADO.json",data)
    freeze(dest/"MSG_V2_INTEGRIDAD_AGREGADA.json",encode(receipt))
    return receipt


def demo():
    frames={}
    for m in METHODS:
        start=1735689600
        pts=[(1.1,1.12,1.09,1.11),(1.11,1.13,1.10,1.12),(1.12,1.125,1.105,1.115),
             (1.115,1.144,1.114,1.14),(1.14,1.141,1.075,1.08)]
        ee=[]; states={g:{} for g in ("outer","inner")}; labels={}
        def ev(kind,lane,cut,obj,orig,price,refs,payload):
            e={"id":m+"-"+obj+"-"+kind,"kind":kind,"lane":lane,"at":cut,"available_at":cut,
               "origin":orig,"price":price,"object_id":obj,"references":refs,"payload":payload}
            ee.append(e);return e["id"]
        cuts=[]
        for i,(op,hi,lo,cl) in enumerate(pts):
            origin=start+i*86400; cut=origin+86400; cuts.append(cut)
            labels[cut]="CONTINUOUS"; states["outer"][cut]="BULLISH" if i==3 else "TRANSITION" if i==4 else "UNKNOWN"
            states["inner"][cut]="UNKNOWN"
            c=ev("CANDLE","data",cut,str(i),origin,cl,{},dict(open=op,high=hi,low=lo,close=cl,**{O:origin}))
            if i==2:
                h=ev("FRACTAL_CONFIRMED","outer",cut,"high",start+86400,1.13,
                     {"confirmation_candle":c,"origin_candle_cut":cuts[1]},{"side":"UP"})
                l=ev("FRACTAL_CONFIRMED","outer",cut,"low",start,1.09,
                     {"confirmation_candle":c,"origin_candle_cut":cuts[0]},{"side":"DOWN"})
                il=ev("FRACTAL_CONFIRMED","inner",cut,"inner-low",start+86400,1.105,
                      {"confirmation_candle":c,"origin_candle_cut":cuts[1]},{"side":"DOWN"})
            if i==3:
                mov=ev("MOVEMENT","outer",cut,"move",start,1.09,{"start":l,"target":h,"close":c},
                       {"post_obstacle_confirmed_pivots":[],"interior_wick_breach_cuts":[]})
                bos=ev("BOS","outer",cut,"bos",start+86400,1.13,
                       {"movement":mov,"close":c,"target":h,"protection":l,"parent":None},{"scope":"EXTERNAL_CANDIDATE"})
                ev("ACQUIRED","outer",cut,"low",start,1.09,{"level":l,"evidence":bos,"parent":None},
                   {"validity":"ACTIVE","point":{"id":"low"},"parent_id":None,"suspended_at":None,
                    "reason":"Demostración sintética"})
                ev("AUTHORITY_UNKNOWN","inner",cut,"inner-low",start+86400,1.105,{"level":il,"evidence":bos,"parent":None},
                   {"validity":"UNKNOWN","point":{"id":"inner-low"},"parent_id":None,"suspended_at":None,
                    "reason":"Sin prueba de anidamiento"})
            if i==4:
                ch=ev("CHOCH","outer",cut,"choch",start,1.09,{"close":c,"target":l,"protection":l,"parent":None},
                      {"scope":"EXTERNAL_CANDIDATE","reason":"Cruce sintético"})
                ev("INVALIDATED","outer",cut,"low",start,1.09,{"level":l,"evidence":ch,"parent":None},
                   {"validity":"INVALIDATED","point":{"id":"low"},"parent_id":None,"suspended_at":None,
                    "reason":"Fin sintético, no señal"})
        frames[m],_=project(ee,cuts,states,labels)
    return {"schema":SCHEMA,"synthetic":True,"frames":frames}


def render():
    template=(HERE/"MSG_V2"/"visor.html").read_text(encoding="utf8")
    if template.count("__VENDOR__")!=1: raise ValueError("Unexpected viewer template")
    return template.replace("__VENDOR__",VENDOR.read_text(encoding="utf8").replace("</script","<\\/script")).encode("utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("audit")
    for name in ("bundle","delivery","archive"): a.add_argument(name,type=Path)
    sub.add_parser("viewer").add_argument("output",type=Path)
    sub.add_parser("demo").add_argument("output",type=Path)
    args=p.parse_args()
    if args.cmd=="audit": print(json.dumps(audit(args.bundle,args.delivery,args.archive),indent=2))
    elif args.cmd=="viewer": freeze(args.output,render())
    else: freeze(args.output,encode(demo()))
