"""Reconciliación reproducible de las fichas sintéticas de H4, sin datos de mercado."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

H4 = 14400
EXPECTED_VERDICT = "b7c04d07160fd8a60a0961e878fee3218870f175d601946f7824fe42ed646b4f"
EXPECTED_KEY = "ff37c6fe5ed1f08006dfbbb66fb4d6a059b27fc84a3ae076b0b83895ef8a7e2c"

def digest(blob):
    return sha256(blob).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load_inputs(folder):
    raw = (folder / "DICTAMEN_CIEGO_H4.json").read_bytes()
    require(digest(raw) == EXPECTED_VERDICT, "Dictamen original distinto")
    verdict = json.loads(raw)
    with ZipFile(folder / "PAQUETE_CIEGO_ENTREGAR_PRIMERO.zip") as z:
        require(z.testzip() is None, "CRC inválido")
        manifest = z.read("MANIFIESTO_SHA256.json")
        require(digest(manifest) == verdict["case_manifest_sha256"], "Manifiesto distinto")
        hashes = json.loads(manifest)["sha256"]
        require(len(hashes) == 4 and all(digest(z.read(n)) == h for n,h in hashes.items()), "Archivos distintos")
        template = json.loads(z.read("PLANTILLA_DICTAMEN.json"))
        fixtures = json.loads(z.read("EVIDENCIA_SINTETICA_OHLC.json"))
    refs = {row["id"]: row for row in template["judgments"]}
    require(len(refs) == 12 and all(Counter(refs.keys()) == Counter(row["id"] for row in rows)
            for rows in (fixtures, verdict["judgments"])), "IDs ausentes o duplicados")
    fields = {}
    for row in verdict["judgments"]:
        ref = refs[row["id"]]
        fields[row["id"]] = {"missing": sorted(ref.keys() - row.keys()),
                            "extra": sorted(row.keys() - ref.keys()),
                            "invalid": sorted(k for k in ref if isinstance(ref[k],list) and not isinstance(row.get(k),list))}
    require(not any(any(v.values()) for v in fields.values()), f"Campos incompatibles: {fields}")
    require(set(verdict) == set(template) and all(isinstance(verdict[k],str) and verdict[k]
            for k in ("reviewer","independence_statement","case_manifest_sha256")), "Cabecera inválida")
    for f in fixtures:
        c = f["candles"]
        require(f["synthetic"] is True and c[-1]["close_time"] == f["cut"] and
                all(b["open_time"] < b["close_time"] <= f["cut"] and
                    b["low"] <= min(b["open"],b["close"]) <= max(b["open"],b["close"]) <= b["high"]
                    for b in c) and all(x["close_time"] <= y["open_time"] for x,y in zip(c,c[1:])), "OHLC inválido")
    return verdict, fixtures, {"original_sha256": digest(raw), "manifest_sha256": digest(manifest),
                               "members": hashes, "template": fields}

def contiguous(a,b):
    return a["close_time"] == b["open_time"]

def pivots(c):
    out = []
    for kind in ("high","low"):
        sign = 1 if kind == "high" else -1
        i = 0
        while i < len(c):
            j = i
            while j+1 < len(c) and contiguous(c[j],c[j+1]) and c[j+1][kind] == c[i][kind]:
                j += 1
            if i and j+1 < len(c) and contiguous(c[i-1],c[i]) and contiguous(c[j],c[j+1]) and (
                    sign*c[i][kind] > max(sign*c[i-1][kind],sign*c[j+1][kind])):
                out.append(dict(tipo=kind,nivel=c[i][kind],pivote_desde=c[i]["close_time"],
                                pivote_hasta=c[j]["close_time"],confirmacion=c[j+1]["close_time"]))
            i = j+1
    return sorted(out,key=lambda p:(p["confirmacion"], p["tipo"]))

def geometry(c,p,i):
    b = c[i]
    price = p["nivel"]
    sign = 1 if p["tipo"] == "high" else -1
    o,k = (sign*(b[x]-price) for x in ("open","close"))
    previous = sign*(c[i-1]["close"]-price) if i else None
    if p["confirmacion"] > b["open_time"]:
        return "NO_DISPONIBLE"
    if not i or not contiguous(c[i-1],b):
        return "DISCONTINUIDAD"
    if previous is not None and previous <= 0 and o > 0 and k > 0:
        return "SALTO"
    if previous is not None and previous <= 0 and o <= 0 and k > 0:
        return "CIERRE"
    extreme = sign*(b[p["tipo"]]-price)
    return "MECHA" if extreme > 0 and k <= 0 else "SIN_CRUCE_NUEVO"

def zone_geometry(c):
    out=[]
    for i in range(2,len(c)):
        a,b,d=c[i-2:i+1]
        if not contiguous(a,b) or not contiguous(b,d):
            continue
        up = d["low"] > a["high"]
        down = d["high"] < a["low"]
        if not up and not down:
            continue
        lo,hi=(a["high"],d["low"]) if up else (d["high"],a["low"])
        contact=partial=full=invalid=None
        for later in c[i+1:]:
            t=later["close_time"]
            # OHLC bounding range intersects the zone; no implied intrabar order.
            if later["low"] <= hi and later["high"] >= lo:
                contact=contact if contact is not None else t
                if later["low"] < hi and later["high"] > lo:
                    partial=partial if partial is not None else t
                if (later["low"] <= lo if up else later["high"] >= hi):
                    full=full if full is not None else t
            if (later["close"] < lo if up else later["close"] > hi):
                invalid=t
                break
        out.append(dict(tipo="FVG_ALCISTA" if up else "FVG_BAJISTA",limites=[lo,hi],tercer_cierre=d["close_time"],
                        contacto=contact,penetracion=partial,distal=full,invalida=invalid))
    return out

def audit(f,j):
    c=f["candles"]
    times={b["close_time"]: i for i,b in enumerate(c)}
    ps=pivots(c)
    events=[]
    detected=[]
    for p in ps:
        crossed=False
        for i,b in enumerate(c):
            g=geometry(c,p,i)
            if g == "CIERRE":
                detected.append((p["nivel"],b["close_time"],p["confirmacion"],"RECRUCE" if crossed else "RUPTURA_CONTINUA_CIERRE"))
                crossed=True
    for e in j["structural_events"]:
        i=times.get(e["tiempo"])
        b=c[i] if i is not None else None
        pp=[p for p in ps if p["nivel"] == e["nivel"] and p["confirmacion"] == e["pivote_confirmado"]]
        match=pp[0] if len(pp)==1 else None
        events.append(dict(claim=e, candle_index=i,ohlc=b,pivot=match,
                  exact_prices=bool(b and b["close"]==e["cierre"] and b["open"]==e["apertura"]),
                  geometry=geometry(c,match,i) if match and i is not None else "NO_RESUELTO",
                  declared_rule_match=(e["nivel"],e["tiempo"],e["pivote_confirmado"],e["tipo"]) in detected,
                  authority="NO_ETIQUETADA_EN_EVENTO"))
    claimed_pivots=[p for ev in j["causal_evidence"] for p in ev.get("pivotes",[])]
    zgs=zone_geometry(c)
    zs=[]
    for z in j["zones"]:
        same=next((q for q in zgs if all(q[k]==z[k] for k in ("tipo","limites","tercer_cierre"))),None)
        zs.append(dict(claim=z, geometry=same, contact_match=bool(same and same["contacto"]==z["primera_mitigacion_observada"]),
                       invalidation_match=bool(same and same["invalida"]==z["primer_cierre_invalidador"])))
    origin=j["protected_level_origin"]
    proof=None
    if isinstance(origin,dict):
        p=origin["pivote"]
        t=origin["ruptura_originaria"]["tiempo"]
        a=max(t,p["confirmacion"])
        proof={"pivot_matches":p in ps,"earliest_eligibility":a,"acquisition_not_pivot_confirmation":a,
               "subsequent_close_violations":[b["close_time"] for b in c if b["close_time"]>a and
                    (b["close"]<p["nivel"] if p["tipo"]=="low" else b["close"]>p["nivel"])],
               "authority_limit":"La geometría y el cierre no acreditan por sí solos jerarquía externa."}
    gaps=[{"previous_close":x["close_time"],"next_open":y["open_time"],"hours":(y["open_time"]-x["close_time"])/3600}
          for x,y in zip(c,c[1:]) if not contiguous(x,y)]
    last=c[-4:]
    changes=[y["close"]-x["close"] for x,y in zip(last,last[1:])]
    moment=j["momentum"]
    speed=dict(ohlc_exact=moment["cierres"]==[dict(t=b["close_time"],c=b["close"]) for b in last],
               changes_exact=moment["cambios"]==changes,
               direction_matches_net=moment["direccion"]==("ALCISTA" if sum(changes)>0 else "BAJISTA" if sum(changes)<0 else "NEUTRAL"),
               continuous=all(contiguous(x,y) for x,y in zip(last,last[1:])))
    return dict(id=f["id"],cut=f["cut"],n=len(c),gaps=gaps,events=events,geometric_close_crosses=detected,
                momentum_evidence=speed,
                pivots=[{"claim":p,"matched":p in ps,"candidates":[q for q in ps if q["tipo"]==p["tipo"] and q["nivel"]==p["nivel"]]} for p in claimed_pivots],
                protection=proof,zones=zs,geometric_zones=zgs)

ALERTS = (
    ("HX-E7B811478","BOS_BAJISTA",89.75,90), ("HX-E7B811478","BOS_BAJISTA",81.75,82),
    ("HX-FBAD54FBD","CHOCH_ALCISTA",73.25,73), ("HX-FBAD54FBD","BOS_ALCISTA",75.25,75),
    ("HX-2DC23FAA6","CHOCH_BAJISTA",126.75,127), ("HX-07FEE3123","CHOCH_ALCISTA",98.25,98),
    ("HX-45422F2CB","CHOCH_BAJISTA",101.75,102),
)
WORDS = {"ALCISTA":"BULLISH","BAJISTA":"BEARISH","INDETERMINADO":"UNKNOWN","NEUTRAL":"NEUTRAL"}
AGREE="Acuerdo"
METHOD="Desacuerdo metodológico"
AMBIG="Autoridad estructural ambigua"
RUBRIC="Ambigüedad de rúbrica"
CONTINUITY="Problema de continuidad"
INSUFF="Evidencia insuficiente"
BAD_REFERENCE="Referencia incorrecta de vela o precio"

def compare(folder, verdict, fixtures, audited):
    from contextlib import closing
    from tempfile import TemporaryDirectory
    import sqlite3
    from fractal_estructural import O,T,boundary
    from replay_fractal_h4 import packet,handoff_h4
    from proyectar_msg_v2 import fold_h4_readings,persist_frames,reconstruct

    data=(folder/"CLAVE_COMPARACION_SELLADA_NO_COMPARTIR.json").read_bytes()
    require(digest(data)==EXPECTED_KEY,"Clave inesperada")
    key=json.loads(data)
    require(key["neutral_manifest_sha256"]==verdict["case_manifest_sha256"] and
            key["candidate"]=="bbb9992435117ebf4ee298c90db27107058e5d8c" and
            key["neutral_zip_sha256"]==digest((folder/"PAQUETE_CIEGO_ENTREGAR_PRIMERO.zip").read_bytes()),
            "Candidato o ZIP inesperado")
    audits={a["id"]:a for a in audited}
    reviews={j["id"]:j for j in verdict["judgments"]}
    require(set(key["private_key"])==set(reviews),"Clave con IDs distintos")
    results=[]
    counts=Counter()
    for f in fixtures:
        cid=f["id"]
        cut=f["cut"]
        j=reviews[cid]
        a=audits[cid]
        rows=[{O:b["open_time"],T:b["close_time"],**{k:b[k] for k in ("open","high","low","close")}}
              for b in f["candles"]]
        alerts=[]
        for alert_id,kind,price,close in ALERTS:
            if alert_id!=cid:
                continue
            alerts.append(dict(label=kind,level=price,reported_close=close,
                   same_pair_in_verdict=any(e["nivel"]==price and e["cierre"]==close for e in j["structural_events"]),
                   cuts_with_reported_close=[(i,b["close_time"],b["high"],b["low"]) for i,b in enumerate(f["candles"]) if b["close"]==close],
                   cuts_with_price_as_extreme=[(i,b["close_time"],b["close"]) for i,b in enumerate(f["candles"]) if price in (b["low"],b["high"])],
                   category=BAD_REFERENCE, severity="MEDIA",
                   cause="Alerta no atribuible al JSON original; el par nivel/cierre no atraviesa el nivel en la dirección indicada.",
                   action="No imputar al revisor ni al motor sin una referencia exacta a la fuente."))
        gap_policies=[dict(next_close=y[T],hours=(y[O]-x[T])/3600,
                           conservative=boundary(x,y,H4),tolerated=boundary(x,y,H4,tolerate_96h=True))
                      for x,y in zip(rows,rows[1:]) if x[T]!=y[O]]
        case=dict(id=cid,cut=cut,reviewer=j,evidence=a,cited_alerts=alerts,continuity=gap_policies,variants={})
        path_args=dict(include_zones=True)
        with TemporaryDirectory() as td:
            db=Path(td)/"graph.sqlite3"
            for m in "ABCD":
                frames=packet(rows,m,.015,"SYN",closed_through=cut,**path_args)[0]["frames"][m]
                persist_frames(db,{m:frames})
                with closing(sqlite3.connect(db)) as conn:
                    from_db=reconstruct(conn,m,cut)
                require(from_db==frames,f"Persistencia difiere: {cid}/{m}")
                for i,frame in enumerate(frames):
                    prefix=packet(rows[:i+1],m,.015,"SYN",closed_through=frame["cut"],**path_args)[0]["frames"][m]
                    require(prefix==frames[:i+1],f"Prefijo difiere: {cid}/{m}/{i}")
                    for n in frame["delta"]["nodes"]:
                        require(n["at"]<=frame["cut"] and n.get("available_at",n["at"])<=frame["cut"],"Evento futuro")
                    counts["prefix_checks"]+=1
                nreading=dict(fold_h4_readings(from_db))[cut]
                r=nreading["payload"]
                frozen=key["private_key"][cid]["variants"][m]
                exported=[dict(kind=n["kind"],payload=n["payload"]) for n in frames[-1]["delta"]["nodes"] if n["kind"] in {"BOS","CHOCH","H4_FVG"}]
                handoff=list(handoff_h4(from_db,[(cut,"CLOSE")],symbol="SYN",method=m,source_sha256="f"*64))
                require(r==frozen["reading"] and exported==frozen["events_at_cut"] and handoff[0]==frozen["handoff"],
                        f"Discrepancia con clave: {cid}/{m}")
                counts["frozen_graph_matches"]+=1
                story=[n for fr in frames for n in fr["delta"]["nodes"]]
                levels={n["id"]:n for n in story}
                structural=[]
                for n in story:
                    if n["kind"] not in ("BOS","CHOCH"):
                        continue
                    links={e["relation"]:e["to"] for fr in frames for e in fr["delta"]["edges"] if e["from"]==n["id"]}
                    target=levels[links["h4_target"]]
                    candle=next(b for b in f["candles"] if b["close_time"]==n["at"])
                    bullish=target["payload"]["side"]=="UP"
                    require(target["at"]<=candle["open_time"] and (candle["close"]>n["price"] if bullish else candle["close"]<n["price"]),"Ruptura no causal")
                    structural.append(dict(node=n,refs=links,pivot=target,candle=candle,
                        prior_candle=f["candles"][next(i for i,b in enumerate(f["candles"]) if b is candle)-1]))
                counts["engine_structural_crosses"]+=len(structural)
                counts[f"{m}.confirmed_pivots"]+=sum(n["kind"]=="FRACTAL_CONFIRMED" for n in story)
                counts[f"{m}.tied_discards"]+=sum(n["kind"]=="FRACTAL_DISCARDED" and n["payload"].get("reason")=="TIED_EXTREME" for n in story)
                zones={}
                for n in story:
                    if n["kind"]=="H4_FVG":
                        z=n["payload"]
                        zi=(z["birth_at"],z["low"],z["high"],z["direction"])
                        zones.setdefault(zi,[]).append(n)
                reviewer_zones={(z["tercer_cierre"],*z["limites"],"BULLISH" if z["tipo"]=="FVG_ALCISTA" else "BEARISH"):z for z in j["zones"]}
                zone_checks=[]
                for zk in sorted(zones.keys()|reviewer_zones.keys()):
                    z=reviewer_zones.get(zk)
                    history=zones.get(zk,[])
                    ct=next((n["at"] for n in history if n["payload"]["classification"] in {"TOUCHED","HALF","MITIGATED"}),None)
                    inv=next((n["at"] for n in history if n["payload"]["classification"]=="INVALIDATED"),None)
                    same=bool(z and history and (ct,inv)==(z["primera_mitigacion_observada"],z["primer_cierre_invalidador"]))
                    counts[f"{m}.zone_birth_agreement"]+=bool(z and history)
                    counts[f"{m}.zone_lifecycle_exact"]+=same
                    engine_priority=bool(z and history and z["primera_mitigacion_observada"]==inv and inv is not None)
                    suspended=any(n["payload"]["classification"]=="SUSPENDED" for n in history)
                    category,cause=(AGREE,"Mismos tiempos de nacimiento, primer contacto e invalidación.") if same else (
                        (CONTINUITY,"El motor conserva/suspende la zona cuando falta continuidad; el árbitro describe contacto de rango.")
                         if suspended or (z and z["primera_mitigacion_observada"] in {g["next_close"] for g in gap_policies}) else
                         (RUBRIC,"Un primer contacto en la misma vela que invalida no se conserva como estado aparte en el motor.")
                         if engine_priority else
                         (METHOD,"Comparar la política de saltos, extremos y cierre distal; no equiparar rango observado con ejecución."))
                    zone_checks.append(dict(identity=zk,reviewer=z,engine=history,engine_first_contact=ct,
                        engine_invalidation=inv,category=category,severity="BAJA",cause=cause,action="Conservar ambos registros y no deducir llenados."))
                fields={}
                def field(name, reviewer, engine, category, cause, action, available=cut):
                    fields[name]=dict(reviewer=reviewer,engine=engine,category=category,cause=cause,action=action,
                                      severity="BAJA" if category==AGREE else "MEDIA",causal_availability=available)
                    counts[f"{m}.{name}.{category}"]+=1
                for name,rv,ev in (
                    ("sesgo_externo",j["external_direction"],r["bias"]),
                    ("direccion_interna",j["internal_direction"],r["inner"]["direction"]),
                    ("momentum",j["momentum"]["direccion"],r["momentum"])):
                    eq=WORDS.get(rv)==ev
                    field(name,rv,ev,AGREE if eq else METHOD,"Misma etiqueta normalizada; no prueba igualdad de criterio." if eq else
                          ("Cambios de los tres últimos cierres frente a momentum estructural." if name=="momentum" else
                           "El revisor califica geometría/recuerdo; el motor requiere autoridad o estructura acreditada."),
                          "Conservar distinciones y no forzar una dirección.",nreading["at"])
                field("fase",j["phase"],r["classification"],RUBRIC,"Descripción libre y estados discretos sin escala compartida.",
                      "No computar acuerdo exacto sin una correspondencia prefijada.",nreading["at"])
                prot=r["outer"]["protection"]
                rp=j["protection"]["nivel"]
                eq=(rp is None and prot is None) or (prot is not None and rp==prot["price"])
                field("proteccion_externa",j["protection"],r["outer"],AGREE if eq else AMBIG,
                      "Coincidencia de precio o ausencia al corte." if eq else "Difieren el anclaje y el evento que acredita autoridad externa.",
                      "Comparar origen, confirmación de pivote y acto de acreditación por separado.",nreading["at"])
                field("estructura",j["structural_events"],structural,INSUFF if j["structural_events"] or structural else AGREE,
                      "Un cruce geométrico sin alcance etiquetado no equivale a BOS/CHoCH; ambos se verificaron por separado.",
                      "No forzar equivalencia de etiquetas; comparar mismo precio, corte y alcance.")
                engine_crosses={(q["candle"]["close_time"],q["node"]["price"]) for q in structural}
                counts[f"{m}.exact_case_level_close_structural_overlap"]+=sum((e["tiempo"],e["nivel"]) in engine_crosses for e in j["structural_events"])
                case["variants"][m]=dict(fields=fields,reading=r,reading_available=nreading["at"],
                    authority_history=[n for n in story if n["kind"]=="H4_AUTHORITY"],zone_comparison=zone_checks,
                    summary={"close_cut":cut,"frozen_exact":True}, handoff=handoff[0])
        results.append(case)
    counts["unattributed_alerts"]=sum(len(c["cited_alerts"]) for c in results)
    return dict(candidate=key["candidate"],key_sha256=digest(data),cases=results,aggregate=dict(counts))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--salida",type=Path,help="Guardar JSON UTF-8 sin conversiones de consola.")
    parser.add_argument("--comparar",action="store_true",help="Abrir la clave solo tras validar y reconstruir el dictamen.")
    args=parser.parse_args()
    v,f,integrity=load_inputs(args.folder)
    cases=[audit(c,j) for c,j in zip(f,v["judgments"],strict=True) if c["id"]==j["id"]]
    require(len(cases)==12,"Orden desigual")
    if args.comparar:
        require(all(all(e["declared_rule_match"] and e["exact_prices"] for e in case["events"]) and
                    all(p["matched"] for p in case["pivots"]) and
                    all(z["geometry"] and z["contact_match"] and z["invalidation_match"] for z in case["zones"])
                    for case in cases),"La revisión original contiene evidencia factual no validada")
    result=dict(integrity=integrity,cases=cases)
    if args.comparar:
        result["comparison"]=compare(args.folder,v,f,cases)
    serialized=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.salida:
        args.salida.write_text(serialized,encoding="utf-8",newline="\n")
    else:
        print(serialized,end="")

if __name__ == "__main__":
    main()

