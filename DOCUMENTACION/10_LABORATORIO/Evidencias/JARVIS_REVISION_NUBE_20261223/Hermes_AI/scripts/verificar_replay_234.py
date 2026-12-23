#!/usr/bin/env python3
"""Control de continuidad de replay del almacén de 234 cortes H4 (EUR/USD).

No es un resultado de primeras visitas ni de GBP/USD. Verifica que las 234
ventanas del almacén forman una serie temporal coherente: un solo vela por
frame, vela contigua al frame (cut - 4h), cortes estrictamente crecientes,
huecos admisibles de fin de semana y coherencia OHLC. Mide también la
continuidad open/cierre entre velas para documentar saltos y deslizes.

Salida: recibos/replay_234.json y resumen por stdout. Código 0 si todas las
comprobaciones duras pasan; 1 si alguna falla.
"""
import json
import math
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
OUT = os.path.join(ROOT, "recibos", "replay_234.json")

BAR = 4 * 3600
GAP_WEEKEND = 52 * 3600  # 187200 s: hueco admisible de fin de semana
PIP = 1e-4


def fail(msg):
    print("FAIL:", msg)
    return 1


def main():
    checks = []
    details = {}

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(("PASS" if ok else "FAIL"), "-", name, ("" if not detail else "- " + detail))
        return 0 if ok else 1

    if not os.path.exists(DB):
        print("FAIL: no existe", DB)
        return 1

    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        rows = con.execute("select cut, payload from frames order by cut").fetchall()
    finally:
        con.close()

    check("234 frames", len(rows) == 234, f"count={len(rows)}")
    if len(rows) != 234:
        return 1

    candles = []
    cuts = []
    for cut, payload in rows:
        cuts.append(cut)
        d = json.loads(payload)
        cs = d.get("delta", {}).get("candles", [])
        if len(cs) != 1:
            print("FAIL: frame con", len(cs), "velas", cut)
            return 1
        c = cs[0]
        candles.append((cut, c))

    check("una sola vela por frame", all(len(json.loads(p)["delta"]["candles"]) == 1 for _, p in rows))
    check("234 velas", len(candles) == 234, f"count={len(candles)}")

    # Vela del frame: lag de 4h en mercado abierto y 52h tras un cierre de fin de semana
    lags = [cut - c["time"] for cut, c in candles]
    check("retraso vela-frame (4h o 52h)", set(lags) <= {BAR, GAP_WEEKEND},
          f"lags={sorted(set(lags))}")

    # Cortes estrictamente crecientes y huecos admisibles
    gaps = []
    for a, b in zip(cuts, cuts[1:]):
        if b <= a:
            check("cortes estrictamente crecientes", False, f"{a}->{b}")
            return 1
        gaps.append(b - a)
    check("cortes estrictamente crecientes", all(b > a for a, b in zip(cuts, cuts[1:])))
    allowed = {BAR, GAP_WEEKEND}
    check("huecos de corte admisibles (4h o 52h)", set(gaps) <= allowed, f"gaps={sorted(set(gaps))}")

    # Coherencia OHLC y finitos
    bad_ohlc = []
    for cut, c in candles:
        try:
            o, h, l, cl = (float(c[k]) for k in ("open", "high", "low", "close"))
        except Exception:
            bad_ohlc.append((cut, "non-numeric"))
            continue
        if not all(math.isfinite(v) for v in (o, h, l, cl)):
            bad_ohlc.append((cut, "non-finite"))
        elif not (l <= min(o, cl) and h >= max(o, cl)):
            bad_ohlc.append((cut, "inconsistent"))
    check("OHLC consistente y finito", not bad_ohlc, f"bad={len(bad_ohlc)}")

    # Continuidad open/cierre entre velas, clasificada por hueco de vela
    diffs_4h = []
    diffs_gap = []
    gap_info = []
    jumps = []
    candle_gaps = []
    for (cut0, c0), (cut1, c1) in zip(candles, candles[1:]):
        g = c1["time"] - c0["time"]
        candle_gaps.append(g)
        diff = float(c1["open"]) - float(c0["close"])
        abs_diff = abs(diff)
        (diffs_4h if g == BAR else diffs_gap).append(abs_diff)
        if g != BAR:
            gap_info.append({"from": c0["time"], "to": c1["time"], "gap_s": g, "abs_diff_pips": abs_diff / PIP})
        if abs_diff > PIP:
            jumps.append({
                "from": c0["time"], "to": c1["time"], "gap_s": g,
                "cut_gap_s": cut1 - cut0, "prev_close": c0["close"], "open": c1["open"],
                "diff": diff, "abs_diff_pips": abs_diff / PIP,
            })
    check("huecos de vela admisibles (4h o 52h)", set(candle_gaps) <= {BAR, GAP_WEEKEND})

    def stats(xs):
        if not xs:
            return {"n": 0}
        return {"n": len(xs), "max": max(xs), "median": sorted(xs)[len(xs) // 2]}

    d4 = stats(diffs_4h)
    dg = stats(diffs_gap)
    check("continuidad 4h: max |open-cierre| <= 5 pips", d4.get("max", 0) <= 5 * PIP,
          f"max_pips={(d4.get('max') or 0)/PIP:.3f}, n={d4.get('n')}")
    check("huecos de fin de semana: max <= 20 pips", dg.get("max", 0) <= 20 * PIP,
          f"max_pips={(dg.get('max') or 0)/PIP:.3f}, n={dg.get('n')}")

    details = {
        "db": os.path.abspath(DB),
        "frames": len(rows),
        "candles": len(candles),
        "gaps_4h": len(diffs_4h),
        "gaps_weekend": len(diffs_gap),
        "diff_4h": d4,
        "diff_weekend": dg,
        "weekend_gaps": gap_info,
        "jumps_over_1_pip": jumps,
        "candle_gaps": candle_gaps,
        "checks": checks,
        "all_pass": all(c["ok"] for c in checks),
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(details, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    print("\nRESULTADO:", "PASS" if details["all_pass"] else "FAIL")
    print("recibos/replay_234.json")
    return 0 if details["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())