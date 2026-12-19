"""HSI-04: prepare a private blind review and lock judgments before reveal."""
import argparse
import math
from decimal import Decimal, InvalidOperation
from collections import Counter
from datetime import datetime, timezone
import csv
from html import escape
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from preparar_revision_c2 import digest, encode, freeze, START, END

O,T="open_broker_epoch","closed_by_broker_epoch"
DAILY={"BULLISH","BEARISH","NEUTRAL","TRANSITION","UNKNOWN"}
CUE={"RUPTURA_EXTERNA","AVISO_INTERNO","RETEST_SIN_RUPTURA","INDETERMINADO"}
REGIME={"CONTINUACION","RETROCESO","GIRO","RANGO","INDETERMINADO"}
FAMILIES={"cases":84,"daily":259}


def private_root(p):
    p=p.resolve()
    if not {"Backtesting","Local"}.issubset(p.parts):
        raise ValueError("Blind output must stay in the ignored local lab.")
    return p


def daily_rows(path):
    with path.open(encoding="utf-8-sig",newline="") as fp:
        rows=list(csv.DictReader(fp))
    cuts=[int(x["cierre_eje_broker"]) for x in rows]
    if len(cuts)!=259 or cuts!=sorted(set(cuts)) or not all(START<=t<END for t in cuts):
        raise ValueError("Expected 259 ordered, unique development closes.")
    if any(x["sesgo_vigente"] not in DAILY for x in rows):
        raise ValueError("Invalid frozen C2 labels.")
    return rows


def axis(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%Y-%m-%d %H:%M")


def svg(case):
    bars=case["candles"]; cut=case["cut"]; pivot=case["focus_level"]
    if not bars or bars[-1][T]!=cut or not all(b[O]<b[T]<=cut for b in bars):
        raise ValueError("Invalid blind prefix.")
    if pivot and pivot["known"]>bars[-1][O]:
        raise ValueError("A level was not known at opening.")
    yvals=[b[k] for b in bars for k in ("low","high")]+([pivot["level"]] if pivot else [])
    lo,hi=min(yvals),max(yvals)
    h=lambda v:204-(v-lo)/max(hi-lo,1e-9)*180
    dx=860/len(bars)
    body=["<svg viewBox='0 0 900 218' role='img' aria-label='Velas observadas hasta el cierre'>"]
    for i,b in enumerate(bars):
        cx=20+dx*(i+.5); col="#65d8a4" if b["close"]>=b["open"] else "#ed8394"
        body.append(f"<path d='M{cx:.3f} {h(b['high']):.3f}V{h(b['low']):.3f}' stroke='{col}'/>")
        top=min(h(b["open"]),h(b["close"]))
        height=max(1,abs(h(b["open"])-h(b["close"])))
        body.append(f"<rect x='{cx-dx*.32:.3f}' y='{top:.3f}' width='{dx*.64:.3f}' height='{height:.3f}' fill='{col}'/>")
    positions={b[O]: i for i,b in enumerate(bars)}
    for level in case.get("neutral_levels", ()):
        if level["origen"] in positions and level["disponible"]<=cut:
            x=20+dx*(positions[level["origen"]]+.5)
            y=h(level["precio"])
            body.append(f"<circle cx='{x:.3f}' cy='{y:.3f}' r='2.8' fill='#e8eef9'/>")
    if pivot:
        py=h(pivot["level"])
        start=next((i for i,b in enumerate(bars) if b[O]>=pivot["known"]),len(bars)-1)
        xf=20+dx*(start+.5)
        body.append(f"<line x1='{xf:.3f}' x2='880' y1='{py:.3f}' y2='{py:.3f}' stroke='#ffd480' stroke-dasharray='5 3'/>")
    body.append(f"<text x='20' y='216' fill='#e8eef9' font-size='10'>{axis(bars[0][T])}</text>")
    body.append(f"<text x='760' y='216' fill='#e8eef9' font-size='10'>{axis(cut)}</text>")
    body.append(f"<text x='20' y='15' fill='#e8eef9' font-size='10'>Max {hi:.6f} / Min {lo:.6f}</text>")
    if pivot:
        body.append(f"<text x='745' y='15' fill='#ffd480' font-size='10'>Nivel {pivot['level']:.6f}</text>")
    body.append("</svg>")
    return "".join(body)


def prepare(bundle,daily,dest):
    dest=private_root(dest)
    packed=bundle/"paquete_ciego_PRIVADO.json"
    receipt=json.loads((bundle/"recibo_f02b.json").read_bytes())
    if digest(packed)!=receipt["packet_sha256"] or receipt["opened_oos"]:
        raise ValueError("Blind inputs altered.")
    cases=json.loads(packed.read_bytes())["cases"]
    rows=daily_rows(daily)
    if len(cases)!=FAMILIES["cases"]:
        raise ValueError("Invalid review population.")
    meta={"case_ids":{i:("LEVEL" if c["focus_level"] else "REGIME") for i,c in cases.items()},
          "daily_ids":[x["cierre_eje_broker"] for x in rows],
          "pack_sha256":digest(packed),"daily_source_sha256":digest(daily),"scope":"EURUSD development 2025",
          "review_status":"AWAITING_INDEPENDENT_LABELS"}
    html=["<!doctype html><meta charset=utf-8><title>HSI-04 | revision privada</title>",
          "<style>body{background:#101929;color:#eef4fb;font:16px system-ui;margin:2rem}svg{width:100%;max-width:960px;background:#182539}details{margin:1rem 0}summary{cursor:pointer}</style>",
          "<h1>HSI-04 | fichas de EUR/USD, D1</h1>",
          "<p>Vela verde: cierre en alza; roja: cierre en baja; linea amarilla: nivel bajo examen desde que pudo conocerse. "
          "No se muestra el dictamen del motor. Confirma solo con evidencia disponible hasta el cierre indicado.</p>",
          "<p>Nivel: ruptura externa, aviso interno, retest sin ruptura o indeterminado. "
          "Regimen: continuacion, retroceso, giro, rango o indeterminado. "
          "Anota el motivo y el pivote que protege tu lectura. Si no se puede saber, usa indeterminado.</p>"]
    for i,c in sorted(cases.items()):
        html.extend((f"<details><summary>{escape(i)} | {meta['case_ids'][i]} | cierre {axis(c['cut'])} (eje del broker)</summary>",
                     svg(c),"</details>"))
    html="".join(html).encode("utf-8")
    dest.mkdir(parents=True,exist_ok=True)
    meta["html_sha256"]=freeze(dest/"FICHAS_CIEGAS_PRIVADO.html",html)
    manifest=freeze(dest/"MANIFIESTO_REVISION.json",encode(meta))
    tpl={"manifest_sha256":manifest,"author":"","independent_attestation":False,
         "cases":{k:{"label":"","reason":""} for k in sorted(meta["case_ids"])},
         "daily":{k:{"bias":"","reason":""} for k in meta["daily_ids"]}}
    freeze(dest/"PLANTILLA_ENTREGA_PRIVADA.json",encode(tpl))
    freeze(dest/"CONTROL_CLAVE_PRIVADO.json",encode({"sha256":digest(bundle/"CLAVE_LOCAL_NO_COMPARTIR.json")}))
    return {"cases":len(cases),"daily":len(rows),"manifest_sha256":manifest,
            "independent_review":False,"pending":"independent judgments"}


def lock_review(folder, submission):
    manifest=folder/"MANIFIESTO_REVISION.json"
    m=json.loads(manifest.read_bytes()); text=json.loads(submission.read_bytes())
    if text["manifest_sha256"]!=digest(manifest) or text["independent_attestation"] is not True:
        raise ValueError("Require manifest match and explicit independent attestation.")
    if not isinstance(text["author"],str) or len(text["author"].strip())<2 or text["author"].strip().lower()=="dot":
        raise ValueError("Missing or conflicted reviewer identity.")
    for bucket,expected,field in (("cases",m["case_ids"],"label"),("daily",m["daily_ids"],"bias")):
        items=text[bucket]
        if set(items)!=set(expected):
            raise ValueError("Incomplete or mismatched submission.")
        for k,x in items.items():
            domain=DAILY if bucket=="daily" else CUE if expected[k]=="LEVEL" else REGIME
            if x[field] not in domain or not isinstance(x.get("reason"),str) or not x["reason"].strip():
                raise ValueError("Missing label or reason.")
    proof=freeze(folder/"JUICIO_CONGELADO_PRIVADO.json",encode(text))
    freeze(folder/"SELLADO_PRIVADO.json",encode({"review_sha256":proof,"manifest_sha256":digest(manifest)}))
    return proof


PRIORITY_REFERENCE="5e12cb99f194a0125e014712b3d792789c993cb1"
PRIORITY_PACKET_SHA256="3a8e248af05617ddc05676052075e5947e487fd71b87e733368ba60d6b6b13d2"
PRIORITY_PACKET_NAME="ICT4_D1_DOS_FICHAS_PRIORITARIAS_PRIVADO.zip"
PRIORITY_MEMBERS={"FICHAS_D1.html","OHLC_HASTA_EL_CORTE.json","RUBRICA_Y_PLANTILLA.json"}
PRIORITY_NOTE_FIELDS=("movimiento_principal","movimiento_subordinado","evidencia_hasta_el_corte",
                      "invalidacion_condicional","incertidumbre")


def verify_priority_packet(packet):
    """Check only the redacted review bundle; do not read graph, vault or comparison key."""
    packet=private_root(packet)
    if packet.name!=PRIORITY_PACKET_NAME or digest(packet)!=PRIORITY_PACKET_SHA256:
        raise ValueError("The input is not the already delivered review packet.")
    with ZipFile(packet) as z:
        if len(z.namelist())!=4 or set(z.namelist())!=PRIORITY_MEMBERS|{"MANIFIESTO_SHA256.json"}:
            raise ValueError("Unexpected ZIP members.")
        manifest=json.loads(z.read("MANIFIESTO_SHA256.json"))
        if set(manifest)!=PRIORITY_MEMBERS or any(sha256(z.read(k)).hexdigest()!=v for k,v in manifest.items()):
            raise ValueError("A verified review member changed.")
        ohlc=json.loads(z.read("OHLC_HASTA_EL_CORTE.json"))
        template=json.loads(z.read("RUBRICA_Y_PLANTILLA.json"))
    cuts={}
    bar_keys={O,T,"open","high","low","close"}
    case_ids={row["id"] for row in template["submission"]}
    for case in ohlc["cases"]:
        cut=case["cut_broker_axis"]
        candles=case["closed_ohlc"]
        if (type(cut) is not int or not START<=cut<END or not candles or candles[-1][T]!=cut
                or any(set(b)!=bar_keys or not b[O]<b[T]<=cut for b in candles)
                or any(x["origin_broker_axis"]>=cut for x in case["reference_prices"])
                or case["id"] in cuts):
            raise ValueError("Invalid redacted causal case.")
        cuts[case["id"]]=cut
    if set(cuts)!=case_ids or len(cuts)!=2 or len(template["submission"])!=2:
        raise ValueError("Review rubric and both cuts do not match.")
    if set(template["verdict_options"])!={"EXTERNA","INTERNA","INDETERMINADA"}:
        raise ValueError("Unexpected review rubric.")
    return {"reference_commit":PRIORITY_REFERENCE,"packet_sha256":PRIORITY_PACKET_SHA256,
            "review_template_sha256":manifest["RUBRICA_Y_PLANTILLA.json"],"cuts":cuts,
            "allowed_verdicts":template["verdict_options"],"holdout_opened":False,"answer_key_opened":False}


def validate_priority_submission(meta,text):
    """A statement of independence is required and recorded as self-attestation, never certification."""
    names={"author","packet_sha256","independent_attestation","submission"}
    if not isinstance(text,dict) or set(text)!=names or text["packet_sha256"]!=meta["packet_sha256"]:
        raise ValueError("Submission must identify the exact delivered ZIP.")
    who=text["author"]
    if (text["independent_attestation"] is not True or not isinstance(who,str)
            or len(who.strip())<2 or who.strip().casefold()=="dot"):
        raise ValueError("Require an identified reviewer and independent attestation.")
    rows=text["submission"]
    fields={"id","A","B",*PRIORITY_NOTE_FIELDS}
    if not isinstance(rows,list) or len(rows)!=2 or any(not isinstance(x,dict) or set(x)!=fields for x in rows):
        raise ValueError("Use both unchanged template rows.")
    ids=[x["id"] for x in rows]
    if any(not isinstance(k,str) for k in ids) or set(ids)!=set(meta["cuts"]):
        raise ValueError("Submission identifiers do not match both issued cases.")
    for case in rows:
        for ref in ("A","B"):
            if case[ref] not in meta["allowed_verdicts"]:
                raise ValueError("Do not silently convert an empty verdict to uncertainty.")
        for field in PRIORITY_NOTE_FIELDS:
            if not isinstance(case[field],str) or not case[field].strip():
                raise ValueError("Provide evidence and state uncertainty explicitly.")
    return text


def lock_priority_review(folder,packet,submission):
    folder=private_root(folder)
    metadata=verify_priority_packet(packet)
    # Import only the returned review; never read a sealed answer or holdout path.
    submission=private_root(submission)
    if submission.name!="ENTREGA_D1_PRIORITARIA.json":
        raise ValueError("Use the named priority reviewer return, not any other file.")
    verdict=validate_priority_submission(metadata,json.loads(submission.read_bytes()))
    verdict_bytes=encode(verdict)
    proof=freeze(folder/"DICTAMEN_D1_PRIORITARIO_PRIVADO.json",verdict_bytes)
    receipt={**metadata,"review_sha256":proof,"identifiers":sorted(metadata["cuts"]),
             "independence":"SELF_ATTESTED_NOT_CERTIFIED","certification_passed":False}
    freeze(folder/"RECIBO_D1_PRIORITARIO_PRIVADO.json",encode(receipt))
    return receipt


D1_EPISODE_PACKETS={
    "ICT4_D1_REVISION_INDEPENDIENTE_CIEGA.zip":("e5a1dbc602b9a1aab8b1b6fff4c4b8949ce63d73373e28441c0844c357f40d55",43),
    "D1_REVISION_CIEGA_DESARROLLO_PRIVADO.zip":("c4cb53a866a372c576aa4bcb939bbd6a4940c75429d6cf5bf4f321aa21f5493e",27),
    "D1_ANEXO_CIEGO_JERARQUIA_PRIVADO.zip":("a068c1ab2f045c979ce65840686760ad61527ef527cafefedaba78a293240874",8),
}


def validate_episode_submission(template, cuts, reply):
    """Validate evidence receipts, not the reviewer's independent identity or correctness."""
    if (not isinstance(reply,dict) or set(reply)!=set(template) or
        reply.get("manifest_sha256")!=template["manifest_sha256"] or
        reply.get("unexposed_to_engine_verdicts") is not True):
        raise ValueError("Require the exact template digest and explicit blind attestation.")
    who=reply.get("reviewer")
    if not isinstance(who,str) or len(who.strip())<2 or who.strip().casefold()=="dot":
        raise ValueError("Require an identified reviewer.")
    cases=reply.get("cases")
    if not isinstance(cases,dict) or set(cases)!=set(template["cases"]) or set(cases)!=set(cuts):
        raise ValueError("Every issued case must be returned exactly once.")
    for key,case in cases.items():
        if not isinstance(case,dict) or set(case)!=set(template["cases"][key]):
            raise ValueError("Use the issued case schema.")
        for field,value in case.items():
            if isinstance(template["cases"][key][field],str):
                if not isinstance(value,str) or not value.strip():
                    raise ValueError("State your decision or uncertainty, with explicit evidence.")
            elif field=="decision_cut":
                if value is not None and (type(value) is not int or not 1293840000<=value<=cuts[key]):
                    raise ValueError("Decision timestamp is not available at the cutoff.")
            elif value is not None:
                if field=="known_protection" and isinstance(value,dict):
                    expected={"price","confirmed_by_broker_epoch","date_broker_axis"}
                    stamp=value.get("confirmed_by_broker_epoch")
                    if (set(value)!=expected or type(stamp) is not int or not 1293840000<=stamp<=cuts[key]
                        or not isinstance(value["date_broker_axis"],str) or not value["date_broker_axis"].strip()
                        or type(value["price"]) not in (str,int,float)):
                        raise ValueError("Structured protection needs a causal confirmation and price.")
                    try:
                        price=Decimal(str(value["price"]))
                    except InvalidOperation as exc:
                        raise ValueError("Malformed protection price.") from exc
                    if not price.is_finite() or price<=0:
                        raise ValueError("Malformed protection price.")
                elif type(value) not in (int,float) or not math.isfinite(value) or value<=0:
                    raise ValueError("Unknown levels must be null; other levels must be positive prices.")
    return reply


def validate_acceptance_fields(reply):
    """The new combined card records authority separately from market phase."""
    enums = {
        "phase": {"TENDENCIA","RETROCESO","CONSOLIDACION","TRANSICION","REVERSION","CONTINUACION","INDETERMINADO"},
        "direction": {"ALCISTA","BAJISTA","NEUTRA","INDETERMINADA"},
        "authority_change": {"CONSERVA","SUSPENDE","INVALIDA","REEMPLAZA","PROMUEVE","ASIGNACION_NUEVA","SIN_AUTORIDAD","INDETERMINADO"},
    }
    for case in reply["cases"].values():
        if any(case[k] not in allowed for k,allowed in enums.items()):
            raise ValueError("Use the standardized categories from the blind rubric.")
        if case["known_protection"] is not None and not isinstance(case["known_protection"],dict):
            raise ValueError("Protection requires a price and causal availability timestamp.")


def lock_episode_review(folder, packet, submission, *, reviewer_scope):
    """Lock development judgments before a later comparison; never open the answer key."""
    folder,packet,submission=map(private_root,(folder,packet,submission))
    expected,count=D1_EPISODE_PACKETS[packet.name]
    if digest(packet)!=expected:
        raise ValueError("This is not an issued blind packet.")
    if reviewer_scope not in {"internal_blind","external_attested"}:
        raise ValueError("Record reviewer scope without inferring independence.")
    with ZipFile(packet) as z:
        expected_names={"FICHAS_CIEGAS.html","EVIDENCIA_OHLC.json","MANIFIESTO.json","PLANTILLA.json","RUBRICA.md"}
        if len(z.namelist())!=5 or set(z.namelist())!=expected_names:
            raise ValueError("Unexpected review package content.")
        evidence=z.read("EVIDENCIA_OHLC.json")
        meta=z.read("MANIFIESTO.json")
        template=json.loads(z.read("PLANTILLA.json"))
        seal=json.loads(meta)
        if seal.get("schema")=="D1_ACCEPTANCE_BLIND_1":
            public={"FICHAS_CIEGAS.html","RUBRICA.md","EVIDENCIA_OHLC.json"}
            inventory=seal.get("sha256_files",{})
            if set(inventory)!=public or any(sha256(z.read(k)).hexdigest()!=inventory[k] for k in public):
                raise ValueError("Blind evidence manifest mismatch.")
    data=json.loads(evidence)
    if (sha256(evidence).hexdigest()!=seal["sha256_evidence"] or
        sha256(meta).hexdigest()!=template["manifest_sha256"] or len(data)!=count or
        set(data)!=set(template["cases"]) or set(data)!=set(seal["cases"])):
        raise ValueError("Issued evidence and case template disagree.")
    cuts={}
    for key,case in data.items():
        cut=case["cut"]; bars=case["candles"]
        if not (1325376000<=cut<1546300800 and bars and bars[-1][T]==cut and
                all(1293840000<=r[O]<r[T]<=cut for r in bars)):
            raise ValueError("Evidence contains an out-of-scope candle.")
        cuts[key]=cut
    reply=validate_episode_submission(template,cuts,json.loads(submission.read_bytes()))
    category="JERARQUIA" if count==8 else "FASES"
    if seal.get("schema")=="D1_ACCEPTANCE_BLIND_1":
        validate_acceptance_fields(reply)
        category="ACEPTACION"
    # Keep internal and independent returns distinct. No overwrite, no automatic promotion.
    folder.mkdir(exist_ok=True)
    stem=f"D1_{category}_{reviewer_scope.upper()}"
    checksum=freeze(folder/(stem+"_DICTAMEN.json"),encode(reply))
    result={"packet_sha256":expected,"review_sha256":checksum,"count":count,
            "reviewer_scope":reviewer_scope,"independence_verified":False,
            "verdicts_compared":False,"freeze_authorized":False,"holdout_opened":False}
    freeze(folder/(stem+"_RECIBO.json"),encode(result))
    return result


def compare(folder,bundle,daily):
    m=folder/"MANIFIESTO_REVISION.json"
    frozen=folder/"JUICIO_CONGELADO_PRIVADO.json"
    lock=json.loads((folder/"SELLADO_PRIVADO.json").read_bytes())
    if lock["review_sha256"]!=digest(frozen) or lock["manifest_sha256"]!=digest(m):
        raise ValueError("Require unchanged judgments, sealed before opening key.")
    meta=json.loads(m.read_bytes())
    if digest(daily)!=meta["daily_source_sha256"] or digest(bundle/"paquete_ciego_PRIVADO.json")!=meta["pack_sha256"]:
        raise ValueError("Source differs from the blinded work.")
    key_path=bundle/"CLAVE_LOCAL_NO_COMPARTIR.json"
    if digest(key_path)!=json.loads((folder/"CONTROL_CLAVE_PRIVADO.json").read_bytes())["sha256"]:
        raise ValueError("Comparison key changed.")
    key=json.loads(key_path.read_bytes())
    answers=json.loads(frozen.read_bytes())
    pair=Counter()
    for k,x in answers["cases"].items():
        label=key[k].get("mechanical_reason") or key[k]["mechanical_bias"]
        pair[(meta["case_ids"][k],label,x["label"])]+=1
    by_bias=Counter()
    metric=Counter()
    for x in daily_rows(daily):
        expected=answers["daily"][x["cierre_eje_broker"]]["bias"]
        got=x["sesgo_vigente"]
        by_bias[(got,expected)]+=1
        metric["abstention_either"]+= "UNKNOWN" in (got,expected)
        metric["exact"]+=got==expected
        metric["opposite_direction"]+={got,expected}=={"BULLISH","BEARISH"}
        metric["missed_direction"]+=got in {"NEUTRAL","TRANSITION"} and expected in {"BULLISH","BEARISH"}
        metric["unsupported_direction"]+=expected in {"NEUTRAL","TRANSITION"} and got in {"BULLISH","BEARISH"}
    summary={"cases":[[*k,n] for k,n in sorted(pair.items())],
             "daily_matrix":[[*k,n] for k,n in sorted(by_bias.items())],"daily_metrics":dict(metric),
             "review_sha256":digest(frozen),"review_independence":"attested, not automatically verified",
             "not_certification":True}
    freeze(folder/"COMPARACION_PRIVADA.json",encode(summary))
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("prepare","lock","compare","verify-priority","lock-priority","lock-episodes"))
    p.add_argument("folder",type=Path)
    p.add_argument("--bundle",type=Path); p.add_argument("--daily",type=Path)
    p.add_argument("--submission",type=Path); p.add_argument("--packet",type=Path)
    p.add_argument("--reviewer-scope",choices=("internal_blind","external_attested"))
    a=p.parse_args()
    f=private_root(a.folder)
    if a.action=="lock-episodes":
        if None in (a.packet,a.submission,a.reviewer_scope):
            p.error("lock-episodes requires --packet, --submission and --reviewer-scope.")
        result=lock_episode_review(f,a.packet,a.submission,reviewer_scope=a.reviewer_scope)
    elif a.action in ("verify-priority","lock-priority"):
        if a.packet is None or (a.action=="lock-priority" and a.submission is None):
            p.error("The priority actions require --packet, and lock-priority also requires --submission.")
        result=(verify_priority_packet(a.packet) if a.action=="verify-priority" else
                lock_priority_review(f,a.packet,a.submission))
    else:
        result=(prepare(a.bundle,a.daily,f) if a.action=="prepare" else
                lock_review(f,a.submission) if a.action=="lock" else compare(f,a.bundle,a.daily))
    print(json.dumps(result,indent=2,sort_keys=True))
