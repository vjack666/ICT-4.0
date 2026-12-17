"""The one canonical input shared by ICT4 consumers; no terminal dependency."""
from __future__ import annotations

import hashlib
import json
import math
import re

SCHEMA = "ict4.ohlc/1"
MODE = "OBSERVE_ONLY_NO_ORDER"
PROVIDER = "MetaTrader5"
SERVER = "ForexClub-MT5 Demo Server"
FRAMES = {"D1": 86400, "H4": 14400, "H1": 3600, "M15": 900}
SYMBOL = re.compile(r"[A-Z]{6}")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def sha(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def same_rows(capture):
    return {frame: sha(capture["frames"][frame]["rows"]) for frame in FRAMES}


def seal(payload):
    item = dict(payload)
    item["capture_id"] = "fxc-" + sha(item)
    return validate(item)


def validate(capture):
    if (capture.get("schema") != SCHEMA or capture.get("broker") != "ForexClub"
            or capture.get("provider") != PROVIDER or capture.get("server") != SERVER
            or capture.get("account_mode") != "DEMO" or capture.get("mode") != MODE
            or capture.get("entry_authorized") is not False or not SYMBOL.fullmatch(capture.get("symbol", ""))
            or set(capture.get("frames", {})) != FRAMES.keys()
            or set(capture.get("row_sha256", {})) != FRAMES.keys()):
        raise ValueError("Captura fuera del contrato de ForexClub demo.")
    cutoff = capture["cutoff_utc_epoch"]
    offset = capture["clock"]["offset_seconds_observed"]
    if type(cutoff) is not int or offset not in (0, 7200, 10800):
        raise ValueError("El reloj no está acreditado para esta captura.")
    for frame, part in capture["frames"].items():
        rows = part["rows"]
        head = part["excluded_head_broker_epoch"]
        if type(head) is not int or head - offset > cutoff or len(rows) < 3:
            raise ValueError(f"{frame}: cabeza futura o muestra insuficiente.")
        if cutoff - (head - offset) >= FRAMES[frame]:
            raise ValueError(f"{frame}: cabeza desactualizada.")
        previous = 0
        for pos, row in enumerate(rows):
            opened = row["open_broker_epoch"]
            next_open = (rows[pos + 1]["open_broker_epoch"] if pos + 1 < len(rows) else head)
            values = [row[k] for k in ("low", "open", "close", "high")]
            if (type(opened) is not int or not previous < opened < next_open <= head
                    or row["closed_by_broker_epoch"] != next_open
                    or not all(type(v) in (float, int) and math.isfinite(v) and v > 0 for v in values)
                    or not values[0] <= min(values[1:3]) <= max(values[1:3]) <= values[3]):
                raise ValueError(f"{frame}: fila inválida o vela abierta.")
            previous = opened
        if part["latest_closed_by_utc_epoch"] != head - offset:
            raise ValueError(f"{frame}: límite de cierre no concilia con el reloj observado.")
    if capture["row_sha256"] != same_rows(capture):
        raise ValueError("Las velas cambiaron desde que se selló la captura.")
    payload = {key: value for key, value in capture.items() if key != "capture_id"}
    if capture.get("capture_id") != "fxc-" + sha(payload):
        raise ValueError("La identidad de captura no coincide.")
    return capture
