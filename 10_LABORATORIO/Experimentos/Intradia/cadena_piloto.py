"""Pilot assembly line; audit sealed development data and run a separate synthetic lane.

No MT5/network adapter. The development lane cannot map broker timestamps to UTC,
simulate fills or open new dates. Every handoff has a canonical JSON checksum.
"""
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import argparse
import json
import sys

from ejecucion_sintetica import Gap, Quote, Signal, daily_selection, simulate
from recibos_desarrollo import Identity, Receipt, triage
from registro_cobertura_fase1 import build_report, encode_report

F8 = Path(__file__).resolve().parents[1] / "Fase8"
sys.path.insert(0, str(F8))
import replay as sealed
from expectativas import TERMINAL, canonical, digest
from reproducir import private_immutable

LAB = (sealed.LOCAL.parent / "Piloto_EURUSD").resolve()
FROZEN_DEVELOPMENT_CAPTURE = "fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e"
FROZEN_REFERENCE_HASH = "0c6c9f962d02cf34bb1156aa14c77ed42fe5d8e9a9e5b55be433112c4b254d3f"


def candidate(delta, case, closed_h1):
    """Use the original H1 row that touched the original H4 zone, never a later one."""
    if (delta["stage"] != "CONFIRMADO" or delta["frame"] != "M15"
            or delta["scenario_id"] != case["id"] or delta["zone_id"] != case["zone"]["id"]):
        raise ValueError("Invalid confirmation lineage.")
    touch = case["touch"]
    if (not touch or touch["frame"] != "H1" or not case["born"] < touch["known_at"] < delta["epoch"]
            or case["parent"]["known_at"] > case["zone"]["known_at"]):
        raise ValueError("Touch and parent must precede confirmation.")
    row = closed_h1[touch["known_at"]]
    if (row["open_broker_epoch"] != touch["source_open"]
            or row["closed_by_broker_epoch"] != touch["known_at"]
            or row["low"] > case["zone"]["high"] or row["high"] < case["zone"]["low"]):
        raise ValueError("Touch row does not match the sealed evidence.")
    return {"id": case["id"], "direction": case["direction"], "bos_h4_id": case["parent"]["object_id"],
            "zone_id": case["zone"]["id"], "zone_low": case["zone"]["low"],
            "zone_high": case["zone"]["high"], "born_broker_epoch": case["born"],
            "touch_h1_broker_epoch": touch["known_at"], "h1_low": row["low"], "h1_high": row["high"],
            "confirmed_m15_broker_epoch": delta["epoch"], "confirmation_bos_id": delta["detail"]["object_id"],
            "confirmed_at_utc": None, "state": "EN_ESPERA_PRUEBA_UTC", "entry_authorized": False}


def observed_development(store):
    # Validate the sealed source metadata before loading any candle file.
    store = store.resolve(strict=True)
    if not store.is_relative_to(sealed.LOCAL):
        raise ValueError("Development store outside local lab.")
    with sealed.open_ro(store) as db:
        m = sealed.metadata(db)
        if m.get("capture_id") != FROZEN_DEVELOPMENT_CAPTURE:
            raise ValueError("No other capture may be opened in this development run.")
    with sealed.open_replay(store) as (r, capture):
        opened, resolved, candidates = set(), {}, {}
        def collect(delta, case):
            cid = case["id"]
            stage = delta["stage"]
            if stage == "EN_ESPERA":
                if cid in opened:
                    raise ValueError("Duplicate scenario birth.")
                opened.add(cid)
            elif stage in TERMINAL:
                if cid not in opened or cid in resolved:
                    raise ValueError("Terminal scenario does not match an open case.")
                resolved[cid] = stage
                if stage == "CONFIRMADO":
                    candidates[cid] = candidate(delta, case, r.bars["H1"])
        while r.step(collect) is not None:
            pass
        close = json.loads(r.pause())
        counts = Counter(resolved.values())
        if (close["state_sha256"] != FROZEN_REFERENCE_HASH
                or counts != {"CONFIRMADO":26, "INVALIDADO":40, "SIN_EVIDENCIA":33}
                or len(r.ticks) != 74593
                or opened - set(resolved) != set(r.state["pending"])):
            raise ValueError("Reconciliation against the already-inspected reference failed.")
        identity = {k:capture[k] for k in ("provider", "server", "account_mode", "symbol", "capture_id")}
        return {"source": r.source, "development_identity":identity, "state_sha256": close["state_sha256"],
                "broker_interval":[r.bars["M15"][r.ticks[0]]["open_broker_epoch"],r.ticks[-1]],
                "closed_m15": len(r.ticks),
                "counts": {"born": len(opened), **dict(counts), "pending": len(opened)-len(resolved)},
                "candidates": list(candidates.values()), "historical_attempts": 0}


def synthetic_daybook(signals, tapes, labels=None):
    """One synthetic attempt per day; keep each rejected candidate and reconcile outcomes."""
    selected = daily_selection(signals)
    by_id = {s.case_id: day for day, s in selected.items()}
    if set(tapes) != set(selected):
        raise ValueError("Supply one synthetic tape per selected NY day, no extras.")
    book = []
    for signal in sorted(signals, key=lambda s:(s.confirmed_at, s.case_id)):
        day = by_id.get(signal.case_id)
        if day is None:
            book.append({"case_id": signal.case_id, "selected": False, "state":"NO_SELECCIONADO"})
            continue
        quotes, until, commission = tapes[day]
        sim = simulate(signal, quotes, covered_through=until, commission=commission, lane="SYNTHETIC_LAB_ONLY")
        row = asdict(sim)
        row["net_r"] = str(sim.net_r) if sim.net_r is not None else None
        if sim.possible_net_r is not None:
            row["possible_net_r"] = {k:str(v) for k,v in sim.possible_net_r.items()}
        row.update(selected=True, ny_day=day.isoformat())
        book.append(row)
    if labels is not None:
        # Annotations are delivered only after decisions; never pass them to the selector or solver.
        for row in book:
            if row["case_id"] in labels:
                row["context"] = labels[row["case_id"]]
    outcomes = Counter(row.get("status", row.get("state")) for row in book)
    if len(book) != sum(outcomes.values()) or len(selected) != sum(x["selected"] for x in book):
        raise AssertionError("Synthetic handoff did not reconcile.")
    return {"cases":len(book), "synthetic_attempts":len(selected), "outcomes":dict(outcomes), "ledger":book}



def development_commission():
    config = json.loads(Path(__file__).with_name("costos_desarrollo.json").read_bytes())
    if (config["schema"] != "ict4.costos.desarrollo/1" or config["symbol"] != "EURUSD"
            or config["currency"] != "USD" or config["application"] != "ROUND_TRIP_ONCE"
            or config["provider_tariff_verified"] is not False):
        raise ValueError("Unexpected commission assumption.")
    amount = Fraction(config["commission_per_standard_lot"])
    units = config["units_per_standard_lot"]
    if type(units) is not int or units != 100000 or amount < 0:
        raise ValueError("Invalid lot or commission assumption.")
    # Convert USD per standard lot to 0.00001 USD/EUR quote units per EUR.
    return config, amount / units / Fraction("0.00001")


def demo_fixture():
    def at(day, hour, minute=0, second=0):
        return datetime(2026, 3, day, hour, minute, second, tzinfo=timezone.utc)
    def sig(cid, day):
        return Signal(cid, 1, at(day, 13), at(day, 13, 15), 109910, 110050)
    _, commission = development_commission()
    a, b, c = sig("synthetic-a",10), sig("synthetic-b",10), sig("synthetic-c",11)
    return [b,a,c], {
        at(10,13).date(): ([Quote(at(10,13,15,1),1,109998,109999),
                           Quote(at(10,13,20),2,110203,110204)], at(10,20,1), commission),
        at(11,13).date(): ([Quote(at(11,13,15,1),1,109998,109999), Gap(at(11,13,20))],
                          at(11,20,1), commission),
    }


def station(name, status, outputs, *parents):
    body = {"station":name, "status":status, "parents":[x["receipt_sha256"] for x in parents],
            "outputs":outputs, "entry_authorized":False}
    return {**body, "receipt_sha256":digest(body)}


def intake(path, development):
    root = (LAB / "Recepcion").resolve(strict=True)
    if not root.is_relative_to(LAB):
        raise ValueError("Receipt root escaped private lab.")
    path = path.resolve(strict=True)
    if not path.is_relative_to(root) or path.suffix != ".json":
        raise ValueError("Use a private JSON dossier in Recepcion.")
    d = json.loads(path.read_bytes())
    if d["schema"] != "ict4.piloto.recepcion/1":
        raise ValueError("Unexpected receipt format.")
    start, stop = d["begin_broker_epoch"], d["end_broker_epoch"]
    first, last = development["broker_interval"]
    if type(start) is not int or type(stop) is not int or not first <= start < stop <= last:
        raise ValueError("Do not open dates outside the known development sample.")
    receipts = [Receipt(**{**r,"identity": Identity(**r["identity"])}) for r in d["receipts"]]
    result = triage(receipts, root=root, identity=Identity(**development["development_identity"]),
                    begin=start, end=stop)
    return {**result, "broker_interval":[start,stop], "dossier_sha256":digest(d)}


def coverage_handoff(development):
    report, capture_id = build_report()
    if capture_id != development["development_identity"]["capture_id"]:
        raise ValueError("El registro de cobertura no corresponde a la captura del replay.")
    if report["historical_utc_accredited"] is not False or report["server_calendar_accredited"] is not False:
        raise ValueError("El registro de observaciones no certifica ni reloj ni calendario.")
    first, last = development["broker_interval"]
    if not all(first <= x["left_broker_epoch"] < x["end_broker_epoch"] <= last
               for x in report["intervals"]):
        raise ValueError("Los bordes del registro exceden el replay sellado.")
    return {"inventory_sha256":sha256(encode_report(report)).hexdigest(),
            "inventory_count":report["inventory_count"], "by_observation":report["by_observation"],
            "historical_clock_verified":False, "server_calendar_verified":False}


def assemble(development, dossier=None, coverage=None):
    s0 = station("0_REFERENCIA", "VERIFICADA", development)
    observations = {} if coverage is None else {"coverage_observations":coverage}
    s1 = station("1_DATOS", "PARCIAL_BLOQUEADA_PARA_SIMULACION_REAL",
                 {**observations, "candidates_waiting_for_verified_utc":len(development["candidates"]),
                  "historical_attempts":0, "dossier":dossier,
                  "missing":["UTC_Y_CALENDARIO_DEL_MISMO_SERVIDOR",
                             "BID_ASK_SECUENCIADO_Y_COBERTURA", "TARIFA_TOTAL_ACREDITADA"]}, s0)
    config, units = development_commission()
    lab = synthetic_daybook(*demo_fixture())
    s2 = station("2_SIMULACION", "PARCIAL_CARRIL_SINTETICO",
                 {**lab, "commission_assumption":config, "commission_in_quote_units":str(units)}, s1)
    s3 = station("3_CONGELADO", "BLOQUEADA", {"missing_certified_handoff":s1["receipt_sha256"]}, s1, s2)
    s4 = station("4_FECHAS_INEDITAS", "NO_INICIADA", {"opened":False}, s3)
    s5 = station("5_DECISION", "NO_EMITIDA", {"historical_attempts":0}, s4)
    return {"schema":"ict4.piloto.cadena/1", "mode":"OBSERVE_ONLY_NO_ORDER", "entry_authorized":False,
            "stations":[s0,s1,s2,s3,s4,s5]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("--dossier", type=Path, help="Optional documentary review; never authorizes a simulation.")
    parser.add_argument("--cotejar-cobertura", action="store_true", help="Join the same sealed capture to its private F1 gap inventory.")
    args = parser.parse_args()
    root = sealed.LOCAL.parent.resolve()
    folder = (LAB / "Cadena").resolve()
    if not folder.is_relative_to(root):
        raise ValueError("Unsafe local report folder.")
    development = observed_development(args.store)
    packet = assemble(development, intake(args.dossier, development) if args.dossier else None,
                      coverage_handoff(development) if args.cotejar_cobertura else None)
    folder.mkdir(parents=True, exist_ok=True)
    raw = canonical(packet)+b"\n"
    code = sha256(raw).hexdigest()
    path = folder / f"recibo-{code[:12]}.json"
    private_immutable(path, raw)
    # Immutable result plus a replace-only pointer for the next reviewer.
    pointer = canonical({"file":path.name, "sha256":code})+b"\n"
    with NamedTemporaryFile(dir=folder, delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(pointer)
    try:
        tmp.replace(folder/"ULTIMO.json")
    finally:
        tmp.unlink(missing_ok=True)
    print(json.dumps({"output":path.name,"sha256":code,
                      "stations":[(s["station"],s["status"]) for s in packet["stations"]],
                      "candidates_without_utc":len(packet["stations"][0]["outputs"]["candidates"]),
                      "synthetic":packet["stations"][2]["outputs"]["outcomes"]}))


if __name__ == "__main__":
    main()
