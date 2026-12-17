"""Read-only snapshot adapter for the locally approved ForexClub demo account."""
from __future__ import annotations

import time

from contrato_velas import FRAMES, MODE, PROVIDER, SCHEMA, SERVER, SYMBOL, same_rows, seal

CLOCK_SYMBOLS = ("EURUSD", "GBPUSD")
OFFSETS = (0, 7200, 10800)


def clock_offset(samples, now):
    if len(samples) != 2:
        raise ValueError("El reloj de ForexClub requiere cotizaciones recientes de dos símbolos.")
    inferred = []
    for stamp in samples:
        if type(stamp) is not int:
            raise ValueError("No hay dos cotizaciones válidas para verificar el reloj.")
        hits = [o for o in OFFSETS if -2 <= now - (stamp - o) <= 20]
        if len(hits) != 1:
            raise ValueError("Reloj ForexClub ambiguo o cotización no reciente.")
        inferred.append(hits[0])
    if inferred[0] != inferred[1]:
        raise ValueError("Los dos símbolos no coinciden en el reloj de ForexClub.")
    return inferred[0]


def frame_rows(records, count):
    if records is None or len(records) != count + 1:
        raise ValueError("MT5 no devolvió el número exacto de velas.")
    raw = list(records)
    opens = [int(r["time"]) for r in raw]
    if any(a >= b for a, b in zip(opens, opens[1:])):
        raise ValueError("MT5 devolvió velas fuera de orden o duplicadas.")
    head = opens[-1]
    rows = []
    for index, bar in enumerate(raw[:-1]):
        rows.append({"open_broker_epoch": opens[index], "closed_by_broker_epoch": opens[index+1],
                     **{k: float(bar[k]) for k in ("open", "high", "low", "close")}})
    return head, rows


def snapshot(symbol="EURUSD", count=32, *, demo=None, clock=time.time, revision="unrecorded"):
    if not SYMBOL.fullmatch(symbol) or symbol[:3] not in ("AUD","CAD","CHF","EUR","GBP","JPY","NZD","USD") or symbol[3:] not in ("AUD","CAD","CHF","EUR","GBP","JPY","NZD","USD") or symbol[:3] == symbol[3:] or not 3 <= count <= 100:
        raise ValueError("Usa un par FX de seis letras (sin metales ni índices) y 3 a 100 velas.")
    if demo is None:
        import abrir_mt5 as demo
    mt = demo.mt5
    if not demo.EXE.is_file() or not mt.initialize(str(demo.EXE), timeout=12000):
        raise RuntimeError("ForexClub MT5 no está disponible.")
    try:
        demo.validar_demo(mt.terminal_info(), mt.account_info())
        info = mt.symbol_info(symbol)
        if not info or not info.visible or getattr(info, "name", None) != symbol:
            raise ValueError("El símbolo exacto no está visible en la demo; no se activa ni se sustituye.")
        def read_clock():
            ticks = [mt.symbol_info_tick(s) for s in CLOCK_SYMBOLS]
            sample_time = int(clock())
            obs = [int(t.time) if t else None for t in ticks]
            return sample_time, obs, clock_offset(obs, sample_time)

        cutoff, ticks, offset = read_clock()
        frames = {}
        for frame in FRAMES:
            tf = getattr(mt, "TIMEFRAME_" + frame)
            head, rows = frame_rows(mt.copy_rates_from_pos(symbol, tf, 0, count + 1), count)
            frames[frame] = {"excluded_head_broker_epoch": head,
                             "latest_closed_by_utc_epoch": head - offset, "rows": rows}
        for frame, part in frames.items():
            tf = getattr(mt, "TIMEFRAME_" + frame)
            ending = mt.copy_rates_from_pos(symbol, tf, 0, 1)
            if ending is None or len(ending) != 1 or int(ending[0]["time"]) != part["excluded_head_broker_epoch"]:
                raise ValueError("Cambió una cabeza mientras se leía el corte; se descarta el lote.")
        checked, _, final_offset = read_clock()
        if final_offset != offset or not 0 <= checked - cutoff <= 15:
            raise ValueError("Cambió el reloj o se excedió la ventana de lectura del lote.")
        demo.validar_demo(mt.terminal_info(), mt.account_info())
        payload = {"schema": SCHEMA, "symbol": symbol, "provider": PROVIDER, "broker": "ForexClub",
                   "server": SERVER, "account_mode": "DEMO", "mode": MODE, "entry_authorized": False,
                   "cutoff_utc_epoch": cutoff, "checked_utc_epoch": checked, "source_revision": revision,
                   "clock": {"offset_seconds_observed": offset, "symbols": list(CLOCK_SYMBOLS),
                             "tick_epochs_broker": ticks,
                             "historical_utc_conversion": "NOT_CERTIFIED"},
                   "frames": frames}
        payload["row_sha256"] = same_rows(payload)
        return seal(payload)
    finally:
        mt.shutdown()
