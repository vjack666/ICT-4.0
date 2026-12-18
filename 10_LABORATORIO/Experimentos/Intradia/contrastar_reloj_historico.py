"""Reconcile already-observed demo boundaries with public hypotheses. No network."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timedelta, timezone
import argparse
import json

from sesiones_civiles import corte_m15
from datetime import time

# Published horizons are general, not authenticated Demo Server receipts.
NOTICE = "https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-30"
GENERAL = "https://www.fxclub.org/faq/kak-rabotaet-forex-club"
CHECKS = {
    "PRE_NOV01_CIERRE": ("last_raw_broker_epoch_ms", "2026-10-30T21:00:00+00:00", 3, GENERAL),
    "CAMBIO_REAPERTURA": ("first_raw_broker_epoch_ms", "2026-11-01T22:00:00+00:00", 2, NOTICE),
    "POST_NOV01_CIERRE": ("last_raw_broker_epoch_ms", "2026-11-06T22:00:00+00:00", 2, NOTICE),
    "POST_NOV01_REAPERTURA": ("first_raw_broker_epoch_ms", "2026-11-08T22:00:00+00:00", 2, NOTICE),
}
TOLERANCE_SECONDS = 90


def comparison(row):
    name = row["sample"]
    field, expected, offset, url = CHECKS[name]
    raw = row.get(field)
    result = {"sample":name, "public_notice":url, "public_utc":expected, "assumed_offset_hours":offset,
              "certified":False, "source_scope":"PUBLICO_NO_ESPECIFICO_DEMO"}
    if raw is None or not row.get("ordered") or row.get("ticks", 0) == 0:
        return {**result, "status":"SIN_EVIDENCIA"}
    if type(raw) is not int or raw <= 0:
        raise ValueError("Require original milliseconds, not a rewritten epoch.")
    observed = datetime.fromtimestamp(raw/1000, timezone.utc)-timedelta(hours=offset)
    delta = round((observed-datetime.fromisoformat(expected)).total_seconds(),3)
    return {**result, "raw_label_ms":raw, "utc_if_assumed":observed.isoformat(), "difference_seconds":delta,
            "status":"COMPATIBLE_NO_CERTIFICADO" if abs(delta)<=TOLERANCE_SECONDS else "NO_COINCIDE"}


def candidate_times(raw):
    t = datetime.fromisoformat(raw).replace(tzinfo=timezone.utc)
    out = []
    for hours in (2,3):
        candidate = t-timedelta(hours=hours)
        day = candidate.date()  # The fixed daytime samples below have the same calendar date in NY and UTC.
        start = corte_m15("NUEVA_YORK", day, time(8))
        end = corte_m15("NUEVA_YORK", day, time(11))
        close = corte_m15("NUEVA_YORK", day, time(16))
        ny_time = candidate.astimezone(start.market.tzinfo)
        assert ny_time.date() == day
        out.append({"assumed_offset_hours":hours, "ny_if_assumed":ny_time.isoformat(),
                    "in_selection_window_if_assumed":start.utc<=candidate<end.utc,
                    "broker_close_if_assumed":(close.utc+timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")})
    return out


def report(evidence):
    raw = evidence.read_bytes()
    data = json.loads(raw)
    if data["schema"]!="ict4.fxclub.clock.boundaries/1" or data["symbol"]!="EURUSD":
        raise ValueError("Expected the previously collected demo evidence.")
    rows = data["intervals"]
    if {r["sample"] for r in rows}!=set(CHECKS) or len(rows)!=len(CHECKS):
        raise ValueError("Boundary set is incomplete or duplicated.")
    compared = [comparison(r) for r in rows]
    return {"schema":"ict4.historical-clock-triangulation/1", "receipt_sha256":sha256(raw).hexdigest(),
            "historical_utc_certified":False, "historical_calendar_certified":False,
            "entry_authorized":False,"results":compared,
            "hypothesis_only":{"october_09":candidate_times("2026-10-09T16:45"),
                               "november_13":candidate_times("2026-11-13T17:30")}}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence",type=Path)
    args=p.parse_args()
    evidence=args.evidence.resolve(strict=True)
    private=(Path(__file__).resolve().parents[2] /
             "Backtesting/Local/Piloto_EURUSD/Recepcion/Diagnosticos").resolve(strict=True)
    if not evidence.is_relative_to(private):
        raise ValueError("Use the existing, private ForexClub boundary receipt.")
    r=report(evidence)
    payload=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
    file=private/f"reloj-triangulado-{sha256(payload).hexdigest()[:12]}.json"
    if not file.exists():
        with file.open("xb") as out: out.write(payload)
    elif file.read_bytes()!=payload:
        raise ValueError("Private report has changed.")
    print(json.dumps({"receipt":file.name,"results":[[x["sample"],x["status"],x.get("difference_seconds")] for x in r["results"]],
                      "hypotheses":r["hypothesis_only"]}))
