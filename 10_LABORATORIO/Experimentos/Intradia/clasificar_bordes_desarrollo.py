"""Classify each already-observed boundary without asserting a market closure."""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import json
from registro_cobertura_fase1 import build_report, encode_report
from cadena_piloto import LAB, canonical, private_immutable


def shape(start, end):
    # These are original broker wall-time labels, not UTC. Naive arithmetic
    # intentionally does not apply the workstation zone or either hypothesis.
    if type(start) is not int or type(end) is not int or not start<end:
        raise ValueError("Invalid original boundary.")
    epoch=datetime(1970,1,1)
    a,b=(epoch+timedelta(seconds=x) for x in (start,end-1))
    cursor=a.date()
    while cursor<=b.date():
        if cursor.weekday()==5:
            return "INCLUYE_SABADO_EN_RELOJ_ORIGINAL"
        cursor+=timedelta(days=1)
    if a.date()!=b.date():
        return "CRUZA_DIA_SIN_SABADO"
    return "INTRADIA_EN_RELOJ_ORIGINAL"


def reconcile():
    base,capture=build_report()
    rows=[{**r,"raw_calendar_shape":shape(r["start_broker_epoch"],r["end_broker_epoch"]),
           "decision":"CAUSA_NO_ACREDITADA","usable_as_market_closure":False} for r in base["intervals"]]
    if (len(rows)!=166 or len({(r["start_broker_epoch"],r["end_broker_epoch"]) for r in rows})!=166
            or any(r["start_utc"] is not None or r["end_utc"] is not None for r in rows)):
        raise ValueError("Coverage mismatch or unverified conversion.")
    return {"schema":"ict4.piloto.clasificacion-bordes/1","scope":"GEOMETRIA_NO_CERTIFICACION",
            "entry_authorized":False,"capture_id":capture,
            "base_sha256":sha256(encode_report(base)).hexdigest(),"boundaries":rows,
            "count_by_raw_shape":dict(Counter(r["raw_calendar_shape"] for r in rows)),
            "count_by_observation":base["by_observation"],"certified_closures":0}


if __name__=="__main__":
    report=reconcile()
    raw=canonical(report)+b"\n"; digest=sha256(raw).hexdigest()
    path=LAB/"Fase1"/f"clasificacion-{digest[:12]}.json"
    private_immutable(path,raw)
    print(json.dumps({"file":path.name,"hash":digest,"boundaries":len(report["boundaries"]),
                      "by_original_clock":report["count_by_raw_shape"],"certified":0}))
