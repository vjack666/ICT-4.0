"""Adjudicate the separately issued clarification; never modify the first return or the engine."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import log
from pathlib import Path
import re
from statistics import median
from zipfile import ZipFile

from adjudicar_episodios_d1 import O, T, SPLIT, context, read_case
from auditar_veredicto_d1 import day, near, unique
from contrastar_fractales_sin_corredor_hsi import extract, lane
from grafo_estructural_msg import journal, validate
from proyectar_msg_v2 import LIFECYCLE, project, structural_states
from revision_ciega_hsi04 import validate_episode_submission, validate_acceptance_fields

RAW_SHA="dce9e49ca27fd0197e728c851b89a54d865622c97e7e1655765c9d0f90d25d7d"
FIRST_SHA="2b68a6aa83f8c4d34bd4b42d9c793d7535ae5320130e8bc74b90e0cff79ddf2d"
KEY_SHA="d2b22b1f78ab0efe3e13a1b80f8bd09df65545962074ba3108327379396fdc04"
NUM=r"(\d+(?:\.\d+)?)"
DATE=r"(\d{4}-\d\d-\d\d)"
SWING=re.compile(r"\b([HL]) "+DATE+"@"+NUM+" conf "+DATE)
PROMOTE=re.compile(r"primer cierre por (?:encima|debajo) de ([HL]) "+NUM+" en "+DATE+" C="+NUM+r" \(O="+NUM+r"\)\. El pivote [HL] "+DATE)
REVERSE=re.compile(r"pérdida del ([HL]) "+NUM+r" \(origen "+DATE+", conf "+DATE+r"\) por cierre "+DATE+" C="+NUM)
PROTECTION=re.compile(r"Protección (?:alcista|bajista): ([HL]) "+NUM+" origen "+DATE)


def quoted_equal(actual,quoted):
    v=float(quoted)
    places=len(str(quoted).partition(".")[2])
    return abs(actual-v)<=0.5*10**(-max(2 if v>=10 else 4,places))+1e-10


def audit_swing(bars,side,origin,price):
    field={"H":"high","L":"low"}[side]
    matches=[]
    for i,b in enumerate(bars):
        if day(b[T])!=origin or not quoted_equal(b[field],price):
            continue
        enough=3<=i<len(bars)-3
        strict=enough and all((b[field]>x[field] if side=="H" else b[field]<x[field])
                              for x in bars[i-3:i]+bars[i+1:i+4])
        matches.append({"open":b[O],"origin":b[T],"price":b[field],"strict":strict,
                        "confirmed":bars[i+3][T] if enough else None})
    return matches


def hit_geometry(previous, bar, side, level, known):
    """Strict close crossing and separate body/opening geometry at exact OHLC."""
    beyond=(lambda p:p>level) if side=="H" else (lambda p:p<level)
    if known is None or known>bar[O]:
        return "TARGET_NOT_KNOWN_AT_OPEN"
    if not beyond(bar["close"]):
        return "NO_CLOSE_BEYOND_EXACT_LEVEL"
    if beyond(previous["close"]):
        return "ALREADY_BEYOND_AT_PREVIOUS_CLOSE"
    if beyond(bar["open"]):
        return "OPENING_JUMP_BEYOND"
    return "BODY_CROSS" if (bar["open"]<level if side=="H" else bar["open"]>level) else "OPEN_TOUCH_THEN_CLOSE_CROSS"


def one_case(bars, review):
    evidence=review["evidence"]
    indexed={day(b[T]):(i,b) for i,b in enumerate(bars)}
    swings=[]
    for side,origin,price,confirmed in SWING.findall(evidence):
        anchors=audit_swing(bars,side,origin,price)
        swings.append({"side":side,"origin_date":origin,"confirmation_date":confirmed,"matches":anchors,
            "verified":any(m["strict"] and day(m["confirmed"])==confirmed for m in anchors)})
    protection=None
    if review["known_protection"]:
        aux=PROTECTION.search(evidence)
        k=review["known_protection"]; epoch=k["confirmed_by_broker_epoch"]
        if not aux:
            raise ValueError("Protection lacks explicit swing origin")
        side,price,origin=aux.groups()
        anchors=audit_swing(bars,side,origin,float(price))
        matches=[m for m in anchors if m["strict"] and m["confirmed"]==epoch and
                 near(m["price"],float(k["price"])) and day(epoch)==k["date_broker_axis"]]
        protection={"level_reported":k["price"],"quoted_confirmed_epoch":epoch,"anchors":anchors,
                    "confirmation_reproduced":len(matches)==1,"verified_origin":matches[0] if len(matches)==1 else None}
    crossing=None
    if review["authority_change"] in {"PROMUEVE","INVALIDA"}:
        p=PROMOTE.search(evidence); r=REVERSE.search(evidence)
        if p:
            side,level,date,stated_c,stated_o,origin=p.groups(); known_date=None
        elif r:
            side,level,origin,known_date,date,stated_c=r.groups();stated_o=None
        else:
            raise ValueError("Unparsed explicit crossing")
        anchors=audit_swing(bars,side,origin,level)
        strict=[m for m in anchors if m["strict"]]
        target=strict[0] if len(strict)==1 else None
        i,b=indexed[date];prev=bars[i-1]
        if i<1:
            raise ValueError("Invalid crossing window")
        use=target if target else (anchors[0] if len(anchors)==1 else None)
        exact=use["price"] if use else None
        k=target["confirmed"] if target else None
        good={"BODY_CROSS","OPEN_TOUCH_THEN_CLOSE_CROSS","OPENING_JUMP_BEYOND"}
        geometry=hit_geometry(prev,b,side,exact,k) if use else "UNRESOLVED_TARGET_PRICE"
        historical=[{"cut":x[T],"kind":hit_geometry(y,x,side,exact,k)} for y,x in zip(bars[:i],bars[1:i])
                    if k is not None and x[O]>=k and hit_geometry(y,x,side,exact,k) in good]
        crossing={"quoted_target":float(level),"target_side":side,"target_anchors":anchors,
                  "target_exact":exact,"target_known":k,"target_known_at_open":k is not None and k<=b[O],
                  "claimed_confirmation_matches":known_date is None or (k is not None and day(k)==known_date),
                  "quote_matches_ohlc":quoted_equal(b["close"],stated_c) and
                      (stated_o is None or quoted_equal(b["open"],stated_o)),
                  "exact_bar":b,"previous_bar":prev,"geometry":geometry,"earlier_causal_crossings":historical,
                  "is_verified_first":geometry in good and not historical}
    return {"cut":bars[-1][T],"swings":swings,"protection":protection,"crossing":crossing}


def graph_cases(root,manifest,aliases,cases,evidence):
    grouped=defaultdict(dict)
    for alias,q in cases.items():
        if aliases[alias]["scope"] not in {"PROMUEVE","INVALIDA","CONSERVA"}:
            continue
        grouped[q["symbol"]][alias]=q
    for symbol,items in grouped.items():
        candles,sha=read_case(manifest,symbol,max(q["cut"] for q in items.values()))
        ix={b[T]:i for i,b in enumerate(candles)}
        for alias,q in items.items():
            if sha!=q["source_hash"] or candles[:ix[q["cut"]]+1]!=evidence[alias]["candles"]:
                raise ValueError("Private frozen source differs")
        scale=median(log(b["high"]/b["low"]) for b in candles if b[T]<SPLIT)
        snaps=context(candles,scale)
        for m in ("fixed","displacement"):
            for wide in (False,True):
                name=m+("_96H" if wide else "_CONSERVADORA")
                events=journal(candles,snaps,m,scale,symbol=symbol,tolerate_96h=wide)
                validate(events)
                by_id={e["id"]:e for e in events}
                pivots,segments,_=extract(candles,m,False,scale,tolerate_96h=wide)
                stream=lane(candles,pivots,segments,structural_states(candles,m,scale,tolerate_96h=wide)[1])
                states,labels=structural_states(candles,m,scale,tolerate_96h=wide)
                cuts=sorted({q["cut"] for q in items.values()}|
                            {aliases[a]["crossing"]["exact_bar"][T] for a in items if aliases[a]["crossing"]})
                frames,_=project(events,cuts,states,labels,split_bias=True)
                frame={f["cut"]:f["dashboard"] for f in frames}
                outer=[e for e in events if e["lane"]=="outer" and e["kind"] in LIFECYCLE]
                for alias,q in items.items():
                    r=aliases[alias]; claim=r["crossing"]; cutoff=q["cut"]
                    at=claim["exact_bar"][T] if claim else cutoff
                    opened=candles[ix[at]][O]
                    before=next((e for e in reversed(outer) if e["at"]<=opened),None)
                    scope_hits=[e for e in events if e["at"]==at and e["kind"] in {"BOS","CHOCH"}]
                    same_target=[e for e in scope_hits if claim and claim["target_exact"] is not None and
                                 near(e["price"],claim["target_exact"])]
                    # Test the exterior cap known before the reviewer crossing, never a cap formed afterward.
                    cap=stream[ix[at]-1]["cap"] if ix[at] else None
                    cover=bool(cap and cap["known"]<=opened and claim and
                       (cap["side"]=="UP")== (claim["target_side"]=="H") and
                       (candles[ix[at]]["close"]>cap["level"] if cap["side"]=="UP" else candles[ix[at]]["close"]<cap["level"]))
                    p=r["protection"]; p0=p["verified_origin"] if p else None
                    exact_p0_grants=[e for e in events if p0 and p0["confirmed"]<=e["at"]<=cutoff and e["kind"] in {"ACQUIRED","RESUMED"} and
                              e["origin"]==p0["open"] and near(e["price"],p0["price"])]
                    prior_local=next((e for e in reversed(events) if e["at"]<=opened and e["lane"]=="inner" and
                                      e["kind"] in LIFECYCLE),None)
                    inner_grant=by_id.get(prior_local["references"]["evidence"]) if prior_local else None
                    parent_grant=by_id.get(inner_grant["references"].get("parent")) if inner_grant else None
                    initial_cap=None
                    if inner_grant and inner_grant["kind"]=="BOS":
                        index=ix[inner_grant["at"]]
                        initial_cap=stream[index-1]["cap"] if index else None
                    promotion_evidence=[]
                    for hit in same_target:
                        if (hit["lane"],hit["kind"],hit["payload"]["scope"])!=("outer","BOS","EXTERNAL_CANDIDATE"):
                            continue
                        target=by_id[hit["references"]["target"]]
                        selected=by_id[hit["references"]["protection"]]
                        parent_point=by_id[parent_grant["references"]["protection"]] if parent_grant else None
                        prior_target=by_id[inner_grant["references"]["target"]] if inner_grant and inner_grant["kind"]=="BOS" else None
                        signed=1 if target["payload"]["side"]=="UP" else -1
                        same_previous=bool(prior_local and prior_local["payload"]["validity"]=="ACTIVE" and
                            prior_local["origin"]==selected["origin"] and near(prior_local["price"],selected["price"]) and
                            prior_local["payload"]["point"]["side"]==selected["payload"]["side"])
                        same_parent=bool(before and before["payload"]["validity"]=="ACTIVE" and parent_point and
                            parent_point["object_id"]==before["object_id"])
                        higher=bool(prior_target and prior_target["payload"]["side"]==target["payload"]["side"] and
                            signed*(target["price"]-prior_target["price"])>0)
                        original_reached=bool(initial_cap and initial_cap["side"]==target["payload"]["side"] and
                            initial_cap["known"]<=opened and signed*(target["price"]-initial_cap["level"])>=0 and
                            signed*(candles[ix[at]]["close"]-initial_cap["level"])>0)
                        promotion_evidence.append({"event_id":hit["id"],"same_active_internal_pivot":same_previous,
                            "same_active_parent":same_parent,"higher_target":higher,"original_target_reached":original_reached,
                            "strict":all((same_previous,same_parent,higher,original_reached))})
                    scope=[]
                    for hit in scope_hits:
                        target=by_id[hit["references"]["target"]]
                        protection=by_id[hit["references"]["protection"]]
                        parent=by_id.get(hit["references"]["parent"])
                        scope.append({"event":hit,"target":target,"protection":protection,"parent":parent})
                    r.setdefault("branches",{})[name]={
                        "dashboard_at_claim":frame[at],"dashboard_at_cutoff":frame[cutoff],
                        "old_external_at_open":before,"outer_cap_available_at_open":cap,"crosses_current_external_cap":cover,
                        "closing_events":scope,"same_price_graph_crosses":same_target,"strict_promotion_checks":promotion_evidence,
                        "prior_inner_authority":prior_local,"prior_inner_grant":inner_grant,"original_external_cap_at_inner_grant":initial_cap,
                        "linked_external_parent":parent_grant,"actual_candidate_grants_same_pivot":exact_p0_grants,
                        "continuity_at_claim":labels[at]}


def run(folder,manifest,returned):
    orig=(folder/"VEREDICTO_ORIGINAL_INMUTABLE.json").read_bytes(); raw=returned.read_bytes()
    if sha256(orig).hexdigest()!=FIRST_SHA or sha256(raw).hexdigest()!=RAW_SHA:
        raise ValueError("Return hash mismatch")
    first=json.loads(orig,object_pairs_hook=unique); dual=json.loads(raw,object_pairs_hook=unique)
    case_ids=set(first["cases"])
    with ZipFile(folder/"ICT4_D1_REVISION_INDEPENDIENTE_CIEGA.zip") as z:
        evidence=json.loads(z.read("EVIDENCIA_OHLC.json")); template=json.loads(z.read("PLANTILLA.json"))
    clean={k:dual[k] for k in template}
    validate_episode_submission(template,{k:q["cut"] for k,q in evidence.items()},clean)
    validate_acceptance_fields(clean)
    if set(dual)!=set(template)|{"schema","notes"} or not dual["notes"].strip() or set(dual["cases"])!=case_ids:
        raise ValueError("Unexpected amendment schema")
    for k,v in dual["cases"].items():
        if any(first["cases"][k][f]!=v[f] for f in ("phase","direction","authority_change","decision_cut")):
            raise ValueError("The clarification changed original categories or cutoff")
    # The received amendments remain an independent immutable version.
    for name,data in (("REVISION_ACLARATORIA_INMUTABLE.json",raw),
                      ("REVISION_ACLARATORIA.sha256",(RAW_SHA+"\n").encode())):
        dest=folder/name
        if dest.exists():
            if dest.read_bytes()!=data:raise ValueError("Existing amendment differs")
        else:
            with dest.open("xb") as fp:fp.write(data)
    aliases={}
    for k,v in dual["cases"].items():
        aliases[k]={**one_case(evidence[k]["candles"],v),"scope":v["authority_change"],
                    "reviewer_phase_unchanged":v["phase"],"reviewer_direction_unchanged":v["direction"],
                    "comparison_phase":"INVALIDATION_OR_TRANSITION_NOT_CONFIRMED_REVERSAL" if v["phase"]=="REVERSION" else v["phase"]}
    keybytes=(folder/"CLAVE_D1_ACEPTACION_NO_COMPARTIR.json").read_bytes()
    if sha256(keybytes).hexdigest()!=KEY_SHA:raise ValueError("Frozen key diverged")
    cases=json.loads(keybytes)["routing"]
    graph_cases(folder,manifest,aliases,cases,evidence)
    for cid,r in aliases.items():
        r["symbol"]=cases[cid]["symbol"]
        if r["scope"]!="PROMUEVE":continue
        x=r["crossing"]; b=r["branches"]
        r["adjudicated_scope"]=(
            "INSUFFICIENT_CAUSAL_CROSS" if x["geometry"] in {"TARGET_NOT_KNOWN_AT_OPEN","UNRESOLVED_TARGET_PRICE","NO_CLOSE_BEYOND_EXACT_LEVEL"}
            else "GAP_NOT_CONTINUOUS_BOS" if x["geometry"]=="OPENING_JUMP_BEYOND"
            else "NO_NEW_CROSS_ON_THIS_CANDLE" if not x["is_verified_first"]
            else "STRICT_PROMOTION_WITNESS" if any(s["strict"] for g in b.values() for s in g["strict_promotion_checks"])
            else "EXTERNAL_BOS_ON_A_BRANCH_NOT_AUTOMATIC_PROMOTION" if any(
                e["lane"]=="outer" and e["kind"]=="BOS" and e["payload"]["scope"]=="EXTERNAL_CANDIDATE"
                for g in b.values() for e in g["same_price_graph_crosses"])
            else "INTERNAL_OR_LOCAL_CROSS_NO_PROVED_EXTERNAL_TRANSFER")
    report={"first_sha256":FIRST_SHA,"amended_sha256":RAW_SHA,"notes":dual["notes"],
            "case_count":len(aliases),"evidence_texts_changed":sum(dual["cases"][k]["evidence"]!=v["evidence"] for k,v in first["cases"].items()),
            "holdout_opened":False,"freeze_authorized":False,"cases":aliases}
    with (folder/"ADJUDICACION_ACLARATORIA_D1_FINAL_PRIVADA.json").open("x",encoding="utf8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({"cases":len(aliases),"protections":dict(Counter(str(v["protection"]["confirmation_reproduced"]) for v in aliases.values() if v["protection"])),
        "swings":dict(Counter(str(s["verified"]) for v in aliases.values() for s in v["swings"])),
        "crossings":dict(Counter(v["crossing"]["geometry"] for v in aliases.values() if v["crossing"])),
        "hierarchy":dict(Counter(v["adjudicated_scope"] for v in aliases.values() if v["scope"]=="PROMUEVE"))}))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path);cli.add_argument("manifest",type=Path);cli.add_argument("returned",type=Path)
    a=cli.parse_args();run(a.folder,a.manifest,a.returned)
