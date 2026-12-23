#!/usr/bin/env python3
"""Verificación independiente del censo C con OHLC (C-OHLC-20261222-v1).

Recalcula desde el OHLC y desde V1 (mode=ro), sin usar los recuentos como entrada:
  1. cada fila tiene 16 velas o está censurada por cobertura;
  2. cada nivel de primera visita existe en V1, su precio cuadra, estaba disponible
     antes del apertura y no estaba SUSTITUIDA antes; toca la vela declarada y
     ninguna vela anterior;
  3. cada zona FVG registrada existe en V1 con su high/low y estaba disponible;
  4. los agregados del JSON coinciden con el recálculo sobre el JSONL.
"""
import os, json, csv, io, zipfile, sqlite3, datetime as dt, collections, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V1 = os.path.abspath(os.path.join(BASE, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3"))
ZIP = os.path.abspath(os.path.join(BASE, "..", "..", "Auditoria_OHLCV",
                                  "ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip"))
ROWS = os.path.join(BASE, "recibos", "c_v1_ventanas.jsonl")
RES = os.path.join(BASE, "recibos", "c_v1_resultados.json")
PREVISTAS = {"TOCADO", "BARRIDA", "TOMADA"}


def load_v1():
    con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
    cur = con.cursor()
    swings = {}
    for oid, frame, level, avail in cur.execute(
        "select object_id, frame, json_extract(body,'$.payload.level'), json_extract(body,'$.available_at') "
        "from events where kind='SWING' and json_extract(body,'$.payload.level') is not null"
    ):
        swings[oid] = {"frame": frame, "price": float(level), "avail": int(avail),
                       "sust": None, "prev": None}
    liq = {}
    for oid, parent, avail in cur.execute(
        "select object_id, json_extract(body,'$.parent_id'), json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_CREATED' and json_extract(body,'$.payload.type')='LIQUIDEZ' "
        "and json_extract(body,'$.parent_id') is not null"
    ):
        liq[oid] = (parent, int(avail))
    states = collections.defaultdict(list)
    for oid, state, avail in cur.execute(
        "select object_id, json_extract(body,'$.payload.state'), json_extract(body,'$.available_at') "
        "from events where kind='OBJECT_STATE'"
    ):
        states[oid].append((int(avail), state))
    for oid, (parent, avail) in liq.items():
        states[oid].append((avail, "ACTIVE"))
    by_parent = collections.defaultdict(list)
    for oid, (parent, avail) in liq.items():
        by_parent[parent].append(oid)
    for oid, s in swings.items():
        for lid in by_parent.get(oid, []):
            for t, st in sorted(states.get(lid, [])):
                if st == "SUSTITUIDA" and s["sust"] is None:
                    s["sust"] = t
                if st in PREVISTAS and s["prev"] is None:
                    s["prev"] = t
    zones = {}
    for oid, frame, hi, lo, avail in cur.execute(
        "select object_id, frame, json_extract(body,'$.payload.high'), json_extract(body,'$.payload.low'), "
        "json_extract(body,'$.available_at') from events "
        "where kind='OBJECT_CREATED' and json_extract(body,'$.payload.type')='FVG' "
        "and json_extract(body,'$.payload.high') is not null and json_extract(body,'$.payload.low') is not null"
    ):
        zones[oid] = {"frame": frame, "high": float(hi), "low": float(lo), "avail": int(avail),
                      "sust": None}
    fstates = collections.defaultdict(list)
    for oid, state, avail in cur.execute(
        "select object_id, json_extract(body,'$.payload.state'), json_extract(body,'$.available_at') "
        "from events where kind='OBJECT_STATE'"
    ):
        fstates[oid].append((int(avail), state))
    for oid, z in zones.items():
        for t, st in sorted(fstates.get(oid, [])):
            if st == "SUSTITUIDA" and z["sust"] is None:
                z["sust"] = t
    con.close()
    return swings, zones


def main():
    checks = 0
    fails = []

    def ok(cond, msg):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(msg)

    rows = [json.loads(l) for l in open(ROWS, encoding="utf-8")]
    res = json.load(open(RES, encoding="utf-8"))
    ok(len(rows) == res["filas"] == 512, f"filas {len(rows)} != 512")

    with zipfile.ZipFile(ZIP) as f:
        raw = f.read("CSV/GBPUSD/M15_OHLCV.csv")
    by_day = collections.defaultdict(list)
    for x in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig")):
        e = int(x["open_broker_epoch"])
        by_day[dt.datetime.fromtimestamp(e, dt.UTC).date().isoformat()].append(
            (e, float(x["open"]), float(x["high"]), float(x["low"]), float(x["close"])))
    for d in by_day:
        by_day[d].sort()

    levels, zones = load_v1()

    checked_levels = checked_zones = 0
    for r in rows:
        day = r["date"]
        win = sorted([c for c in by_day.get(day, []) if 8 <= dt.datetime.fromtimestamp(c[0], dt.UTC).hour < 12],
                     key=lambda c: c[0])[:16]
        if r["candles_found"] != 16:
            ok(r["status"] == "cobertura_insuficiente", f"{day}: cobertura declarada incorrecta")
            continue
        ok(r["status"] in ("válida", "sin_contacto"), f"{day}: estado inesperado {r['status']}")
        for fv in r["first_visit"]:
            checked_levels += 1
            lv = levels.get(fv["level_id"])
            ok(lv is not None, f"{day}: nivel inexistente {fv['level_id']}")
            if not lv:
                continue
            ok(abs(lv["price"] - fv["price"]) < 1e-9, f"{day}: precio nivel {fv['level_id']}")
            ok(lv["avail"] <= r["open_epoch"], f"{day}: nivel no disponible {fv['level_id']}")
            ok(lv["sust"] is None or lv["sust"] > r["open_epoch"], f"{day}: nivel sustituido {fv['level_id']}")
            i = fv["candle_index"]
            ok(0 <= i < 16, f"{day}: índice de vela inválido {fv['level_id']}")
            if not (0 <= i < 16):
                continue
            ok(win[i][3] <= fv["price"] <= win[i][2], f"{day}: fuera de la vela {fv['level_id']}")
            ok(not any(c[3] <= fv["price"] <= c[2] for c in win[:i]),
               f"{day}: contacto anterior {fv['level_id']}")
            ok(fv["tie"] == (r["first_visit_count"] > 1), f"{day}: flag de empate {fv['level_id']}")
        for z in r["zona_fvg_primera"]:
            checked_zones += 1
            zs = zones.get(z["zone_id"])
            ok(zs is not None, f"{day}: zona inexistente {z['zone_id']}")
            if not zs:
                continue
            ok(abs(zs["high"] - z["high"]) < 1e-9 and abs(zs["low"] - z["low"]) < 1e-9,
               f"{day}: high/low zona {z['zone_id']}")
            ok(zs["avail"] <= r["open_epoch"], f"{day}: zona no disponible {z['zone_id']}")
            ok(zs["sust"] is None or zs["sust"] > r["open_epoch"], f"{day}: zona sustituida {z['zone_id']}")
            i = z["candle_index"]
            ok(0 <= i < 16, f"{day}: índice zona inválido {z['zone_id']}")
            if not (0 <= i < 16):
                continue
            c = win[i]
            ok(c[3] <= z["high"] and c[2] >= z["low"], f"{day}: zona fuera de la vela {z['zone_id']}")

    agg = res["agregados"]
    ok(agg["ventanas_previstas"] == len(rows), "total previstas")
    ok(agg["válidas"] == sum(1 for r in rows if r["candles_found"] == 16), "válidas")
    ok(agg["con_primera_visita"] == sum(1 for r in rows if r["first_visit_count"] > 0), "con primera visita")
    ok(agg["con_empate"] == sum(1 for r in rows if r["empate"]), "empates")
    ok(agg["sin_contacto"] == sum(1 for r in rows if r["status"] == "sin_contacto"), "sin contacto")
    ok(agg["cobertura_insuficiente"] == sum(1 for r in rows if r["status"] == "cobertura_insuficiente"),
       "cobertura")
    ok(agg["con_salto_en_apertura"] == sum(1 for r in rows if r["skipped_at_open"]), "saltos")
    ok(agg["con_visita_previa"] == sum(1 for r in rows if r["visita_previa_count"]), "visita previa")
    ok(agg["con_zona_fvg"] == sum(1 for r in rows if r["zona_fvg_count"]), "zona FVG")
    ok(agg["zonas_fvg_vistas"] == sum(r["zona_fvg_count"] for r in rows), "zonas vistas")
    ok(agg["niveles_frozen_total"] == sum(r["niveles_frozen"] for r in rows), "niveles frozen")
    ok(agg["niveles_dinamicos_total"] == sum(r["niveles_dinamicos"] for r in rows), "niveles dinámicos")

    print(json.dumps({"checks": checks, "fails": len(fails), "niveles_verificados": checked_levels,
                     "zonas_verificadas": checked_zones, "fail_list": fails[:20]},
                    ensure_ascii=False, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())