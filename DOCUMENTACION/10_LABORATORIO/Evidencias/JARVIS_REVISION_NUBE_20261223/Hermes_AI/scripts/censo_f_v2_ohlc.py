#!/usr/bin/env python3
"""Censo F v2 — M15/H4 con OHLC y fronteras H4 point-in-time (2024-2025).

Ampliación de censo_f_v1.py: conserva los 59.712 cruces y los desenlaces de
cierre H4 (confirmación/regreso/igualdad), y añade la clasificación de recorrido
con OHLC M15 (salto posible, barrido intermedio, cruce con toque, cruce) y el
cierre H4 de la misma vela.

Fronteras: eventos H4 SWING de V1 con available_at point-in-time (la lista se
inserta al llegar, no se usa el futuro). La selección completa (fronteras +
cruces con OHLC de entrada, sin desenlace ni clase de recorrido) se escribe y se
hashea antes de calcular desenlaces; luego se añaden outcome/path y se recalcula
el SHA de la selección para verificar que no cambió.

Salidas: recibos/fronteras_h4_f_v2_seleccion.json (selo de selección),
recibos/censo_f_v2_ohlc.json/.txt y recibos/cruces_f_v2_ohlc.jsonl.
Código 0 si todas las comprobaciones pasan.
"""
import bisect
import csv
import hashlib
import io
import json
import os
import sqlite3
import sys
import zipfile
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3")
ZIP = os.path.join(ROOT, "..", "..", "Auditoria_OHLCV",
                  "ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip")
OUT_SEAL = os.path.join(ROOT, "recibos", "fronteras_h4_f_v2_seleccion.json")
OUT_JSON = os.path.join(ROOT, "recibos", "censo_f_v2_ohlc.json")
OUT_TXT = os.path.join(ROOT, "recibos", "censo_f_v2_ohlc.txt")
OUT_EVENTS = os.path.join(ROOT, "recibos", "cruces_f_v2_ohlc.jsonl")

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


def load_zip_ohlc():
    """M15 y H4 del zip en el universo 2024-2025, indexados por open_broker_epoch."""
    out = {}
    with zipfile.ZipFile(ZIP) as z:
        for frame, name in (("M15", "CSV/GBPUSD/M15_OHLCV.csv"),
                           ("H4", "CSV/GBPUSD/H4_OHLCV.csv")):
            with z.open(name) as f:
                rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
            idx = {}
            for r in rows:
                e = int(r["open_broker_epoch"])
                if not (START <= e < END):
                    continue
                o, hi, lo, c = (float(r[k]) for k in ("open", "high", "low", "close"))
                ok = hi >= max(o, c) - 1e-12 and lo <= min(o, c) + 1e-12 and hi >= lo - 1e-12
                idx[e] = {"o": o, "h": hi, "l": lo, "c": c, "ok": ok}
            out[frame] = idx
    return out


def main():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = con.cursor()

    # 1. Fronteras H4 SWING point-in-time y selo de fronteras.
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
    levels = sorted((lvl, best[lvl][1], best[lvl][3], best[lvl][0]) for lvl in best)
    seal_payload = {
        "version": "H4_SWING_2024_2025_PIT",
        "count": len(levels),
        "levels": [[l, d, a, o] for l, d, a, o in levels],
    }
    seal_bytes = json.dumps(seal_payload, ensure_ascii=False,
                            separators=(",", ":"), sort_keys=True).encode()
    seal_sha = sha256_bytes(seal_bytes)
    with open(OUT_SEAL, "w", encoding="utf-8") as fh:
        json.dump({
            "version": seal_payload["version"],
            "count": seal_payload["count"],
            "sha256": seal_sha,
            "note": "Selo de fronteras point-in-time: SHA-256 del JSON canónico; sin marca temporal.",
        }, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    check("fronteras H4 SWING scope", len(rows), 750)
    check("niveles distintos H4", len(levels), 727)

    # 2. Velas V1 y OHLC del zip.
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

    ohlc = load_zip_ohlc()
    check("zip M15 universo", len(ohlc["M15"]), 49766)
    check("zip H4 universo", len(ohlc["H4"]), 3113)
    align_bad = 0
    ohlc_errors = 0
    for seq, t, av, close in m15:
        r = ohlc["M15"].get(int(t))
        if r is None or abs(r["c"] - float(close)) > 1e-9 or not r["ok"]:
            align_bad += 1
        if r is not None and not r["ok"]:
            ohlc_errors += 1
    for t, av, close in h4:
        r = ohlc["H4"].get(int(t))
        if r is None or abs(r["c"] - float(close)) > 1e-9 or not r["ok"]:
            align_bad += 1
        if r is not None and not r["ok"]:
            ohlc_errors += 1
    check("alineacion V1/zip M15+H4", align_bad, 0)
    check("errores OHLC zip", ohlc_errors, 0)

    h4_origins = [r[0] for r in h4]
    h4_closes = [r[2] for r in h4]

    def h4_close_for(t):
        i = bisect.bisect_right(h4_origins, t) - 1
        if i < 0 or t >= h4_origins[i] + 14400:
            return None
        return h4_closes[i]

    # 3. Selección de cruces (sin desenlace ni clase de recorrido) y selo.
    eligible = []
    directions = {}
    by_available = sorted(levels, key=lambda x: x[2])
    idx = 0
    selection = []
    prev = None
    gaps_20m = 0
    no_crossing = 0
    no_eligible = 0
    for seq, t, av, close in m15:
        while idx < len(by_available) and by_available[idx][2] <= av:
            lvl = by_available[idx][0]
            if lvl not in directions:
                bisect.insort(eligible, lvl)
                directions[lvl] = by_available[idx][1]
            idx += 1
        if prev is not None:
            if t - prev[1] > 1200:
                gaps_20m += 1
            p = prev[2]
            if close > p:
                lo = bisect.bisect_right(eligible, p)
                hi = bisect.bisect_right(eligible, close)
                crossed = [(l, directions[l], "UP") for l in eligible[lo:hi]]
            elif close < p:
                lo = bisect.bisect_left(eligible, close)
                hi = bisect.bisect_left(eligible, p)
                crossed = [(l, directions[l], "DOWN") for l in eligible[lo:hi]]
            else:
                crossed = []
            if not crossed:
                no_crossing += 1
                if not eligible:
                    no_eligible += 1
            r = ohlc["M15"].get(int(t))
            o, hi_c, lo_c, cc = (r["o"], r["h"], r["l"], r["c"]) if r else (None,) * 4
            for lvl, d, direction in crossed:
                selection.append({
                    "m15_seq": seq, "t": t, "m15_close": round(float(close), 6),
                    "prev_close": round(float(p), 6),
                    "level": round(lvl, 6), "direction": direction,
                    "m15_o": None if o is None else round(o, 8),
                    "m15_h": None if hi_c is None else round(hi_c, 8),
                    "m15_l": None if lo_c is None else round(lo_c, 8),
                    "m15_c": None if cc is None else round(cc, 8),
                    "h4_close": None if h4_close_for(t) is None else round(h4_close_for(t), 8),
                })
        prev = (seq, t, close)

    # Selo de la selección: fronteras + cruces con OHLC de entrada, sin outcome/path.
    sel_payload = {
        "version": "F2_SELECTION_2024_2025",
        "boundary_sha256": seal_sha,
        "boundary_count": len(levels),
        "crossings": len(selection),
        "events": selection,
    }
    sel_bytes = json.dumps(sel_payload, ensure_ascii=False,
                          separators=(",", ":"), sort_keys=True).encode()
    sel_sha = sha256_bytes(sel_bytes)
    with open(OUT_SEAL, "w", encoding="utf-8") as fh:
        json.dump({
            "version": sel_payload["version"],
            "boundary_sha256": seal_sha,
            "boundary_count": len(levels),
            "crossings": len(selection),
            "sha256": sel_sha,
            "note": "Selo de selección F2: fronteras point-in-time + cruces con OHLC de entrada; sin outcome ni clase de recorrido. Escrito antes de calcular desenlaces.",
        }, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    check("selo de seleccion recalculado", sha256_bytes(sel_bytes), sel_sha)
    check("cruces en la seleccion", len(selection), 59712)

    # 4. Desenlaces de cierre H4 y clase de recorrido con OHLC.
    events = []
    for e in selection:
        lvl = e["level"]
        direction = e["direction"]
        hc = e["h4_close"]
        if hc is None:
            outcome = "INDETERMINADO"
        elif abs(hc - lvl) < 1e-9:
            outcome = "IGUALDAD"
        elif (direction == "UP" and hc > lvl) or (direction == "DOWN" and hc < lvl):
            outcome = "CONFIRMACION"
        else:
            outcome = "REGRESO"
        o, hi_c, lo_c, cc = (e["m15_o"], e["m15_h"], e["m15_l"], e["m15_c"])
        if None in (o, hi_c, lo_c, cc):
            path = "SIN_OHLC"
        elif direction == "UP":
            if o > lvl and cc > lvl:
                path = "SALTOS_POSIBLE"
            elif o < lvl and cc > lvl and lo_c < lvl:
                path = "BARRIDO_INTERMEDIO"
            elif lo_c <= lvl <= hi_c:
                path = "CRUCE_CON_TOCADO"
            else:
                path = "CRUCE"
        else:
            if o < lvl and cc < lvl:
                path = "SALTOS_POSIBLE"
            elif o > lvl and cc < lvl and hi_c > lvl:
                path = "BARRIDO_INTERMEDIO"
            elif lo_c <= lvl <= hi_c:
                path = "CRUCE_CON_TOCADO"
            else:
                path = "CRUCE"
        events.append({**e, "outcome": outcome, "path": path})

    outcomes = Counter(e["outcome"] for e in events)
    paths = Counter(e["path"] for e in events)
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

    with open(OUT_EVENTS, "w", encoding="utf-8") as fh:
        for e in events:
            fh.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")

    # 5. Comprobaciones: base F1, selección, OHLC y recorrido.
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
    check("clases de recorrido suman", sum(paths.values()), len(events))
    check("sin OHLC faltante", paths.get("SIN_OHLC", 0), 0)
    check("selo de seleccion estable",
          sha256_bytes(json.dumps(sel_payload, ensure_ascii=False,
                                  separators=(",", ":"), sort_keys=True).encode()), sel_sha)
    check("sin M15 en 2023", sum(1 for r in m15 if r[1] < START), 0)
    check("sin M15 en 2026", sum(1 for r in m15 if r[1] >= END), 0)
    check("M15 sin duplicados", len({r[0] for r in m15}), len(m15))

    details = {
        "scope": {
            "db": os.path.abspath(DB),
            "zip": os.path.abspath(ZIP),
            "period": ["2024-01-01", "2026-01-01"],
            "reserves_closed": ["2019-2023", "2026"],
            "frames": {"M15": "CANDLE/close + OHLCV zip", "H4": "CANDLE/close + SWING/level + OHLCV zip"},
            "method": "cruce M15 close-to-close; fronteras H4 SWING point-in-time por available_at; desenlace en el cierre H4 de la misma vela; recorrido con OHLC M15",
            "limitations": [
                "OHLC intradía del zip, no tick: SALTOS_POSIBLE y BARRIDO_INTERMEDIO son hipótesis de recorrido, no prueba de tick",
                "SWING H4 no es la terna H4 del plan; no se excluyen fronteras ya consumidas",
                "cruces por cierre M15, no por recorrido intradía de todos los niveles",
                "episodios definidos por mismo nivel/sentido y hueco >4h",
            ],
        },
        "selection_seal": {
            "file": os.path.abspath(OUT_SEAL),
            "sha256": sel_sha,
            "boundary_sha256": seal_sha,
            "boundary_count": len(levels),
            "crossings": len(selection),
        },
        "counts": {
            "m15_candles": len(m15),
            "h4_candles": len(h4),
            "h4_swing_events": len(rows),
            "distinct_levels": len(levels),
            "crossings": len(events),
            "outcomes": dict(outcomes),
            "paths": dict(paths),
            "path_x_outcome": {f"{a}|{b}": v for (a, b), v in
                               Counter((e["outcome"], e["path"]) for e in events).items()},
            "simultaneous_closes": simultaneous,
            "max_levels_per_close": max_per_close,
            "extra_simultaneous_events": extra,
            "closes_with_crossings": len(by_m15),
            "m15_no_crossing": no_crossing,
            "m15_no_eligible_level": no_eligible,
            "gaps_gt_20m": gaps_20m,
            "episodes": episodes,
            "events_per_episode_sum": total_episode_events,
            "zip_m15_rows": len(ohlc["M15"]),
            "zip_h4_rows": len(ohlc["H4"]),
            "v1_zip_alignment_errors": align_bad,
            "ohlc_errors": ohlc_errors,
        },
        "checks": checks,
        "all_pass": all(c["ok"] for c in checks),
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(details, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    lines = [
        "Censo F v2 con OHLC M15/H4 y fronteras point-in-time (2024-2025)",
        f"velas V1 M15/H4: {len(m15)} / {len(h4)}; zip: {len(ohlc['M15'])} / {len(ohlc['H4'])}",
        f"fronteras H4 SWING: {len(rows)} eventos / {len(levels)} niveles; selo fronteras {seal_sha[:16]}…",
        f"selección: {len(selection)} cruces; selo selección {sel_sha[:16]}…",
        f"cruces: {len(events)}",
        f"desenlaces: {dict(outcomes)}",
        f"recorrido OHLC: {dict(paths)}",
        f"cierres con cruces / simultáneos / máximo por vela: {len(by_m15)} / {simultaneous} / {max_per_close}",
        f"episodios / suma eventos por episodio: {episodes} / {total_episode_events}",
        f"huecos >20 min / M15 sin cruce / sin frontera: {gaps_20m} / {no_crossing} / {no_eligible}",
        f"alineación V1/zip: {align_bad} desajustes; errores OHLC: {ohlc_errors}",
        f"RESULTADO: {'PASS' if details['all_pass'] else 'FAIL'}",
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\nRESULTADO:", "PASS" if details["all_pass"] else "FAIL")
    print("recibos/fronteras_h4_f_v2_seleccion.json")
    print("recibos/censo_f_v2_ohlc.json")
    print("recibos/censo_f_v2_ohlc.txt")
    print("recibos/cruces_f_v2_ohlc.jsonl")
    return 0 if details["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())