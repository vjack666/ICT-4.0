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


def maximum_rows(mt, symbol, tf, terminal_limit, page_size=5000):
    """Find the last addressable bar, then read through it without gaps in positions."""
    def available(position):
        probe = mt.copy_rates_from_pos(symbol, tf, position, 1)
        if probe is not None:
            return len(probe) == 1
        code, message = mt.last_error()
        if code in (-2, -4):  # Past the addressable range; verify the final boundary below.
            return False
        raise RuntimeError(f"MT5 historical probe failed: {code} {message}")

    found, missing = 0, min(1024, terminal_limit)
    while available(missing):
        found = missing
        if missing == terminal_limit:
            raise ValueError("MT5 exposed a bar past the declared chart limit; report the boundary before proceeding.")
        missing = min(missing * 2, terminal_limit)
    while missing-found > 1:
        test = (found+missing)//2
        if available(test):
            found = test
        else:
            missing = test
    if found < 3:
        raise ValueError("MT5 did not expose enough closed history.")
    pages = []
    for start in range(0, found+1, page_size):
        need = min(page_size, found+1-start)
        page = mt.copy_rates_from_pos(symbol, tf, start, need)
        if page is None or len(page) != need:
            raise RuntimeError(f"MT5 historical page incomplete at position {start}; retry the capture.")
        pages.append(list(page))
    if not available(found) or available(found+1):
        raise RuntimeError("MT5 historical boundary moved during collection; retry the capture.")
    return frame_rows([row for page in reversed(pages) for row in page], found), found+1


def date_range_rows(mt, symbol, tf, first, head, block_seconds=180*86400):
    records = []
    for lo in range(first, head+1, block_seconds):
        hi = min(head,lo+block_seconds-1)
        block = mt.copy_rates_range(symbol,tf,lo,hi)
        if block is None or not len(block):
            raise RuntimeError(f"Historical block {lo}..{hi} unavailable: {mt.last_error()}.")
        if any(not lo<=int(row["time"])<=hi for row in block):
            raise ValueError("MT5 returned bars outside the requested block.")
        records.extend(block)
    if len(records)<4 or int(records[-1]["time"])!=head:
        raise ValueError("Historical request did not end at the verified head.")
    return frame_rows(records,len(records)-1)


def snapshot(symbol="EURUSD", count=32, *, demo=None, clock=time.time, revision="unrecorded", maximum=False, lab_counts=None, history_since=None):
    if not SYMBOL.fullmatch(symbol) or symbol[:3] not in ("AUD","CAD","CHF","EUR","GBP","JPY","NZD","USD") or symbol[3:] not in ("AUD","CAD","CHF","EUR","GBP","JPY","NZD","USD") or symbol[:3] == symbol[3:] or not 3 <= count <= 100:
        raise ValueError("Usa un par FX de seis letras (sin metales ni índices) y 3 a 100 velas.")
    if lab_counts is not None and (maximum or lab_counts.keys()!=FRAMES.keys()
            or any(type(n) is not int or n<3 for n in lab_counts.values())):
        raise ValueError("Invalid lab bar counts.")
    if history_since is not None and (type(history_since) is not int or history_since<=0
            or maximum or lab_counts is not None):
        raise ValueError("Invalid historical date span.")
    if demo is None:
        import abrir_mt5 as demo
    mt = demo.mt5
    if not demo.EXE.is_file() or not mt.initialize(str(demo.EXE), timeout=12000):
        raise RuntimeError("ForexClub MT5 no está disponible.")
    try:
        terminal=mt.terminal_info()
        demo.validar_demo(terminal, mt.account_info())
        if maximum and (type(terminal.maxbars) is not int or terminal.maxbars < 4):
            raise ValueError("MT5 did not publish a valid history limit.")
        info = mt.symbol_info(symbol)
        if not info or getattr(info, "name", None) != symbol or (history_since is None and not info.visible):
            raise ValueError("El símbolo exacto no está visible en la demo; no se activa ni se sustituye.")
        def read_clock():
            ticks = [mt.symbol_info_tick(s) for s in CLOCK_SYMBOLS]
            sample_time = int(clock())
            obs = [int(t.time) if t else None for t in ticks]
            return sample_time, obs, clock_offset(obs, sample_time)

        cutoff, ticks, offset = read_clock()
        frames = {}
        limits = {}
        for frame in FRAMES:
            tf = getattr(mt, "TIMEFRAME_" + frame)
            if history_since is not None:
                current = mt.copy_rates_from_pos(symbol, tf, 0, 1)
                if current is None or len(current)!=1:
                    raise RuntimeError(f"{frame}: MT5 did not expose the open head.")
                current_head = int(current[0]["time"])
                head, rows = date_range_rows(mt,symbol,tf,history_since,current_head)
                limits[frame] = {"closed_available":len(rows), "first_broker_epoch":rows[0]["open_broker_epoch"],
                                 "requested_start_epoch":history_since,
                                 "starts_within_5_days":rows[0]["open_broker_epoch"]-history_since<=5*86400}
            elif maximum:
                (head, rows), first_unavailable = maximum_rows(mt, symbol, tf, terminal.maxbars)
                limits[frame] = {"closed_available": len(rows), "first_unavailable_position": first_unavailable}
            else:
                requested = count if lab_counts is None else lab_counts[frame]
                head, rows = frame_rows(mt.copy_rates_from_pos(symbol, tf, 0, requested + 1), requested)
            frames[frame] = {"excluded_head_broker_epoch": head,
                             "latest_closed_by_utc_epoch": head - offset, "rows": rows}
        for frame, part in frames.items():
            tf = getattr(mt, "TIMEFRAME_" + frame)
            ending = mt.copy_rates_from_pos(symbol, tf, 0, 1)
            if ending is None or len(ending) != 1 or int(ending[0]["time"]) != part["excluded_head_broker_epoch"]:
                raise ValueError("Cambió una cabeza mientras se leía el corte; se descarta el lote.")
        checked, final_ticks, final_offset = read_clock()
        extended = maximum or lab_counts is not None or history_since is not None
        if final_offset != offset or not 0 <= checked - cutoff or (not extended and checked-cutoff>15):
            raise ValueError("Cambió el reloj o se excedió la ventana de lectura del lote.")
        demo.validar_demo(mt.terminal_info(), mt.account_info())
        if extended:
            # The same heads and clock were rechecked. Record the final observed cutoff,
            # rather than pretending all historical data were retrieved at the first tick.
            cutoff, ticks = checked, final_ticks
        payload = {"schema": SCHEMA, "symbol": symbol, "provider": PROVIDER, "broker": "ForexClub",
                   "server": SERVER, "account_mode": "DEMO", "mode": MODE, "entry_authorized": False,
                   "cutoff_utc_epoch": cutoff, "checked_utc_epoch": checked, "source_revision": revision,
                   "clock": {"offset_seconds_observed": offset, "symbols": list(CLOCK_SYMBOLS),
                             "tick_epochs_broker": ticks,
                             "historical_utc_conversion": "NOT_CERTIFIED"},
                   "frames": frames}
        if maximum:
            payload["history_limits"] = {"terminal_maxbars": terminal.maxbars, "frames": limits}
        if history_since is not None:
            payload["history_limits"] = {"state":"DATE_RANGE_AS_RETURNED","requested_start_epoch":history_since,
                                         "frames":limits}
        if lab_counts is not None:
            payload["history_limits"] = {"state":"LOWER_BOUND_ONLY","closed_captured":lab_counts}
        payload["row_sha256"] = same_rows(payload)
        return seal(payload)
    finally:
        mt.shutdown()
