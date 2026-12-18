"""Offline sensitivity test on the single already-inspected EUR/USD demo window."""
from dataclasses import asdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_EVEN
from hashlib import sha256
from pathlib import Path
import gzip
import json

from cadena_piloto import LAB, development_commission, FROZEN_DEVELOPMENT_CAPTURE, canonical, private_immutable
from ejecucion_sintetica import Signal, Quote, daily_selection, _solve_quote_path
from sesiones_civiles import _zone

DAY = date(2026, 10, 9)
OFFSETS = (2, 3)
CHAIN = "191f48d4e7d2f1b2da991cf02eaae9dc4da15312ad3f369ceebe27c42f066323"
RAW_RECEIPT = "f4fd3e9e2711cff6765b2b5eb1d37e69660431a90c1e598fb95ebf7e5847e96c"
SAMPLE = "TICKS-CANDIDATO_DESARROLLO_ALTERNO-0b309bb95100.json.gz"
TAPE_HASH = "0b309bb951005ade2cb31eed9179be35dbc33ee3c81bf475d4bde707e254cec3"
BOUNDS = (1791563400, 1791587700)


def sealed_bytes(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Cambió el recibo o la cinta de desarrollo fijada.")
    return raw


def as_hypothesis(epoch_ms, hours):
    if type(epoch_ms) is not int or hours not in OFFSETS:
        raise ValueError("Reloj no permitido en este ensayo.")
    return datetime(1970,1,1,tzinfo=timezone.utc) + timedelta(milliseconds=epoch_ms, hours=-hours)


def price_units(value):
    px = Decimal(str(value)) * 100000
    units = px.to_integral_value(rounding=ROUND_HALF_EVEN)
    if units <= 0 or abs(px-units) > Decimal("0.000000001"):
        raise ValueError("Cotización fuera del escalón de 0.00001.")
    return int(units)


def validated_tape(rows, begin, end, expected_bars):
    seen, previous_ms, previous_prices, tape = set(), None, None, []
    for i, row in enumerate(rows):
        seq, sec, ms, bid, ask, _ = row
        if (any(type(x) is not int for x in (seq, sec, ms)) or seq != i or sec != ms//1000
                or not begin*1000 <= ms < end*1000 or previous_ms is not None and ms < previous_ms):
            raise ValueError("Cinta fuera de rango o fuera de secuencia.")
        b,a=price_units(bid),price_units(ask)
        if b>a or (ms==previous_ms and (b,a)!=previous_prices):
            raise ValueError("Spread inválido o secuencia al mismo milisegundo ambigua.")
        seen.add(begin + ((sec-begin)//900)*900)
        tape.append((seq,ms,b,a))
        previous_ms, previous_prices = ms,(b,a)
    if len(seen)!=expected_bars or seen!=set(range(begin,end,900)):
        raise ValueError("Ventana M15 sin cobertura observada; no se rellena.")
    return tape


def candidate_signal(dev, hours):
    signals = []
    for row in dev["candidates"]:
        confirmed = as_hypothesis(row["confirmed_m15_broker_epoch"]*1000,hours)
        if confirmed.astimezone(_zone("America/New_York")).date()!=DAY:
            continue
        if row["direction"] not in ("UP","DOWN") or row["entry_authorized"] is not False:
            raise ValueError("Candidato de desarrollo inválido.")
        signals.append(Signal(row["id"],1 if row["direction"]=="UP" else -1,
                              as_hypothesis(row["touch_h1_broker_epoch"]*1000,hours),confirmed,
                              price_units(row["h1_low"]),price_units(row["h1_high"])))
    eligible = daily_selection(signals)
    if DAY not in eligible:
        raise ValueError("No hay caso admisible en la hipótesis de desarrollo.")
    return eligible[DAY], len(signals)


def receive_exploratory_inputs():
    data = LAB / "Recepcion/Diagnosticos"
    chain = json.loads(sealed_bytes(LAB/"Cadena"/f"recibo-{CHAIN[:12]}.json",CHAIN))
    diagnostic = json.loads(sealed_bytes(data/f"diagnostico-lectura-{RAW_RECEIPT[:12]}.json",RAW_RECEIPT))
    dev = chain["stations"][0]["outputs"]
    row=diagnostic["quotes"][0]
    if (chain["entry_authorized"] is not False or diagnostic["entry_authorized"] is not False
            or diagnostic["new_dates_opened"] is not False or diagnostic["symbol"]!="EURUSD"
            or diagnostic["source_capture"] != FROZEN_DEVELOPMENT_CAPTURE
            or diagnostic["source_capture"] != dev["development_identity"]["capture_id"]
            or diagnostic["server"] != dev["development_identity"]["server"]
            or diagnostic["source_rows_sha256"] != dev["source"]["row_sha256"]
            or diagnostic["utc_historical"]!="NOT_CERTIFIED" or diagnostic["complete_calendar"]!="NOT_CERTIFIED"
            or row["raw_private_file"]!={"name":SAMPLE, "sha256":TAPE_HASH}
            or (row["start_raw_broker_epoch"],row["end_raw_broker_epoch"])!=BOUNDS
            or row["identical_repeat"] is not True
            or (row["bars_expected"],row["bid_ohlc_matches_source"],row["mt5_m15_matches_source"])!=(27,27,27)):
        raise ValueError("La evidencia no corresponde a la misma captura y ventana ya inspeccionadas.")
    tape = validated_tape(json.loads(gzip.decompress(sealed_bytes(data/SAMPLE,TAPE_HASH))), *BOUNDS, 27)
    if len(tape)!=row["ticks"] or tape[-1][1]!=row["last_millisecond_source"]:
        raise ValueError("La cinta no coincide con el recibo.")
    return dev, tape


def main():
    dev, tape = receive_exploratory_inputs()
    _, commission=development_commission()
    runs = []
    for offset in OFFSETS:
        signal, count = candidate_signal(dev,offset)
        outcome=_solve_quote_path(signal, (Quote(as_hypothesis(ms,offset),i,b,a) for i,ms,b,a in tape),
                                  covered_through=as_hypothesis(tape[-1][1],offset),commission=commission)
        outcome={k:str(v) if k=="net_r" and v is not None else v for k,v in asdict(outcome).items()}
        if outcome["possible_net_r"] is not None:
            outcome["possible_net_r"] = {k:str(v) for k,v in outcome["possible_net_r"].items()}
        runs.append({"broker_offset_hypothesis":offset,"candidate_count_same_ny_day":count,
                     "new_york_confirmation_if_assumed":signal.confirmed_at.astimezone(_zone("America/New_York")).isoformat(),
                     "outcome":outcome})
    packet={"schema":"ict4.piloto.replay.exploratorio/1","status":"EXPLORATORIO_RELOJ_NO_CERTIFICADO",
            "day":DAY.isoformat(),"symbol":"EURUSD","entry_authorized":False,"utc_historical_verified":False,
            "calendar_verified":False,"opens_holdout":False,"allows_release":False,"real_orders":0,
            "ticks":len(tape),"m15_matched":27,"commission_usd_round_trip_lot":"7",
            "input_receipts":{"replay":CHAIN,"diagnostic":RAW_RECEIPT,"ticks":TAPE_HASH},"hypotheses":runs}
    raw=canonical(packet)+b"\n"
    name=f"ensayo-{sha256(raw).hexdigest()[:12]}.json"
    output=LAB/"Fase2_Exploratoria"
    output.mkdir(exist_ok=True)
    private_immutable(output/name,raw)
    print(json.dumps({"receipt":name,"status":packet["status"],"ticks":len(tape),
                      "hypotheses":[{**{k:v for k,v in r.items() if k!="outcome"},
                                     "result":r["outcome"]["status"],"reason":r["outcome"]["reason"],
                                     "net_r":r["outcome"]["net_r"]} for r in runs]}))


if __name__=="__main__":
    main()
