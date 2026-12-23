#!/usr/bin/env python3
"""Censo operativo de F sobre V1: cruces M15 de fronteras H4 SWING, 2024-2025.

Alcance: V1 GBPUSD, M15 cierre y H4 SWING/CANDLE, periodos 2024-01-01..2025-12-31
(excluye 2023 y 2026 por las reservas cerradas). No es una certificación de H4:
usa solo cierres M15, no OHLC intradía, y no excluye fronteras ya "consumidas".
La selección de fronteras se sella antes de calcular desenlaces: se escriben
todas las fronteras H4 SWING con su SHA-256, y solo después se computan cruces.

Salida: recibos/fronteras_h4_f_v1.json (selo) y recibos/censo_f_v1.json/.txt.
Código 0 si todas las comprobaciones pasan.
"""
import bisect
import hashlib
import json
import os
import sqlite3
import sys
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3")
OUT_SEAL = os.path.join(ROOT, "recibos", "fronteras_h4_f_v1.json")
OUT_JSON = os.path.join(ROOT, "recibos", "censo_f_v1.json")
OUT_TXT = os.path.join(ROOT, "recibos", "censo_f_v1.txt")
OUT_EVENTS = os.path.join(ROOT, "recibos", "cruces_f_v1.jsonl")

START = 1704067200  # 2024-01-01 UTC
END = 1767225600    # 2026-01-01 UTC
PIP = 1e-4

checks = []


def check(name, got, want):
    ok = got == want
    checks.append({"name": name, "got": got, "want": want, "ok": ok})
    print(("PASS" if ok else "FAIL"), "-", name, f"got={got!r} want={want!r}")
    return ok


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def main():
    t0 = time.time()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = con.cursor()

    # 1. Fronteras H4 SWING, 2024-2025, deduplicadas por nivel (la más antigua disponible).
    rows = cur.execute("""
        select object_id, json_extract(body,'$.payload.level'),
               json_extract(body,'$.payload.direction'),
               json_extract(body,'$.origin_time'), json_extract(body,'$.available_at')
        from events
        where frame='H4' and kind='SWING'
          and json_extract(body,'$.origin_time') >= ?
          and json_extract(body,'$.origin_time') < ?
        order by json_extract(body,'$.available_at'), json_extract(body,'$.origin_time')
    """, (START, END)).fetchall()
    best = {}
    for oid, lvl, direction, origin, available in rows:
        lvl = round(float(lvl), 6)
        if lvl not in best or available < best[lvl][3]:
            best[lvl] = (oid, direction, origin, available)
    levels = sorted(
        (lvl, best[lvl][1], best[lvl][3], best[lvl][0])
        for lvl in best
    )
    # Seal: canonical JSON, no outcomes.
    seal_payload = {
        "version": "H4_SWING_2024_2025",
        "count": len(levels),
        "levels": [[l, d, a, o] for l, d, a, o in levels],
    }
    seal_bytes = json.dumps(seal_payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    seal_sha = sha256_bytes(seal_bytes)
    os.makedirs(os.path.dirname(OUT_SEAL), exist_ok=True)
    with open(OUT_SEAL, "w", encoding="utf-8") as fh:
        json.dump({
            "version": seal_payload["version"],
            "count": seal_payload["count"],
            "sha256": seal_sha,
            "note": "Selo reproducible: SHA-256 del JSON canónico de fronteras; sin marca temporal.",
        }, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    check("fronteras H4 SWING scope", len(rows), 750)
    check("niveles distintos H4", len(levels), 727)

    # 2. M15 y H4 candles del periodo.
    m15 = cur.execute("""
        select seq, json_extract(body,'$.origin_time'), json_extract(body,'$.available_at'),
               json_extract(body,'$.payload.close')
        from events
        where frame='M15' and kind='CANDLE' and object_id is null
          and json_extract(body,'$.origin_time') >= ?
          and json_extract(body,'$.origin_time') < ?
        order by seq
    """, (START, END)).fetchall()
    h4 = cur.execute("""
        select json_extract(body,'$.origin_time'), json_extract(body,'$.available_at'),
               json_extract(body,'$.payload.close')
        from events
        where frame='H4' and kind='CANDLE' and object_id is null
          and json_extract(body,'$.origin_time') >= ?
          and json_extract(body,'$.origin_time') < ?
        order by json_extract(body,'$.origin_time')
    """, (START, END)).fetchall()
    check("velas M15 scope", len(m15), 49766)
    check("velas H4 scope", len(h4), 3113)

    h4_origins = [r[0] for r in h4]
    h4_closes = [r[2] for r in h4]

    def h4_close_for(t):
        i = bisect.bisect_right(h4_origins, t) - 1
        if i < 0 or t >= h4_origins[i] + 14400:
            return None
        return h4_closes[i]

    # 3. Cruces M15, con fronteras disponibles en ese punto (available_at <= M15 available).
    eligible_levels = []
    directions = {}
    by_available = sorted(levels, key=lambda x: x[2])
    idx = 0
    events = []
    gaps_20m = 0
    no_crossing = 0
    no_eligible = 0
    prev = None
    for seq, t, av, close in m15:
        while idx < len(by_available) and by_available[idx][2] <= av:
            lvl = by_available[idx][0]
            if lvl not in directions:
                bisect.insort(eligible_levels, lvl)
                directions[lvl] = by_available[idx][1]
            idx += 1
        if prev is not None:
            if t - prev[1] > 1200:
                gaps_20m += 1
            p = prev[2]
            if close > p:
                lo = bisect.bisect_right(eligible_levels, p)
                hi = bisect.bisect_right(eligible_levels, close)
                crossed = [(l, directions[l], "UP") for l in eligible_levels[lo:hi]]
            elif close < p:
                lo = bisect.bisect_left(eligible_levels, close)
                hi = bisect.bisect_left(eligible_levels, p)
                crossed = [(l, directions[l], "DOWN") for l in eligible_levels[lo:hi]]
            else:
                crossed = []
            if not crossed:
                no_crossing += 1
                if not eligible_levels:
                    no_eligible += 1
            hc = h4_close_for(t)
            for lvl, d, direction in crossed:
                if hc is None:
                    outcome = "INDETERMINADO"
                elif abs(hc - lvl) < 1e-9:
                    outcome = "IGUALDAD"
                elif (direction == "UP" and hc > lvl) or (direction == "DOWN" and hc < lvl):
                    outcome = "CONFIRMACION"
                else:
                    outcome = "REGRESO"
                events.append({
                    "m15_seq": seq, "t": t, "m15_close": round(close, 6),
                    "prev_close": round(p, 6), "level": round(lvl, 6),
                    "direction": direction, "outcome": outcome,
                    "h4_close": None if hc is None else round(hc, 6),
                })
        prev = (seq, t, close)

    # 4. Simultaneidad y episodios.
    by_m15 = Counter(e["m15_seq"] for e in events)
    simultaneous = sum(1 for k in by_m15.values() if k > 1)
    max_per_close = max(by_m15.values()) if by_m15 else 0
    extra = sum(k - 1 for k in by_m15.values() if k > 1)

    by_level_dir = defaultdict(list)
    for e in events:
        by_level_dir[(e["level"], e["direction"])].append(e)
    episodes = 0
    episode_sizes = []
    for key, lst in by_level_dir.items():
        lst.sort(key=lambda e: e["t"])
        run = 0
        last_t = None
        for e in lst:
            if last_t is not None and e["t"] - last_t > 14400:
                run = 0
            run += 1
            if run == 1:
                episodes += 1
                episode_sizes.append(run)
            else:
                episode_sizes[-1] = run
            last_t = e["t"]
    total_episode_events = sum(episode_sizes)

    outcomes = Counter(e["outcome"] for e in events)
    with open(OUT_EVENTS, "w", encoding="utf-8") as fh:
        for e in events:
            fh.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")
    sample = events[:10] + events[-10:]

    # 5. Comprobaciones de reconciliación y alcance.
    check("cruces totales", len(events), 59712)
    check("confirmaciones", outcomes.get("CONFIRMACION", 0), 37236)
    check("regresos", outcomes.get("REGRESO", 0), 22111)
    check("igualdades", outcomes.get("IGUALDAD", 0), 365)
    check("indeterminados", outcomes.get("INDETERMINADO", 0), 0)
    check("suma desenlaces", sum(outcomes.values()), len(events))
    check("cierres con cruces", len(by_m15), 23895)
    check("cierres simultáneos", simultaneous, 12785)
    check("máximo niveles por vela M15", max_per_close, 75)
    check("eventos de simultaneidad extra", extra, len(events) - len(by_m15))
    check("huecos M15 >20 min", gaps_20m, 109)
    check("episodios", episodes, 29223)
    check("eventos por episodio", total_episode_events, len(events))
    check("M15 sin cruce", no_crossing, 25870)
    check("M15 sin frontera disponible", no_eligible, 74)
    check("niveles sin dirección", len({e["direction"] for e in events} - {"UP", "DOWN"}), 0)

    # 6. Selo recalculado y reservas.
    seal_bytes2 = json.dumps(seal_payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    check("selo H4 estable", sha256_bytes(seal_bytes2), seal_sha)
    check("sin M15 en 2023", sum(1 for r in m15 if r[1] < 1704067200), 0)
    check("sin M15 en 2026", sum(1 for r in m15 if r[1] >= 1767225600), 0)
    check("M15 sin duplicados", len({r[0] for r in m15}), len(m15))

    details = {
        "scope": {
            "db": os.path.abspath(DB),
            "period": ["2024-01-01", "2026-01-01"],
            "reserves_closed": ["2019-2023", "2026"],
            "frames": {"M15": "CANDLE/close", "H4": "CANDLE/close + SWING/level"},
            "method": "cierre M15; fronteras H4 SWING point-in-time; cierre H4 de la misma vela",
            "limitations": [
                "sin OHLC intradía: no hay toque, salto, barrido ni ruptura físicos",
                "SWING H4 no es la terna H4 del plan; no se excluyen fronteras ya consumidas",
                "cruces por cierre, no por recorrido intradía",
                "episodios definidos por mismo nivel/sentido y hueco >4h",
            ],
        },
        "boundary_seal": {
            "file": os.path.abspath(OUT_SEAL),
            "sha256": seal_sha,
            "count": len(levels),
        },
        "counts": {
            "m15_candles": len(m15),
            "h4_candles": len(h4),
            "h4_swing_events": len(rows),
            "distinct_levels": len(levels),
            "crossings": len(events),
            "outcomes": dict(outcomes),
            "simultaneous_closes": simultaneous,
            "max_levels_per_close": max_per_close,
            "extra_simultaneous_events": extra,
            "closes_with_crossings": len(by_m15),
            "m15_no_crossing": no_crossing,
            "m15_no_eligible_level": no_eligible,
            "gaps_gt_20m": gaps_20m,
            "episodes": episodes,
            "events_per_episode_sum": total_episode_events,
        },
        "sample_events": sample,
        "checks": checks,
        "all_pass": all(c["ok"] for c in checks),
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(details, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    lines = [
        "Censo operativo de F sobre V1 (M15/H4, 2024-2025)",
        f"velas M15 / H4: {len(m15)} / {len(h4)}",
        f"fronteras H4 SWING: {len(rows)} eventos / {len(levels)} niveles; selo {seal_sha[:16]}…",
        f"cruces: {len(events)}",
        f"desenlaces: {dict(outcomes)}",
        f"cierres con cruces / simultáneos / máximo por vela: {len(by_m15)} / {simultaneous} / {max_per_close}",
        f"episodios / suma eventos por episodio: {episodes} / {total_episode_events}",
        f"huecos >20 min / M15 sin cruce / sin frontera: {gaps_20m} / {no_crossing} / {no_eligible}",
        f"RESULTADO: {'PASS' if details['all_pass'] else 'FAIL'}",
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\nRESULTADO:", "PASS" if details["all_pass"] else "FAIL")
    print("recibos/fronteras_h4_f_v1.json")
    print("recibos/censo_f_v1.json")
    print("recibos/censo_f_v1.txt")
    return 0 if details["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())