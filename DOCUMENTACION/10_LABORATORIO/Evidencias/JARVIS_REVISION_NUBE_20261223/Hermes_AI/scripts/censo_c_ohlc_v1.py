#!/usr/bin/env python3
"""C — Primeras visitas con OHLC de vela M15 (GBPUSD, 2024-2025).

Lee V1 (mode=ro) para SWING + LIQUIDEZ y FVG, y el OHLC M15 del paquete
Auditoria_OHLCV (misma captura, reconciliado 1:1 con los CANDLE de V1).
No escribe en los almacenes. Salidas: recibos/c_v1_resultados.json/.txt/.jsonl
"""
import os, json, csv, io, zipfile, hashlib, sqlite3, datetime as dt, bisect, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V1 = os.path.abspath(os.path.join(BASE, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3"))
OHLCV_ZIP = os.path.abspath(os.path.join(BASE, "..", "..", "Auditoria_OHLCV",
                                        "ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip"))
OUT_JSON = os.path.join(BASE, "recibos", "c_v1_resultados.json")
OUT_TXT = os.path.join(BASE, "recibos", "c_v1_resultados.txt")
OUT_JSONL = os.path.join(BASE, "recibos", "c_v1_ventanas.jsonl")

START = dt.datetime(2024, 1, 16, tzinfo=dt.UTC)
END = dt.datetime(2025, 12, 31, 23, 59, 59, tzinfo=dt.UTC)
WINDOW_OPEN_HOUR = 8
EXPECTED_CANDLES = 16
PREVISTAS = {"TOCADO", "BARRIDA", "TOMADA"}


def ep(d):
    return int(d.timestamp())


def load_ohlc_m15():
    with zipfile.ZipFile(OHLCV_ZIP) as f:
        raw = f.read("CSV/GBPUSD/M15_OHLCV.csv")
    rows = []
    for x in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig")):
        e = int(x["open_broker_epoch"])
        if START.timestamp() <= e <= END.timestamp():
            rows.append((e, float(x["open"]), float(x["high"]), float(x["low"]), float(x["close"])))
    rows.sort()
    return rows


def load_v1():
    con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
    cur = con.cursor()
    swings = []
    for oid, frame, level, direction, avail in cur.execute(
        "select object_id, frame, json_extract(body,'$.payload.level'), "
        "json_extract(body,'$.payload.direction'), json_extract(body,'$.available_at') "
        "from events where kind='SWING' and json_extract(body,'$.payload.level') is not null"
    ):
        swings.append({"id": oid, "frame": frame, "price": float(level), "direction": direction,
                       "avail": int(avail)})
    liq_parent = {}
    for oid, parent, avail in cur.execute(
        "select object_id, json_extract(body,'$.parent_id'), json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_CREATED' and json_extract(body,'$.payload.type')='LIQUIDEZ' "
        "and json_extract(body,'$.parent_id') is not null"
    ):
        liq_parent[oid] = (parent, int(avail))
    states = {}
    for oid, state, avail in cur.execute(
        "select object_id, json_extract(body,'$.payload.state'), json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_STATE'"
    ):
        states.setdefault(oid, []).append((int(avail), state))
    for oid, (parent, avail) in liq_parent.items():
        states.setdefault(oid, []).append((avail, "ACTIVE"))
    by_parent = {}
    for oid, (parent, avail) in liq_parent.items():
        by_parent.setdefault(parent, []).append(oid)
    for s in swings:
        s["sustituidas_at"] = None
        s["visita_previa_at"] = None
        for oid in by_parent.get(s["id"], []):
            for t, st in sorted(states.get(oid, [])):
                if st == "SUSTITUIDA" and s["sustituidas_at"] is None:
                    s["sustituidas_at"] = t
                if st in PREVISTAS and s["visita_previa_at"] is None:
                    s["visita_previa_at"] = t
    fvgs = []
    for oid, frame, hi, lo, avail in cur.execute(
        "select object_id, frame, json_extract(body,'$.payload.high'), "
        "json_extract(body,'$.payload.low'), json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_CREATED' and json_extract(body,'$.payload.type')='FVG' "
        "and json_extract(body,'$.payload.high') is not null and json_extract(body,'$.payload.low') is not null"
    ):
        fvgs.append({"id": oid, "frame": frame, "high": float(hi), "low": float(lo), "avail": int(avail)})
    fvgs_states = {}
    for oid, state, avail in cur.execute(
        "select object_id, json_extract(body,'$.payload.state'), json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_STATE'"
    ):
        fvgs_states.setdefault(oid, []).append((int(avail), state))
    for f in fvgs:
        f["sustituidas_at"] = None
        for t, st in sorted(fvgs_states.get(f["id"], [])):
            if st == "SUSTITUIDA" and f["sustituidas_at"] is None:
                f["sustituidas_at"] = t
    con.close()
    return swings, fvgs


def build_windows():
    windows = []
    d = START
    while d <= END:
        if d.weekday() < 5:
            opens = [ep(d.replace(hour=WINDOW_OPEN_HOUR) + dt.timedelta(minutes=15 * k))
                     for k in range(EXPECTED_CANDLES)]
            windows.append({"date": d.date().isoformat(), "open": opens[0],
                            "candle_opens": opens, "close": opens[-1] + 15 * 60})
        d += dt.timedelta(days=1)
    return windows


def first_candle(candles, price):
    for i, c in enumerate(candles):
        if c[3] <= price <= c[2]:
            return i
    return None


def jump_skip(candles, price, prev_close):
    """Primera vela no contiene el precio y el salto de apertura lo cruza."""
    if candles[0][3] <= price <= candles[0][2]:
        return False
    op = candles[0][1]
    return (op - price) * (prev_close - price) < 0


def main():
    t0 = time.time()
    candles = load_ohlc_m15()
    by_day = {}
    for c in candles:
        day = dt.datetime.fromtimestamp(c[0], dt.UTC).date().isoformat()
        by_day.setdefault(day, []).append(c)
    swings, fvgs = load_v1()

    windows = build_windows()
    swings.sort(key=lambda s: s["avail"])
    fvgs.sort(key=lambda f: f["avail"])
    sust = sorted([(s["sustituidas_at"], s["id"]) for s in swings if s["sustituidas_at"] is not None])
    fvgs_sust = sorted([(f["sustituidas_at"], f["id"]) for f in fvgs if f["sustituidas_at"] is not None])

    out_rows = []
    agg = {k: 0 for k in ["ventanas_previstas", "válidas", "con_primera_visita", "con_empate",
                         "sin_contacto", "sin_niveles_elegibles", "cobertura_insuficiente",
                         "con_salto_en_apertura", "con_visita_previa", "con_zona_fvg",
                         "niveles_frozen_total", "niveles_dinamicos_total", "zonas_fvg_vistas"]}
    avails = [s["avail"] for s in swings]
    ordered_days = sorted(by_day)
    prev_close_by_day = {day: by_day[ordered_days[i - 1]][-1][4] if i > 0 else None
                        for i, day in enumerate(ordered_days)}
    si = fi = sust_i = fvgs_sust_i = 0
    active, replaced, factive, freplaced = [], set(), [], set()

    for w in windows:
        while si < len(swings) and swings[si]["avail"] <= w["open"]:
            active.append(swings[si]); si += 1
        while fi < len(fvgs) and fvgs[fi]["avail"] <= w["open"]:
            factive.append(fvgs[fi]); fi += 1
        while sust_i < len(sust) and sust[sust_i][0] <= w["open"]:
            replaced.add(sust[sust_i][1]); sust_i += 1
        while fvgs_sust_i < len(fvgs_sust) and fvgs_sust[fvgs_sust_i][0] <= w["open"]:
            freplaced.add(fvgs_sust[fvgs_sust_i][1]); fvgs_sust_i += 1

        day_candles = by_day.get(w["date"], [])
        cmap = {c[0]: c for c in day_candles}
        candles = [cmap.get(o) for o in w["candle_opens"]]
        row = {"window_id": f"{w['date']}T0800", "date": w["date"], "open_epoch": w["open"],
               "candles_expected": EXPECTED_CANDLES,
               "candles_found": sum(c is not None for c in candles),
               "status": None, "first_visit": [], "first_visit_count": 0, "empate": False,
               "skipped_at_open": [], "visita_previa_count": 0, "niveles_frozen": 0,
               "niveles_dinamicos": 0, "zona_fvg_primera": [], "zona_fvg_count": 0,
               "niveles_visitados_total": 0}
        if not all(c is not None for c in candles):
            row["status"] = "cobertura_insuficiente"
            agg["cobertura_insuficiente"] += 1
            out_rows.append(row)
            continue
        cl = candles
        lo_min = min(c[3] for c in cl); hi_max = max(c[2] for c in cl)
        row["status"] = "válida"

        cands = [s for s in active if s["id"] not in replaced and lo_min <= s["price"] <= hi_max]
        row["niveles_frozen"] = len(cands)
        row["niveles_dinamicos"] = (bisect.bisect_right(avails, w["close"] - 1)
                                   - bisect.bisect_right(avails, w["open"]))
        agg["niveles_frozen_total"] += len(cands)
        agg["niveles_dinamicos_total"] += row["niveles_dinamicos"]

        first_idx = {}
        skipped = []
        prev_close = prev_close_by_day.get(w["date"])
        for s in cands:
            idx = first_candle(cl, s["price"])
            if idx is None:
                continue
            if idx == 0:
                first_idx.setdefault(0, []).append(s)
            else:
                if prev_close is not None and jump_skip(cl, s["price"], prev_close):
                    skipped.append(s)
                else:
                    first_idx.setdefault(idx, []).append(s)
        if first_idx:
            minidx = min(first_idx)
            group = first_idx[minidx]
            row["first_visit"] = [{"level_id": s["id"], "frame": s["frame"], "price": s["price"],
                                  "candle_index": minidx, "candle_open_epoch": cl[minidx][0],
                                  "tie": len(group) > 1,
                                  "visita_previa": s["visita_previa_at"] is not None}
                                 for s in group]
            row["first_visit_count"] = len(group)
            row["empate"] = len(group) > 1
            row["visita_previa_count"] = sum(1 for s in group if s["visita_previa_at"] is not None)
            row["niveles_visitados_total"] = len(first_idx)
            agg["con_primera_visita"] += 1
            if len(group) > 1:
                agg["con_empate"] += 1
            if skipped:
                row["skipped_at_open"] = [{"level_id": s["id"], "price": s["price"]} for s in skipped]
                agg["con_salto_en_apertura"] += 1
            if row["visita_previa_count"]:
                agg["con_visita_previa"] += 1
        else:
            row["status"] = "sin_contacto" if cands else "sin_niveles_elegibles"
            agg["sin_contacto" if cands else "sin_niveles_elegibles"] += 1

        fcands = [f for f in factive if f["id"] not in freplaced and f["low"] <= hi_max and f["high"] >= lo_min]
        ffirst = {}
        for f in fcands:
            idx = first_candle(cl, (f["low"] + f["high"]) / 2)
            if idx is None:
                for i, c in enumerate(cl):
                    if c[3] <= f["high"] and c[2] >= f["low"]:
                        idx = i; break
            if idx is not None:
                ffirst.setdefault(idx, []).append(f)
        if ffirst:
            mi = min(ffirst)
            row["zona_fvg_primera"] = [{"zone_id": f["id"], "frame": f["frame"],
                                       "high": f["high"], "low": f["low"], "candle_index": mi}
                                      for f in ffirst[mi]]
            row["zona_fvg_count"] = len(ffirst[mi])
            agg["con_zona_fvg"] += 1
            agg["zonas_fvg_vistas"] += len(ffirst[mi])

        out_rows.append(row)

    agg["ventanas_previstas"] = len(windows)
    agg["válidas"] = sum(1 for r in out_rows if r["candles_found"] == EXPECTED_CANDLES)
    with open(OUT_JSONL, "w", encoding="utf-8") as fh:
        for r in out_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    canon = json.dumps({"agg": agg, "n_rows": len(out_rows)}, sort_keys=True, ensure_ascii=False)
    h = hashlib.sha256(canon.encode()).hexdigest()
    res = {"experimento": "C — primeras visitas con OHLC de vela M15",
           "diseno": "C-OHLC-20261222-v1", "generado_utc": dt.datetime.now(dt.UTC).isoformat(),
           "agregados": agg, "filas": len(out_rows), "huella_ajustes": h,
           "algoritmo": "swing+liquidez congelado por ventana; OHLC_VELA; primera vela con contacto; empate por vela",
           "segundos": round(time.time() - t0, 2)}
    json.dump(res, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("C — primeras visitas con OHLC de vela M15 (GBPUSD 2024-2025)\n")
        fh.write("diseno: C-OHLC-20261222-v1\nfilas: %d\n" % len(out_rows))
        for k in sorted(agg):
            fh.write(f"{k}: {agg[k]}\n")
        fh.write(f"huella_ajustes: {h}\n")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()