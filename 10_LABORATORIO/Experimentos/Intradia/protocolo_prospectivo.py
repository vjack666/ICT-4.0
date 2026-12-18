"""Offline admission check for a future EUR/USD development evidence dossier.

Never collects quotes, opens an OOS sample, authenticates the evidence, or trades.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json

SCOPES = {"CLOCK", "CALENDAR", "COST", "TAPE"}
ANCHORS = {"PRE_OPEN", "AT_CLOSE", "POST_BREAK"}
FORMATS = {"D1","H4","H1","M15"}


@dataclass(frozen=True)
class Identity:
    provider: str
    server: str
    mode: str
    symbol: str
    pseudonym: str


def ref_digest(folder, name, digest):
    rel=Path(name)
    if rel.is_absolute() or any(part==".." for part in rel.parts) or ":" in name or not name:
        raise ValueError("Adjunto fuera del expediente.")
    candidate=(folder/rel).resolve(strict=True)
    if not candidate.is_file() or not candidate.is_relative_to(folder):
        raise ValueError("Adjunto no autorizado.")
    with candidate.open("rb") as stream:
        actual=__import__("hashlib").file_digest(stream,"sha256").hexdigest()
    if actual!=digest:
        raise ValueError("El adjunto cambió.")
    return actual


def intake(doc, folder, expected):
    """Validate shape, scope, clocks and file integrity; humans still review provenance."""
    folder=Path(folder).resolve(strict=True)
    got=Identity(**doc["identity"])
    if (got!=expected or got.symbol!="EURUSD" or got.mode!="DEMO"
            or doc["purpose"]!="DEVELOPMENT_COLLECTION_ONLY" or doc["entry_authorized"] is not False
            or doc["holdout"] is not False or set(doc["frames"])!=FORMATS):
        raise ValueError("No es un expediente de desarrollo permitido.")
    begin,end=doc["raw_begin_ms"],doc["raw_end_ms"]
    if type(begin) is not int or type(end) is not int or not begin<end:
        raise ValueError("Ventana incorrecta.")
    evidence={}
    for ev in doc["evidence"]:
        key=ev["kind"]
        if (key not in SCOPES or key in evidence or Identity(**ev["identity"])!=expected
                or ev["raw_begin_ms"]>begin or ev["raw_end_ms"]<end or not ev["source"].strip()
                or type(ev["recorded_utc_ms"]) is not int):
            raise ValueError("Identidad, vigencia o procedencia inválida.")
        digest=ref_digest(folder,ev["file"],ev["sha256"])
        if any(x["sha256"]==digest for x in evidence.values()):
            raise ValueError("No reutilizar un adjunto como comprobante independiente.")
        evidence[key]={"sha256":digest,"source":ev["source"]}
    if set(evidence)!=SCOPES:
        raise ValueError("Falta reloj, calendario, cinta o comprobante de costo.")
    offsets={}
    witness_ids=set()
    for a in doc["paired_clock_events"]:
        label, ident = a["point"],a["event_id"]
        raw,utc,error = a["raw_ms"],a["utc_ms"],a["uncertainty_ms"]
        if (label not in ANCHORS or label in offsets or not ident or ident in witness_ids
                or any(type(x) is not int for x in (raw,utc,error))
                or not 0<=error<=2000 or a["utc_source"]==a["broker_source"] or
                not a["utc_source"] or not a["broker_source"]):
            raise ValueError("Ancla duplicada o sin fuentes independientes declaradas.")
        if ((label=="PRE_OPEN" and raw>begin)
                or (label=="AT_CLOSE" and not begin<raw<=end)
                or (label=="POST_BREAK" and raw<end)):
            raise ValueError("El ancla no corresponde a la ventana.")
        options=[h for h in (2,3) if abs(raw-utc-h*3600000)<=error]
        if len(options)!=1:
            raise ValueError("El ancla no acredita una hipótesis única en tolerancia.")
        offsets[label]=options[0]
        witness_ids.add(ident)
    # This is a single-offset tranche. A future change of offset requires separate,
    # dated tranches, plus witnesses on both sides. Do not extrapolate.
    if set(offsets)!=ANCHORS or len(set(offsets.values()))!=1:
        raise ValueError("Anclas insuficientes o cambio de reloj sin separar tramos.")
    recap={"scope":"STRUCTURE_AND_INTEGRITY_ONLY","review_required":True,"entry_authorized":False,
           "historical_utc_verified":False,"calendar_certified":False,"opens_holdout":False,
           "observed_offset_candidate_hours":next(iter(offsets.values())),"attachment_digests":evidence}
    recap["receipt_sha256"]=sha256(json.dumps(recap,sort_keys=True, separators=(",",":")).encode()).hexdigest()
    return recap
