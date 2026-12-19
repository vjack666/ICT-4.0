"""Audit a locked external return against its neutral D1 evidence, without the key."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from adjudicar_episodios_d1 import O, T
from revision_ciega_hsi04 import lock_episode_review

CLAIMS = re.compile(r"\b([HL])\s+(\d{4}-\d\d-\d\d)@(\d+(?:\.\d+)?)\s*→\s*(\d{4}-\d\d-\d\d)@(\d+(?:\.\d+)?)")
TARGET = re.compile(r"Cierre posterior (?:supera|rompe(?: a la baja)?) ([HL]) (\d+(?:\.\d+)?) \((\d{4}-\d\d-\d\d)\)", re.I)


def day(epoch):
    return datetime.fromtimestamp(epoch,timezone.utc).date().isoformat()


def near(actual,price):
    return abs(actual-price) <= (.00500001 if price>=10 else .00000500001)


def pivot_refs(bars,side,date,price):
    field={"H":"high","L":"low"}[side]
    matches=[]
    for i,b in enumerate(bars):
        if date not in (day(b[O]),day(b[T])) or not near(b[field],price):
            continue
        enough=3<=i<len(bars)-3
        valid=enough and all((b[field]>z[field] if side=="H" else b[field]<z[field])
                             for z in bars[i-3:i]+bars[i+1:i+4])
        matches.append({"origin_open":b[O],"origin_close":b[T],"price":b[field],
                        "confirmation":bars[i+3][T] if enough else None,"strict_swing":valid})
    return matches


def closing_breaks(bars,side,level,confirmed):
    crossed=lambda p: p>level if side=="H" else p<level
    return [{"cut":b[T],"open":b["open"],"close":b["close"],
             "opening_beyond":crossed(b["open"])} for a,b in zip(bars,bars[1:])
            if b[O]>=confirmed and not crossed(a["close"]) and crossed(b["close"])]


def check_case(case, evidence):
    bars=evidence["candles"]; actual_cut=evidence["cut"]
    bar_closes={b[T] for b in bars}
    flags=[]
    if case["decision_cut"] is not None and case["decision_cut"] not in bar_closes:
        flags.append("DECISION_NOT_CARD_CLOSE")
    references=[]
    for side,d1,p1,d2,p2 in CLAIMS.findall(case["evidence"]):
        for date,price in ((d1,float(p1)),(d2,float(p2))):
            matches=pivot_refs(bars,side,date,price)
            references.append({"side":side,"date":date,"reported_price":price,"matches":matches})
            if not any(r["strict_swing"] for r in matches):
                flags.append("REFERENCED_SWING_NOT_REPRODUCED")
    if not references:
        flags.append("UNPARSED_SWINGS")
    target=TARGET.search(case["evidence"])
    break_audit=None
    if target:
        side,price,date=target.groups();price=float(price)
        matches=pivot_refs(bars,side,date,price)
        checks=[(s,closing_breaks(bars,side,s["price"],s["confirmation"]))
                for s in matches if s["strict_swing"]]
        break_audit={"side":side,"price":price,"date":date,"causal_crossings":checks}
        if not any(c for _,c in checks):
            flags.append("CLAIMED_BREAK_NOT_REPRODUCED")
    k=case["known_protection"]
    protect=None
    if k:
        epoch=k["confirmed_by_broker_epoch"]
        price=float(k["price"]);date=k["date_broker_axis"]
        side={"ALCISTA":"L","BAJISTA":"H"}.get(case["direction"])
        matches=pivot_refs(bars,side,date,price) if side else []
        strict=[m for m in matches if m["strict_swing"]]
        if not strict:
            flags.append("PROTECTION_SWING_NOT_REPRODUCED")
        if epoch not in bar_closes:
            flags.append("PROTECTION_STAMP_NOT_CARD_CLOSE")
        if date!=day(epoch):
            flags.append("PROTECTION_DATE_EPOCH_DIFFER")
        if strict and not any(epoch>=m["confirmation"] for m in strict):
            flags.append("PROTECTION_STAMP_BEFORE_SWING_CONFIRMATION")
        crossed=lambda b,p:(b["close"]<p if side=="L" else b["close"]>p)
        breaches=[{"origin":m["origin_open"],"cuts":[b[T] for b in bars if
                   b[T]>=m["confirmation"] and crossed(b,m["price"])]} for m in strict]
        if breaches and all(m["cuts"] for m in breaches):
            flags.append("PROTECTION_BREACHED_BY_LATER_CLOSE")
        protect={"reported_as_confirmed":epoch,"date":date,"price":price,"matches":matches,"later_breaches":breaches}
    if case["phase"]=="REVERSION" and (not k or case["authority_change"]=="INVALIDA"):
        flags.append("REVERSAL_WITHOUT_NEW_ATTESTED_PROTECTION")
    return {"flags":sorted(set(flags)),"cut":actual_cut,"swing_references":references,
            "break":break_audit,"protection":protect}


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError("Duplicate JSON key")
        out[k]=v
    return out


def run(folder, packet, original, expected):
    raw=original.read_bytes()
    digest=sha256(raw).hexdigest()
    if digest!=expected:
        raise ValueError("External original SHA-256 mismatch")
    reply=json.loads(raw,object_pairs_hook=unique)
    immutable=folder/"VEREDICTO_ORIGINAL_INMUTABLE.json"
    checksum=folder/"VEREDICTO_ORIGINAL.sha256"
    if immutable.exists():
        if immutable.read_bytes()!=raw or checksum.read_text(encoding="ascii").strip()!=digest:
            raise ValueError("Existing registration does not match the original")
    else:
        with immutable.open("xb") as f:f.write(raw)
        with checksum.open("x",encoding="ascii") as f:f.write(digest+"\n")
    receipt=folder/"D1_ACEPTACION_EXTERNAL_ATTESTED_RECIBO.json"
    if receipt.exists():
        intake=json.loads(receipt.read_bytes())
        stored=json.loads((folder/"D1_ACEPTACION_EXTERNAL_ATTESTED_DICTAMEN.json").read_bytes())
        if stored!=reply or intake["packet_sha256"]!=sha256(packet.read_bytes()).hexdigest():
            raise ValueError("Locked original or packet differs")
    else:
        intake=lock_episode_review(folder,packet,original,reviewer_scope="external_attested")
    with ZipFile(packet) as z:evidence=json.loads(z.read("EVIDENCIA_OHLC.json"))
    checked={k:check_case(v,evidence[k]) for k,v in reply["cases"].items()}
    summary=dict(Counter(flag for one in checked.values() for flag in one["flags"]))
    report={"original_sha256":digest,"intake":intake,"cases":checked,"counts":summary,
            "cases_with_flags":sum(bool(x["flags"]) for x in checked.values()),
            "review_labels":{f:dict(Counter(v[f] for v in reply["cases"].values()))
                             for f in ("phase","direction","authority_change")},
            "reviewer_independence":"attested, not verified from the originating session",
            "key_accessed":False,"freeze_authorized":False}
    with (folder/"AUDITORIA_CAUSAL_VEREDICTO.json").open("x",encoding="utf-8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},ensure_ascii=True))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path);cli.add_argument("packet",type=Path)
    cli.add_argument("original",type=Path);cli.add_argument("sha256")
    a=cli.parse_args();run(a.folder,a.packet,a.original,a.sha256)
