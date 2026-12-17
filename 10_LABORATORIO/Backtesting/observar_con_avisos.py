"""Keep replay running across identified data gaps without promoting them to evidence."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from certificar_memoria import FRAMES, LOCAL, build_report, metadata, open_ro, read, save


def observe(capture, database, inventory):
    manifest = metadata(database)
    if any(manifest[k] != capture[k] for k in ("capture_id", "symbol", "row_sha256")):
        raise ValueError("El replay y las velas no pertenecen a la misma captura.")
    source = {f: capture["frames"][f]["rows"] for f in FRAMES}
    cursor = dict.fromkeys(FRAMES, 0)
    counts = {f: Counter() for f in FRAMES}
    nominal = {f: [] for f in FRAMES}
    for f, rows in source.items():
        nominal[f] = sorted(r["open_broker_epoch"] + FRAMES[f] for r in rows
                            if r["closed_by_broker_epoch"] > r["open_broker_epoch"] + FRAMES[f])
    trace = sha256()
    for body, in database.execute("SELECT body FROM events ORDER BY seq"):
        trace.update(body.encode() + b"\n")
        event = json.loads(body)
        f = event["frame"]
        if event["kind"] == "CANDLE":
            i = cursor[f]
            if i >= len(source[f]):
                raise ValueError("El replay tiene una vela extra.")
            row = source[f][i]
            if (event["source_open"], event["available_at"], event["payload"]["close"]) != (
                row["open_broker_epoch"], row["closed_by_broker_epoch"], row["close"]
            ):
                raise ValueError("El replay no conserva la vela ni su hora observable.")
            cursor[f] += 1
        elif event["kind"] == "SCENARIO":
            state = event["payload"]["state"]
            counts[f][state] += 1
            j = bisect_right(nominal[f], event["origin_time"])
            if state == "CONFIRMADO_OBSERVACION":
                if j < len(nominal[f]) and nominal[f][j] <= event["source_open"]:
                    raise ValueError("Caso confirmado a través de un hueco.")
                if j:
                    counts[f]["confirmados_con_historia_previa_con_huecos"] += 1
    if trace.hexdigest() != manifest["event_sha256"] or any(cursor[f] != len(source[f]) for f in FRAMES):
        raise ValueError("El replay no conserva el registro sellado completo.")
    return {
        "symbol": capture["symbol"], "capture_id": capture["capture_id"],
        "event_sha256": manifest["event_sha256"],
        "frames": {f: {
            "use": "OBSERVACION_CON_AVISOS" if inventory[f]["quarantined"] else "OBSERVACION",
            "candles_in_replay": cursor[f],
            "candles_unaccredited_but_visible": inventory[f]["quarantined"],
            "alerts": [{**g, "action": "CONTINUAR_SIN_INFERIR_RESULTADOS_DENTRO_DEL_HUECO"}
                       for g in inventory[f]["gaps"]],
            "higher_frame_warnings": inventory[f]["mismatch_or_incomplete"],
            "scenario_counts": dict(counts[f]),
        } for f in FRAMES},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--par", nargs=2, metavar=("CAPTURA", "BASE"), action="append", required=True)
    args = parser.parse_args()
    captures = [read(Path(c)) for c, _ in args.par]
    if len({c["symbol"] for c in captures}) != len(captures):
        parser.error("Usa una captura por par.")
    inventory = build_report(captures)
    reviews = []
    for capture, (_, raw_path) in zip(captures, args.par):
        path = Path(raw_path).resolve(strict=True)
        if path.suffix != ".sqlite3" or not path.is_relative_to(LOCAL):
            parser.error("Solo bases selladas del laboratorio local.")
        with open_ro(path) as database:
            reviews.append(observe(capture, database, inventory["reports"][capture["symbol"]]))
    result = {"schema": "ict4.replay_with_alerts/1", "entry_authorized": False,
              "can_continue": True, "calendar_certified": False, "reports": reviews}
    print(save(result, "replay-con-avisos"))
    print(json.dumps({r["symbol"]: {f: [v["candles_in_replay"], v["candles_unaccredited_but_visible"],
                                      v["scenario_counts"].get("confirmados_con_historia_previa_con_huecos", 0)]
                                   for f, v in r["frames"].items()} for r in reviews}))


if __name__ == "__main__":
    main()
