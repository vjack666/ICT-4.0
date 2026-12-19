"""MSG V2 typed projection of private D1 archive. No reserved data or visual signal recomputation."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
import re
from pathlib import Path
import sqlite3

from auditar_linaje_sla_d1 import METHODS
from contrastar_fractales_sin_corredor_hsi import END, O, SPLIT, T, digest, encode, extract, freeze, lane, records
from grafo_estructural_msg import MODE, as_of, journal, persist
from visor_msg_d1 import VENDOR

SCHEMA="MSG_V2"
HERE=Path(__file__).resolve().parent
LIFECYCLE={"ACQUIRED","AUTHORITY_UNKNOWN","SUSPENDED","RESUMED","REPLACED","INVALIDATED"}
H4_AT_OPEN={"h4_leg","h4_target","h4_reference_protection","h4_previous_protection","h4_new_protection","h4_previous_authority"}
REFS={
    "h4_crossing_candle":("candle_event",{"CANDLE"}),
    "h4_target":("event",{"FRACTAL_CONFIRMED"}),
    "h4_reference_protection":("event",{"FRACTAL_CONFIRMED"}),
    "h4_previous_protection":("event",{"FRACTAL_CONFIRMED"}),
    "h4_new_protection":("event",{"FRACTAL_CONFIRMED"}),
    "h4_previous_authority":("event",{"H4_AUTHORITY"}),
    "h4_state_candle":("candle_event",{"CANDLE"}),
    "h4_state_outer":("event",{"H4_AUTHORITY"}),
    "h4_state_inner":("event",{"H4_AUTHORITY"}),
    "h4_state_motion":("event",{"BOS","H4_AUTHORITY","HIERARCHY_LEG"}),
    "h4_state_previous":("event",{"H4_READING"}),
    "h4_state_cause":("event",{"H4_AUTHORITY","HIERARCHY_PHASE"}),
    "h4_zone_candle":("candle_event",{"CANDLE"}),
    "h4_zone_first":("candle_event",{"CANDLE"}),
    "h4_zone_middle":("candle_event",{"CANDLE"}),
    "h4_zone_previous":("event",{"H4_FVG"}),
    "h4_zone_bos":("event",{"BOS"}),
    "h4_zone_leg":("event",{"HIERARCHY_LEG"}),
    "h4_zone_start":("event",{"FRACTAL_CONFIRMED"}),
    "h4_zone_end":("event",{"FRACTAL_CONFIRMED"}),
    "h4_d1_candle":("candle_event",{"CANDLE"}),
    "h4_d1_reading":("event",{"H4_READING"}),
    "h4_leg":("event",{"HIERARCHY_LEG"}),
    "h4_structural_cause":("event",{"BOS","CHOCH"}),
    "hierarchy_candle":("candle_event",{"CANDLE"}),
    "hierarchy_start":("event",{"FRACTAL_CONFIRMED"}),
    "hierarchy_end":("event",{"FRACTAL_CONFIRMED"}),
    "hierarchy_parent":("event",{"HIERARCHY_LEG"}),
    "hierarchy_proposed_parent":("event",{"HIERARCHY_LEG"}),
    "hierarchy_transition":("event",{"HIERARCHY_LEG"}),
    "hierarchy_witness":("event",{"HIERARCHY_PHASE"}),
    "candidate_origin":("candle_event",{"CANDLE"}),
    "candidate_evidence":("candle_event",{"CANDLE"}),
    "candidate_prior":("event",{"FRACTAL_CANDIDATE"}),
    "candidate_replaces":("event",{"FRACTAL_DISCARDED"}),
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
LABEL={"H4_D1_CONTEXT":"Contexto superior provisional","H4_FVG":"Zona FVG H4","H4_READING":"Lectura estructural H4","H4_AUTHORITY":"Autoridad H4","H4_INTERACTION":"Interacción H4","HIERARCHY_LEG":"Relación fractal","HIERARCHY_PHASE":"Fase geométrica","FRACTAL_CANDIDATE":"Fractal candidato","FRACTAL_DISCARDED":"Candidato descartado","CALENDAR_EVIDENCE":"Evidencia de calendario","CANDLE":"Vela","FRACTAL_CONFIRMED":"Fractal confirmado","BOS":"BOS","CHOCH":"CHoCH","MOVEMENT":"Movimiento",
       "ACQUIRED":"Autoridad adquirida","AUTHORITY_UNKNOWN":"Autoridad indeterminada","SUSPENDED":"Suspendido",
       "RESUMED":"Reanudado","REPLACED":"Reemplazado","INVALIDATED":"Invalidado"}


def valid_d1_source(source,symbol):
    return (isinstance(source,dict) and source.get("method")=="C2" and source.get("symbol")==symbol and
            isinstance(source.get("source_sha256"),str) and re.fullmatch("[0-9a-f]{64}",source["source_sha256"]) is not None)


def d1_ref_cut(ref,kind):
    if not isinstance(ref,str):return None
    pieces=ref.split(":")
    if len(pieces)!=5 or pieces[:3]!=["C2","D1",kind] or not pieces[3].isdigit():return None
    return int(pieces[3])


def valid_d1_snapshot(state,cut):
    if state is None:return True
    if (not isinstance(state,dict) or type(state.get("known_at")) is not int or state["known_at"]>cut or
        d1_ref_cut(state.get("id"),"BIAS")!=state["known_at"] or
        state.get("bias") not in ("UNKNOWN","NEUTRAL","TRANSITION","BULLISH","BEARISH")):return False
    for key,kind in (("established_structure","BOS"),("protection","EXTREME"),("external_target","EXTREME")):
        n=state.get(key)
        if n is not None and (not isinstance(n,dict) or type(n.get("known")) is not int or
                               type(n.get("origin",n["known"])) is not int or
                               not n.get("origin",n["known"])<=n["known"]<=state["known_at"] or
                               d1_ref_cut(n.get("id"),kind)!=n["known"]):return False
    choch=state.get("last_choch")
    known=d1_ref_cut(choch,"CHoCH")
    return choch is None or (known is not None and known<=state["known_at"])


def d1_h4_relation(d1,h4):
    if d1 is None:return "MISSING_D1"
    values=("BULLISH","BEARISH")
    if d1 not in values:return "INDETERMINATE_D1"
    if h4 not in values:return "INDETERMINATE_H4"
    return "ALIGNED" if d1==h4 else "OPPOSED"


class Resolver:
    """One chronological, method-local registry. It never indexes the future."""
    def __init__(self):
        self.events={}
        self.candles={}
        self.pivots={}
        self.summary=Counter()
        self.h4_authority={}
        self.h4_remembered={}
        self.h4_previous_reading=None
        self.d1_source=None
        self.d1_snapshots={}
        self.d1_latest_cut=None

    def _hierarchy_reference_error(self,e,relation,target):
        batch=e["kind"]=="HIERARCHY_LEG" and e["payload"].get("batch_size",0)>1
        if batch and relation=="hierarchy_start" and target["available_at"]>=e["at"]:
            return "HIERARCHY_BATCH_START_NOT_PREKNOWN"
        if batch and relation=="hierarchy_end" and (target["available_at"]!=e["at"] or
                target["origin"]!=e["origin"] or target["object_id"]!=e["object_id"]):
            return "HIERARCHY_BATCH_END_NOT_OWN_PIVOT"
        if relation not in ("hierarchy_parent","hierarchy_proposed_parent","hierarchy_witness"):
            return None
        open_at=self.candles[e["at"]]["payload"][O]
        if e["kind"]=="HIERARCHY_LEG":
            start=self.events.get(e["references"].get("hierarchy_start"))
            end=self.events.get(e["references"].get("hierarchy_end"))
            if (not start or not end or start["kind"]!="FRACTAL_CONFIRMED" or
                end["kind"]!="FRACTAL_CONFIRMED" or start["origin"]>=end["origin"] or
                end["origin"]!=e["origin"] or end["object_id"]!=e["object_id"]):
                return "HIERARCHY_LEG_MISMATCHED_PIVOTS"
            if relation in {"hierarchy_parent","hierarchy_proposed_parent"} and target["available_at"]>start["origin"]:
                return "HIERARCHY_PARENT_NOT_KNOWN_AT_LEG_ORIGIN"
            if relation=="hierarchy_witness":
                witness=target["payload"]
                if (witness.get("classification")!="EXPANSION" or
                    type(witness.get("observed_open")) is not int or
                    witness["observed_open"]>end["origin"] or
                    target["references"].get("hierarchy_parent")!=(e["references"].get("hierarchy_parent")
                                                             or e["references"].get("hierarchy_proposed_parent"))):
                    return "HIERARCHY_INVALID_EXPANSION_WITNESS"
        if target["available_at"]>open_at or target["available_at"]>=e["at"]:
            return "HIERARCHY_NOT_KNOWN_AT_OPEN"
        return None

    def _h4_reading_errors(self,e):
        refs=e["references"]; p=e["payload"]; errors=[]
        def record(relation,reason):
            errors.append({"from":e["id"],"type":"event","relation":relation,
                           "value":refs.get(relation),"reason":reason})
        if refs.get("h4_state_candle")!=self.candles[e["at"]]["id"]:
            record("h4_state_candle","H4_READING_MISSING_OWN_CANDLE")
        if refs.get("h4_state_previous")!=self.h4_previous_reading:
            record("h4_state_previous","H4_READING_NOT_LINKED_TO_LATEST_PRIOR")
        for lane in ("outer","inner"):
            relation="h4_state_"+lane
            event=self.h4_authority.get(lane); eid=event["id"] if event else None
            got=refs.get(relation)
            if got!=eid:
                # A wrong lane or a future event is already rejected by typed resolution.
                if got is None or (type(got) is str and self.events.get(got,{}).get("lane")==lane):
                    record(relation,"H4_READING_STALE_OR_UNLINKED_AUTHORITY")
                continue
            event_refs=event["references"] if event else {}
            status=event["payload"]["validity"] if event else "UNKNOWN"
            def level(label):
                point=self.events.get(event_refs.get(label))
                return (None if point is None else {"id":point["id"],"object_id":point["object_id"],
                        "price":point["price"],"side":point["payload"]["side"],"known_at":point["available_at"]})
            expected={"authority":eid,"status":status,"protection":level("h4_new_protection"),
                      "previous_protection":level("h4_previous_protection"),
                      "remembered":self.h4_remembered.get(lane,"UNKNOWN"),
                      "target":level("h4_target") if status=="ACTIVE" else None,
                      "direction":self.h4_remembered[lane] if status=="ACTIVE" else
                      "TRANSITION" if status=="INVALIDATED" else "UNKNOWN"}
            if p.get(lane)!=expected or (lane=="outer" and p.get("bias")!=expected["direction"]):
                record(relation,"H4_READING_DISAGREES_WITH_AUTHORITY")
        a,b=self.h4_authority.get("outer"),self.h4_authority.get("inner")
        conflict=bool(a and b and a["payload"]["validity"]==b["payload"]["validity"]=="ACTIVE" and
                      a["payload"]["direction"]!=b["payload"]["direction"])
        if (p.get("momentum") not in ("BULLISH","BEARISH","NEUTRAL","UNKNOWN") or
            p.get("classification") not in ("EXPANSION","RETRACEMENT","ALIGNED_INTERNAL","CONFLICT","TRANSITION",
                                            "UNRESOLVED","NEUTRAL","PROTECTED_UNRESOLVED","INTERNAL_ONLY") or
            p.get("conflict") is not conflict or not isinstance(p.get("reason"),str) or not p["reason"]):
            record("h4_state_motion","H4_READING_INVALID_MOMENTUM_PHASE_OR_CONFLICT")
        if p.get("entry_authorized") is not False:
            record("h4_state_candle","H4_READING_MUST_BE_OBSERVE_ONLY")
        return errors

    def _h4_zone_error(self,e):
        r=e["references"]; p=e["payload"]
        def find(k):
            key=r.get(k)
            return self.events.get(key) if type(key) is str else None
        prior=find("h4_zone_previous")
        first,middle,candle=(find("h4_zone_"+k) for k in ("first","middle","candle"))
        if candle is None or candle["at"]!=e["at"]:
            return "H4_ZONE_MISSING_OWN_CANDLE"
        anchors=("geometry","direction","low","high","birth_at","birth_open","scope")
        if prior:
            q=prior["payload"]
            if any(q.get(k)!=p.get(k) for k in anchors) or q.get("classification")=="INVALIDATED":
                return "H4_ZONE_CHANGED_IMMUTABLE_GEOMETRY"
        elif not first or not middle or p.get("birth_at")!=e["at"] or p.get("classification")!="ACTIVE":
            return "H4_ZONE_BIRTH_INCOMPLETE"
        else:
            side=p.get("direction")
            a,c=first["payload"],candle["payload"]
            bounds=(a["high"],c["low"]) if side=="BULLISH" else (c["high"],a["low"])
            if (side not in {"BULLISH","BEARISH"} or (p.get("low"),p.get("high"))!=bounds or
                bounds[0]>=bounds[1] or p.get("birth_open")!=candle["origin"]):
                return "H4_ZONE_GEOMETRY_MISMATCH"
            bos,leg,start,end=(find("h4_zone_"+k) for k in ("bos","leg","start","end"))
            if p.get("scope")=="UNKNOWN":
                if any(r.get("h4_zone_"+k) is not None for k in ("bos","leg","start","end")) or e["lane"]!="data":
                    return "H4_ZONE_UNPROVEN_SCOPE"
            elif not (bos and leg and start and end and bos["at"]==e["at"] and
                      bos["lane"]==e["lane"] and bos["payload"].get("scope")==p.get("scope") and
                      bos["references"].get("h4_leg")==leg["id"] and
                      leg["references"].get("hierarchy_start")==start["id"] and
                      leg["references"].get("hierarchy_end")==end["id"] and
                      end["payload"].get("side")==("UP" if side=="BULLISH" else "DOWN")):
                return "H4_ZONE_UNPROVEN_SCOPE"
        if (p.get("entry_authorized") is not False or
            p.get("poi_candidate") is not (p.get("scope")!="UNKNOWN" and
                                          p.get("classification") in {"ACTIVE","TOUCHED","HALF"})):
            return "H4_ZONE_WRONG_POI_STATUS"
        return None

    def project(self,e):
        if e["id"] in self.events or not e["origin"]<=e["available_at"]==e["at"]:
            raise ValueError("Duplicate event or impossible availability")
        if self.events and self.last_cut>e["at"]:
            raise ValueError("Events out of order")
        self.last_cut=e["at"]
        refs=[(k,*REFS.get("h4_state_cause" if k.startswith("h4_state_cause.") else k,("untyped",set())),v) for k,v in sorted(e["references"].items())]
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
                elif relation in {"h4_state_outer","h4_state_inner"} and target["lane"]!=relation.rsplit("_",1)[-1]:
                    reason="H4_WRONG_STATE_SCOPE"
                elif relation.startswith("h4_state_cause.") and target["at"]!=e["at"]:
                    reason="H4_STATE_CAUSE_WRONG_CUT"
                elif relation=="h4_d1_reading" and target["id"]!=self.h4_previous_reading:
                    reason="H4_D1_CONTEXT_WRONG_READING"
                elif relation=="h4_zone_previous" and (target["object_id"]!=e["object_id"] or target["at"]>=e["at"]):
                    reason="H4_ZONE_WRONG_PREVIOUS"
                elif relation in {"h4_zone_first","h4_zone_middle"} and (
                    target["origin"]!=e["origin"]-(28800 if relation.endswith("first") else 14400)
                    or target["at"]>e["origin"]):
                    reason="H4_ZONE_WRONG_BIRTH_CANDLE"
                elif relation=="h4_state_previous" and target["at"]>=e["at"]:
                    reason="H4_PREVIOUS_READING_NOT_EARLIER"
                elif relation in {"h4_crossing_candle","h4_state_candle","h4_zone_candle","h4_zone_bos","h4_d1_candle"} and target["at"]!=e["at"]:
                    reason="H4_WRONG_CROSSING_CANDLE"
                elif relation in H4_AT_OPEN and target["available_at"]>self.candles[e["at"]]["payload"][O]:
                    reason="H4_REFERENCE_NOT_KNOWN_AT_OPEN"
                elif relation=="h4_previous_authority" and (
                    target["lane"]!=e["lane"] or target["payload"].get("validity")!="ACTIVE"):
                    reason="H4_WRONG_PREVIOUS_AUTHORITY"
                elif relation=="h4_structural_cause" and (target["at"]!=e["at"] or target["lane"]!=e["lane"]):
                    reason="H4_WRONG_CAUSAL_EVENT"
                elif (hierarchy_error:=self._hierarchy_reference_error(e,relation,target)):
                    reason=hierarchy_error
                elif relation=="candidate_prior" and (
                      target["object_id"]!=e["object_id"] or target["available_at"]>=e["at"]):
                    reason="INVALID_FRACTAL_TRANSITION"
                elif relation=="candidate_replaces" and (
                      target["object_id"]==e["object_id"] or target["available_at"]!=e["at"] or
                      target["payload"].get("side")!=p.get("side")):
                    reason="INVALID_FRACTAL_REPLACEMENT"
                elif (ty in ("previous_authority_allocation","parent_structure") and
                      target["available_at"]>self.candles[e["at"]]["payload"][O]):
                    reason="ALLOCATION_NOT_KNOWN_AT_OPEN"
                else:
                    edges.append({**base,"to":target["id"],"target_object_id":target["object_id"]})
                    self.summary[("resolved",ty,relation,"OK")]+=1
                    continue
            unresolved.append({**base,"reason":reason})
            self.summary[("unresolved",ty,relation,reason)]+=1
        if e["kind"]=="H4_AUTHORITY":
            self.h4_authority[e["lane"]]=e
            if p["validity"]=="ACTIVE": self.h4_remembered[e["lane"]]={"UP":"BULLISH","DOWN":"BEARISH"}[p["direction"]]
        if e["kind"]=="H4_READING":
            additional=self._h4_reading_errors(e)
            for bad in additional: self.summary[("unresolved",bad["type"],bad["relation"],bad["reason"])]+=1
            unresolved.extend(additional)
            rejected={x["relation"] for x in additional}
            edges=[x for x in edges if x["relation"] not in rejected]
            if not unresolved: self.h4_previous_reading=e["id"]
        if e["kind"]=="H4_FVG" and (issue:=self._h4_zone_error(e)):
            unresolved.append({"from":e["id"],"type":"event","relation":"h4_zone_candle",
                               "value":e["references"].get("h4_zone_candle"),"reason":issue})
            self.summary[("unresolved","event","h4_zone_candle",issue)]+=1
        if e["kind"]=="H4_D1_CONTEXT":
            a,b=p.get("at_open"),p.get("at_close"); source=p.get("source")
            previous=self.events.get(self.h4_previous_reading)
            current=self.candles[e["at"]]
            acceptable=(valid_d1_source(source,current["id"].split(":")[0]) and
                (self.d1_source is None or source==self.d1_source) and
                valid_d1_snapshot(a,e["origin"]) and valid_d1_snapshot(b,e["at"]) and
                not (a is not None and (b is None or a["known_at"]>b["known_at"])) and
                (b is None or b["known_at"]>e["origin"] or a==b) and
                (self.d1_latest_cut is None or self.d1_latest_cut>e["origin"] or
                 (a is not None and a["known_at"]>=self.d1_latest_cut)) and
                all(x is None or self.d1_snapshots.get(x["id"],x)==x for x in (a,b)) and
                e["references"].get("h4_d1_candle")==current["id"] and previous is not None and
                e["references"].get("h4_d1_reading")==previous["id"] and
                p.get("classification")==d1_h4_relation(b["bias"] if b else None,previous["payload"]["bias"]) and
                p.get("entry_authorized") is False and p.get("validation")=="PROVISIONAL")
            if acceptable:
                from copy import deepcopy
                self.d1_source=source.copy()
                for x in (a,b):
                    if x is not None:
                        self.d1_snapshots.setdefault(x["id"],deepcopy(x))
                        self.d1_latest_cut=max(self.d1_latest_cut or x["known_at"],x["known_at"])
            else:
                unresolved.append({"from":e["id"],"type":"event","relation":"h4_d1_reading",
                    "value":e["references"].get("h4_d1_reading"),"reason":"H4_D1_CONTEXT_INADMISSIBLE"})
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


def accredited_direction(remembered, authority, close, *, qualifying_bos):
    """A remembered direction cannot output an accredited bias by itself."""
    if remembered not in {"BULLISH","BEARISH"}:
        return "UNKNOWN","NO_REMEMBERED_DIRECTION"
    if not authority:
        return "UNKNOWN","NO_PROTECTION"
    status=authority["payload"]["validity"]
    if status!="ACTIVE":
        return "UNKNOWN",status
    if not qualifying_bos:
        return "UNKNOWN","NO_CAUSAL_BOS"
    p=authority["payload"]["point"]; direction="BULLISH" if p["side"]=="DOWN" else "BEARISH"
    if remembered!=direction:
        return "UNKNOWN","DIRECTION_CONFLICT"
    if close is None or (close<p["level"] if direction=="BULLISH" else close>p["level"]):
        return "UNKNOWN","PROTECTION_NOT_RESPECTED"
    return direction,"SUPPORTED_BY_OWN_GRAPH"


def project(events,cuts,states,labels,*,split_bias=False):
    index=0; resolver=Resolver(); frames=[]; current={}; integrity=0; last_inner=None
    for cut in cuts:
        delta={k:[] for k in ("candles","nodes","edges","unresolved","unknown")}
        while index<len(events) and events[index]["at"]<=cut:
            node,edges,bad,null,candle=resolver.project(events[index])
            delta["nodes"].append(node); delta["edges"].extend(edges)
            delta["unresolved"].extend(bad); delta["unknown"].extend(null)
            integrity+=len(bad)
            if candle: delta["candles"].append(candle)
            if node["kind"] in LIFECYCLE: current[node["lane"]]=node
            if split_bias and node["lane"]=="inner" and node["kind"] in {"BOS","CHOCH"}:
                point=resolver.events.get(events[index]["references"]["target"])
                if point:
                    last_inner={"event":node["kind"],"direction":point["payload"]["side"],"cut":node["at"]}
            index+=1
        view=dashboard(cut,states,labels,current,integrity)
        if split_bias:
            candle_at_cut=resolver.candles[cut]["payload"]
            node=current.get("outer")
            signal=(resolver.events.get(resolver.events[node["id"]]["references"].get("evidence")) if node else None)
            bos=bool(signal and signal["kind"]=="BOS" and signal["lane"]=="outer" and
                     signal["at"]<=cut and signal["payload"]["scope"]=="EXTERNAL_CANDIDATE" and
                     signal["references"]["protection"] in resolver.events and
                     resolver.events[signal["references"]["protection"]]["object_id"]==node["object_id"])
            remembered=states["outer"][cut]
            bias,reason=accredited_direction(remembered,node,candle_at_cut["close"],qualifying_bos=bos)
            view.pop("Sesgo externo")
            view.pop("Momento interno (estructura)")
            translated={"BULLISH":"Alcista","BEARISH":"Bajista","TRANSITION":"En transición","UNKNOWN":"Indeterminado"}
            view={"Dirección externa recordada":translated.get(remembered,remembered),
                  "Sesgo acreditado por el grafo (laboratorio)":translated[bias],"Evidencia del sesgo":reason,
                  "Estructura interna":translated.get(states["inner"][cut],states["inner"][cut]),
                  "Último impulso interno observado":("Sin BOS/CHoCH interno observado" if not last_inner else
                      f'{last_inner["event"]} {"alcista" if last_inner["direction"]=="UP" else "bajista"}; no implica vigencia'),
                  **view}
            if bias=="UNKNOWN" and view["Fase de mercado"] not in ("Transición estructural","Sin evidencia suficiente"):
                view["Fase de mercado"]="Sin evidencia suficiente"
        frames.append({"cut":cut,"dashboard":view,"delta":delta})
    return frames,resolver.summary


def compare_bias_authority(histories, lane_states, bars, cuts):
    """Pair observed cuts, trace graph grants, and retain contiguous episodes."""
    from collections import defaultdict
    directional={"BULLISH","BEARISH"}
    keys=("conservative","tolerated96")
    def state_for(events,states):
        from grafo_estructural_msg import validate
        validate(events)
        registry={}; current={}; grants={}; snapshots={}
        index=0; invalidations={}; regrants=[]; reversals=set(); pending_reversal=None
        for bar in bars:
            cut=bar[T]; this=[]
            while index<len(events) and events[index]["at"]<=cut:
                e=events[index]; index+=1; this.append(e); registry[e["id"]]=e
                if e["kind"] not in LIFECYCLE:
                    continue
                side=e["lane"]; pt=e["payload"]["point"]; px=(pt["origin"],pt["side"],pt["level"])
                direction="BULLISH" if pt["side"]=="DOWN" else "BEARISH"
                if e["kind"]=="INVALIDATED":
                    invalidations[side,px]=e
                    if side=="outer":
                        pending_reversal=(direction,e["at"])
                        reversals.clear()
                if e["kind"] in {"ACQUIRED","RESUMED"}:
                    evidence=registry[e["references"]["evidence"]]
                    if evidence["kind"]!="BOS" or evidence["at"]!=e["at"]:
                        raise ValueError("Active authority without new qualifying BOS")
                    target=registry[evidence["references"]["target"]]
                    level=registry[evidence["references"]["protection"]]
                    if max(target["at"],level["at"])>bar[O]:
                        raise ValueError("BOS relied on unconfirmed geometry")
                    earlier=invalidations.get((side,px))
                    if earlier and earlier["at"]<cut:
                        regrants.append({"prior":earlier["id"],"grant":e["id"],"at":cut,
                            "target_known_after_invalidation":target["at"]>earlier["at"]})
                    if e["kind"]=="ACQUIRED":
                        grants[side,px]=(e,evidence,target,level)
                    if side=="outer" and pending_reversal:
                        old_direction,invalidated_at=pending_reversal
                        if (direction!=old_direction and min(target["at"],level["at"])>invalidated_at
                                and min(target["origin"],level["origin"])>=invalidated_at):
                            reversals.add(e["id"])
                        pending_reversal=None
                current[side]=e
            if cut not in cuts:
                continue
            outer_bias,inner_bias=(states[lane][cut] for lane in ("outer","inner"))
            o,i=(current.get(lane) for lane in ("outer","inner"))
            active=lambda v:bool(v and v["payload"]["validity"]=="ACTIVE")
            live=active(o); inner=active(i)
            linked=None; direction=None; respected=False; fresh_reversal=False; in_corridor=False
            if live:
                p=o["payload"]["point"]
                direction="BULLISH" if p["side"]=="DOWN" else "BEARISH"
                lookup=(p["origin"],p["side"],p["level"])
                linked=grants["outer",lookup]
                grant,bos,target,level=linked
                respected=bar["close"]>=level["price"] if direction=="BULLISH" else bar["close"]<=level["price"]
                lo,hi=sorted((level["price"],target["price"]))
                in_corridor=lo<=bar["close"]<=hi
                fresh_reversal=grant["id"] in reversals
            if live and not respected:
                phase="PROTECTION_CONTRADICTED_PENDING_REVIEW"
            elif outer_bias=="TRANSITION" or inner_bias=="TRANSITION":
                phase="TRANSITION"
            elif live and fresh_reversal and outer_bias==direction:
                phase="REVERSAL_WITH_NEW_PIVOTS_AND_OPPOSITE_BOS"
            elif (live and inner and i["payload"]["parent_id"]==linked[1]["id"]
                  and inner_bias in directional and inner_bias!=direction and in_corridor):
                phase="PULLBACK_COMPATIBLE"
            elif live and in_corridor and inner_bias not in directional:
                phase="RANGE_COMPATIBLE_UNCONFIRMED"
            elif live and outer_bias==direction:
                phase="DIRECTION_WITH_CAUSAL_AUTHORITY"
            else:
                phase="INSUFFICIENT"
            snapshots[cut]={"bias":outer_bias,"momentum":inner_bias,"protected_direction":direction,
                "authority":o["payload"]["validity"] if o else "ABSENT","phase":phase,
                "supported":accredited_direction(outer_bias,o,bar["close"],qualifying_bos=bool(linked))[0] in directional,
                "grant":linked[0]["id"] if live else None,
                "bos":linked[1]["id"] if live else None,"target":linked[2]["id"] if live else None,
                "protection":linked[3]["id"] if live else None,
                "last_authority_event":o["id"] if o else None,
                "events_at_cut":[(e["lane"],e["kind"]) for e in this]}
        return snapshots,regrants
    cuts=set(cuts); output={k:state_for(histories[k],lane_states[k]) for k in keys}
    count=Counter(); by_case=defaultdict(Counter); episodes=[]; live={}; rows=[]
    for position,cut in enumerate(sorted(cuts)):
        a,b=(output[k][0][cut] for k in keys)
        tags=[]
        if a["bias"] in directional and b["bias"] not in directional:
            tags.append("DIRECTION_LOST")
        if b["bias"] in directional and a["bias"] not in directional:
            tags.append("DIRECTION_GAINED")
        for name,s in zip(keys,(a,b)):
            if s["authority"]=="ACTIVE" and s["bias"] not in directional:
                tags.append("ACTIVE_NO_DIRECTION:"+name)
        row={"cut":cut,"baseline":a,"candidate":b,"cases":tags};rows.append(row)
        for label in tags:
            count[label]+=1
            target=b if not label.endswith(":conservative") else a
            by_case[label][target["phase"]]+=1
            if label=="DIRECTION_GAINED":
                by_case[label]["SUPPORTED_BY_OWN_GRAPH" if b["supported"] else "NOT_SUPPORTED_BY_OWN_GRAPH"]+=1
            fingerprint=(a["last_authority_event"],b["last_authority_event"],a["bias"],b["bias"])
            old=live.get(label)
            if old is None or old["last_position"]!=position-1 or old["fingerprint"]!=fingerprint:
                old={"type":label,"first_cut":cut,"closes":0,"fingerprint":fingerprint,
                     "first_trace":row,"phases":Counter()}
                episodes.append(old);live[label]=old
            old["last_position"]=position;old["last_cut"]=cut;old["closes"]+=1
            old["phases"][target["phase"]]+=1
    return {"counts":dict(count),"episodes_by_case":dict(Counter(e["type"] for e in episodes)),
            "phases":{k:dict(v) for k,v in by_case.items()},"episodes":episodes,"cuts":rows,
            "reacquisitions_after_invalidation":{k:output[k][1] for k in keys}}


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
        for m in frames:
            for f in frames[m]:
                data=encode(f).decode("utf-8")
                prior=cx.execute("SELECT payload FROM frames WHERE method=? AND cut=?",(m,f["cut"])).fetchone()
                if prior is None: cx.execute("INSERT INTO frames VALUES(?,?,?)",(m,f["cut"],data))
                elif prior[0]!=data: raise ValueError("Existing frame differs")


def reconstruct(cx,method,cut):
    return [json.loads(v) for v, in cx.execute(
        "SELECT payload FROM frames WHERE method=? AND cut<=? ORDER BY cut",(method,cut))]


def fold_h4_readings(frames):
    """Recover point-in-time readings from stored node/edge deltas, not the dashboard."""
    state=None
    for frame in frames:
        changes=[n for n in frame["delta"]["nodes"] if n["kind"]=="H4_READING"]
        if len(changes)>1 or frame["delta"]["unresolved"]:
            raise ValueError("Invalid H4 reading history")
        if not changes and (state is None or any(n["kind"]=="H4_AUTHORITY" for n in frame["delta"]["nodes"])):
            raise ValueError("Missing H4 reading at authority change or start")
        if changes:
            n=changes[0]
            if n["at"]!=frame["cut"]: raise ValueError("H4 reading outside its causal frame")
            previous=[e["to"] for e in frame["delta"]["edges"]
                      if e["from"]==n["id"] and e["relation"]=="h4_state_previous"]
            if previous!=([state["id"]] if state else []):
                raise ValueError("Broken H4 reading lineage")
            state=n
        yield frame["cut"],state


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
    geometry=HERE.parents[1]/"04_MOTOR_TECNICO/Graficos/capas_geometricas.js"
    assert template.count("__GEOMETRY__")==1
    return (template.replace("__VENDOR__",VENDOR.read_text(encoding="utf8").replace("</script","<\\/script"))
            .replace("__GEOMETRY__",geometry.read_text(encoding="utf8").replace("</script","<\\/script")).encode("utf8"))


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
