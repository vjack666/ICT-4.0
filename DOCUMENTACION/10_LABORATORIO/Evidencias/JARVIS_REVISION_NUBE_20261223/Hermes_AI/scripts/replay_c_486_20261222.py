"""Replay offline de C — 486 ventanas empatadas (sin MT5, sin re-ejecución de C).

Lee el recibo sellado orden_intravela_c_ticks_forexclub.json y el OHLCV M15 autorizado del zip.
Recalcula: unicidad de ventana, shift 0, conteo de precios distintos, orden de primer toque
(strict vs partial por ms estrictamente crecientes), contención en high/low de la vela y el
registro de primer nivel tal como viene en el recibo. No abre MT5 ni re-ejecuta el censo.
"""
import csv, hashlib, io, json, pathlib, zipfile, collections

BASE = pathlib.Path(__file__).resolve().parents[1]
LAB = BASE
ROOT = pathlib.Path.home() / "Desktop" / "ICT 4.0"
RECIBO = LAB / "recibos" / "orden_intravela_c_ticks_forexclub.json"
ZIP = ROOT / "10_LABORATORIO" / "Backtesting" / "Local" / "Auditoria_OHLCV" / \
    "ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip"
ESPERADO_SHA = "3f5c20e00f341b0f7c64addf73d300440834d2e86800c1d000c8e606dbc5dda7"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    b = RECIBO.read_bytes()
    assert sha(b) == ESPERADO_SHA, "el recibo C no coincide con su huella"
    d = json.loads(b)
    res = d["results"]
    ohlc = {}
    with zipfile.ZipFile(ZIP) as z:
        for row in csv.DictReader(io.TextIOWrapper(z.open("CSV/GBPUSD/M15_OHLCV.csv"), "utf-8-sig")):
            ohlc[int(row["open_broker_epoch"])] = row

    bad_shift = bad_unique = bad_dist = bad_verdict = bad_ohlc = 0
    seen = set()
    for r in res:
        t = r["candle_broker_epoch"]
        if t in seen:
            bad_unique += 1
        seen.add(t)
        if r["shift_seconds"] != 0:
            bad_shift += 1
        order = r["first_touch_order_price_1e5_ms_from_candle"]
        prices = [x[0] for x in order]
        ms = [x[1] for x in order]
        if len(set(prices)) != r["distinct_prices"]:
            bad_dist += 1
        strict = all(ms[i] < ms[i + 1] for i in range(len(ms) - 1))
        if (strict and r["verdict"] != "strict_order") or ((not strict) and r["verdict"] != "partial_tie"):
            bad_verdict += 1
        o = ohlc.get(t)
        if o is None:
            bad_ohlc += 1
            continue
        lo, hi = float(o["low"]) * 100000, float(o["high"]) * 100000
        if any(p < lo - 1e-9 or p > hi + 1e-9 for p in prices):
            bad_ohlc += 1

    out = {
        "version": "REPLAY_C_486_20261222",
        "recibo_sha256": sha(b),
        "ventanas": len(res),
        "ventanas_unicas": len(seen),
        "shift_no_cero": bad_shift,
        "ventanas_repetidas": bad_unique,
        "precios_distintos_incorrectos": bad_dist,
        "veredictos_recalculados_incorrectos": bad_verdict,
        "fuera_del_ohlc_vela": bad_ohlc,
        "recalculado": {"strict_order": sum(1 for r in res if r["verdict"] == "strict_order"),
                        "partial_tie": sum(1 for r in res if r["verdict"] == "partial_tie")},
        "recibo_first_level_result": d["first_level_result"],
        "nota": "El recibo no documenta la regla del primer nivel único/empate; se consigna su valor "
                "(426/60) y no se recalcula. La replay cubre estructura, orden, conteo y OHLC.",
        "resultado": "PASS" if max(bad_shift, bad_unique, bad_dist, bad_verdict, bad_ohlc) == 0 else "FAIL",
    }
    (LAB / "12_matriz_b_c_f_20261222" / "replay_c_486_20261222.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()