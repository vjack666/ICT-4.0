"""Private diagnostic comparison after locked D1 receipt is audited. Never freezes D1."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import log
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from adjudicar_episodios_d1 import SPLIT, context, read_case
from auditar_veredicto_d1 import near
from grafo_estructural_msg import journal, validate
from proyectar_msg_v2 import LIFECYCLE, project, structural_states
from reconstruir_autoridad_sla_d1 import O, T, hierarchy_liquidity_case

KEY_SHA="d2b22b1f78ab0efe3e13a1b80f8bd09df65545962074ba3108327379396fdc04"
REVIEW_PHASE={"REVERSION":"REVERSAL","CONTINUACION":"CONTINUATION_OR_TREND",
              "TENDENCIA":"CONTINUATION_OR_TREND","CONSOLIDACION":"RANGE","TRANSICION":"TRANSITION",
              "RETROCESO":"PULLBACK","INDETERMINADO":"INSUFFICIENT"}
MOTOR_PHASE={"REVERSAL_WITH_NEW_PIVOTS_AND_OPPOSITE_BOS":"REVERSAL",
             "DIRECTION_WITH_CAUSAL_AUTHORITY":"CONTINUATION_OR_TREND",
             "RANGE_COMPATIBLE_UNCONFIRMED":"RANGE_UNCONFIRMED","TRANSITION":"TRANSITION",
             "PULLBACK_COMPATIBLE":"PULLBACK_COMPATIBLE","INSUFFICIENT":"INSUFFICIENT",
             "PROTECTION_CONTRADICTED_PENDING_REVIEW":"CONTRADICTED"}
DIRECTIONS={"ALCISTA":"BULLISH","BAJISTA":"BEARISH","INDETERMINADA":"UNKNOWN","NEUTRA":"UNKNOWN"}


def life(cut_events,previous,current):
    mapping={"INVALIDATED":"INVALIDA","SUSPENDED":"SUSPENDE","REPLACED":"REEMPLAZA"}
    changes=[mapping[e["kind"]] for e in cut_events if e["kind"] in mapping]
    historical=changes[-1] if changes else ("CONSERVA" if current and current["payload"]["validity"]=="ACTIVE" and
                                            previous and current["id"]==previous["id"] else "NO_EVENTO")
    granted=next((e for e in cut_events if e["kind"]=="ACQUIRED"),None)
    new=("NUEVA_CANDIDATA" if granted else "REACTIVA" if any(e["kind"]=="RESUMED" for e in cut_events)
         else "SIN_NUEVA_AUTORIDAD")
    return historical,new


def analyze(folder,manifest):
    audit=json.loads((folder/"AUDITORIA_CAUSAL_VEREDICTO.json").read_bytes())
    original=(folder/"VEREDICTO_ORIGINAL_INMUTABLE.json").read_bytes()
    if sha256(original).hexdigest()!=audit["original_sha256"] or audit["intake"]["count"]!=43:
        raise ValueError("No valid locked intake")
    resume=folder/"CLAVE_D1_ACEPTACION_NO_COMPARTIR.json"
    raw=resume.read_bytes()
    if sha256(raw).hexdigest()!=KEY_SHA:
        raise ValueError("Wrong sealed key")
    key=json.loads(raw)
    if key["packet_sha256"]!=audit["intake"]["packet_sha256"] or not key["basis"].startswith("02a8e69"):
        raise ValueError("Key and issued candidate differ")
    reply=json.loads(original)["cases"]
    if set(reply)!=set(key["routing"]):
        raise ValueError("Unmatched acts")
    with ZipFile(folder/"ICT4_D1_REVISION_INDEPENDIENTE_CIEGA.zip") as z:
        evidence=json.loads(z.read("EVIDENCIA_OHLC.json"))
    grouped=defaultdict(dict)
    for k,q in key["routing"].items():grouped[q["symbol"]][k]=q
    archive=manifest.parent/"Replay_D1_Desarrollo_2012_2018"
    output={k:{"review":v,"audit":audit["cases"][k],"variants":{}} for k,v in reply.items()}
    stats={}
    for symbol,cases in grouped.items():
        rows,source_hash=read_case(manifest,symbol,max(q["cut"] for q in cases.values()))
        row_index={r[T]:i for i,r in enumerate(rows)}
        for k,q in cases.items():
            if source_hash!=q["source_hash"] or rows[:row_index[q["cut"]]+1]!=evidence[k]["candles"]:
                raise ValueError("Frozen research prefix differs from issued OHLC")
        scale=median(log(r["high"]/r["low"]) for r in rows if r[T]<SPLIT)
        snaps=context(rows,scale)
        cached=json.loads((archive/(symbol+"_EPISODIOS_ACREDITACION_PRIVADO.json")).read_bytes())
        cuts=sorted({q["cut"] for q in cases.values()})
        for method in ("fixed","displacement"):
            cache={r["cut"]:r for r in cached[method]["cuts"]}
            for wide in (False,True):
                mark=method+("_96H" if wide else "_CONSERVADORA")
                tr="candidate" if wide else "baseline"
                h=journal(rows,snaps,method,scale,symbol=symbol,tolerate_96h=wide)
                validate(h)
                states,labels=structural_states(rows,method,scale,tolerate_96h=wide)
                frames,_=project(h,cuts,states,labels,split_bias=True)
                frame_index={f["cut"]:f for f in frames}
                outer=[e for e in h if e["lane"]=="outer" and e["kind"] in LIFECYCLE]
                lookup={e["id"]:e for e in h}
                for alias,meta in cases.items():
                    at=meta["cut"]; r=cache[at][tr]
                    at_open=rows[row_index[at]][O]
                    last=next((e for e in reversed(outer) if e["at"]<=at),None)
                    prev=next((e for e in reversed(outer) if e["at"]<=at_open),None)
                    if r["last_authority_event"]!=(last["id"] if last else None):
                        raise ValueError(f"Cached graph lifecycle differs: {symbol}/{mark}")
                    trans={"Alcista":"BULLISH","Bajista":"BEARISH","Indeterminado":"UNKNOWN"}
                    gdir=trans[frame_index[at]["dashboard"]["Sesgo acreditado por el grafo (laboratorio)"]]
                    comparable=r["protected_direction"] if r["supported"] else "UNKNOWN"
                    if comparable!=gdir:
                        raise ValueError(f"Cached graph/projector differs: {symbol}/{mark}")
                    p=(last["payload"]["point"] if last and last["payload"]["validity"]=="ACTIVE" else None)
                    known=reply[alias]["known_protection"]
                    match=(near(p["level"],float(known["price"])) if p and known else None)
                    causal_identity=None
                    if match and known:
                        reviewed=output[alias]["audit"]["protection"]["matches"]
                        causal_identity=any(x["origin_open"]==p["origin"] and x["strict_swing"] for x in reviewed)
                    hits=[e for e in outer if e["at"]==at]
                    old_actor,new_actor=life(hits,prev,last)
                    # Promotion is a second axis, distinct from replacement of the previous outer level.
                    if wide and meta.get("original_case","").startswith("JER-") and method==meta.get(
                            "method","fixed" if symbol=="USDJPY" else "displacement") and new_actor=="NUEVA_CANDIDATA":
                        detail=hierarchy_liquidity_case(rows[:row_index[at]+1],snaps,method,scale)
                        if detail["eligible_live_parent_and_higher_bos"]:
                            new_actor=("PROMOCION_ESTRICTA" if detail["closes_beyond_original_cap"]
                                       and detail["higher_target_at_or_beyond_original_cap"] else "PROMOCION_PARCIAL")
                    gphase=MOTOR_PHASE[r["phase"]]; rr=reply[alias]; reviewer_dir=DIRECTIONS[rr["direction"]]
                    review_phase=REVIEW_PHASE[rr["phase"]]
                    status=("SEMANTICA_INVALIDACION_NO_REVERSAL" if "REVERSAL_WITHOUT_NEW_ATTESTED_PROTECTION" in audit["cases"][alias]["flags"]
                        else "ESTRUCTURAL_O_ESCALA" if reviewer_dir in {"BULLISH","BEARISH"} and
                        gdir in {"BULLISH","BEARISH"} and reviewer_dir!=gdir
                        else "EXACTA_EN_FASE_DIRECCION_Y_PRECIO" if gphase==review_phase and reviewer_dir==gdir and match is True and
                        causal_identity and not audit["cases"][alias]["flags"]
                        else "PARCIAL_DIRECCION" if reviewer_dir==gdir else "EVIDENCIA_O_ALCANCE_DISTINTO")
                    sig=[e for e in h if e["at"]==at and e["kind"] in LIFECYCLE|{"BOS","CHOCH"}]
                    refs={v for e in sig for v in e["references"].values() if isinstance(v,str) and v in lookup}
                    entry={"direction":gdir,"remembered":r["bias"],"phase":gphase,
                           "authority_state":r["authority"],"previous_lifecycle":prev,
                           "current_lifecycle":last,"old_authority_action":old_actor,"new_authority_origin":new_actor,
                           "confirmed_protection":p,"price_agreement":match,"swing_identity_agreement":causal_identity,
                           "observed_events":sig,"event_references":[lookup[x] for x in sorted(refs)],
                           "disagreement":status}
                    output[alias]["symbol"]=symbol
                    output[alias]["variants"][mark]=entry
                    qstats=stats.setdefault(mark,{n:Counter() for n in ("direction","phase","old_authority_front_axis","new_authority_front_axis","disagreement","levels")})
                    qstats["direction"][(reviewer_dir,gdir)]+=1
                    qstats["phase"][(review_phase,gphase)]+=1
                    qstats["old_authority_front_axis"][(rr["authority_change"],old_actor)]+=1
                    qstats["new_authority_front_axis"][(rr["authority_change"],new_actor)]+=1
                    qstats["disagreement"][(status,)]+=1
                    qstats["levels"][("BOTH" if known and p else "ONE" if known or p else "NEITHER",
                                      "PRICE_MATCH" if match else "PRICE_DIFFERENT" if match is False else "NA")]+=1
    matrices={k:{m:[[*a,n] for a,n in sorted(c.items())] for m,c in v.items()} for k,v in stats.items()}
    with (folder/"COMPARACION_VEREDICTO_D1_PRIVADA.json").open("x",encoding="utf8") as f:
        json.dump({"comparison_type":"technical only: unresolved reviewer causal issues", "cases":output,"matrices":matrices,
                   "gate":"BLOCKED","validation_opened":False,"holdout_opened":False},f,ensure_ascii=False,indent=2)
    print(json.dumps({"case_count":len(output),"matrices":matrices},ensure_ascii=True))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path);cli.add_argument("manifest",type=Path)
    a=cli.parse_args();analyze(a.folder,a.manifest)
