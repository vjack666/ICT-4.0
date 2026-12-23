#!/usr/bin/env python3
"""Censo de primeras visitas C sobre los crudos de F (M15→H4, 2024-2025).

Lee recibos/cruces_f_v1.jsonl y, por cada vela M15 con cruces, elige la
frontera más cercana al cierre anterior (primera visita); empates de distancia
se cuentan aparte. No ejecuta el motor, no usa OHLC y no es experimento
histórico: es un censo de la primera referencia visitada por cierre.

Salida: recibos/censo_c_v1.json y .txt. Código 0 si todas las comprobaciones
reconciliación y alcance pasan.
"""
import collections
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EVENTS = os.path.join(ROOT, "recibos", "cruces_f_v1.jsonl")
F_SEAL = os.path.join(ROOT, "recibos", "fronteras_h4_f_v1.json")
OUT_JSON = os.path.join(ROOT, "recibos", "censo_c_v1.json")
OUT_TXT = os.path.join(ROOT, "recibos", "censo_c_v1.txt")

checks = []


def check(name, got, want):
    ok = got == want
    checks.append({"name": name, "got": got, "want": want, "ok": ok})
    print(("PASS" if ok else "FAIL"), "-", name, f"got={got!r} want={want!r}")
    return ok


def main():
    events = [json.loads(line) for line in open(EVENTS, encoding="utf-8") if line.strip()]
    by_m15 = collections.defaultdict(list)
    for e in events:
        by_m15[e["m15_seq"]].append(e)

    first = []
    ties = 0
    for seq, lst in by_m15.items():
        distances = [abs(e["level"] - e["prev_close"]) for e in lst]
        minimum = min(distances)
        picks = [e for e in lst if abs(e["level"] - e["prev_close"]) == minimum]
        if len(picks) > 1:
            ties += 1
        first.append(picks[0])

    outcomes = collections.Counter(e["outcome"] for e in first)
    directions = collections.Counter(e["direction"] for e in first)

    by_level_dir = collections.defaultdict(list)
    for e in first:
        by_level_dir[(e["level"], e["direction"])].append(e)
    episodes = 0
    for key, lst in by_level_dir.items():
        lst.sort(key=lambda e: e["t"])
        prev_t = None
        for e in lst:
            if prev_t is None or e["t"] - prev_t > 14400:
                episodes += 1
            prev_t = e["t"]

    with open(F_SEAL, encoding="utf-8") as fh:
        seal = json.load(fh)
    seal_sha = seal["sha256"]

    check("primeras visitas", len(first), 23895)
    check("confirmaciones", outcomes.get("CONFIRMACION", 0), 15077)
    check("regresos", outcomes.get("REGRESO", 0), 8661)
    check("igualdades", outcomes.get("IGUALDAD", 0), 157)
    check("indeterminados", outcomes.get("INDETERMINADO", 0), 0)
    check("suma desenlaces", sum(outcomes.values()), len(first))
    check("visitas UP", directions.get("UP", 0), 12015)
    check("visitas DOWN", directions.get("DOWN", 0), 11880)
    check("empates de primera visita", ties, 0)
    check("episodios", episodes, 14641)
    check("cierres con cruces F", len(by_m15), 23895)
    check("primeras visitas == cierres con cruces", len(first), len(by_m15))
    check("selo F", seal_sha, "acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516")

    details = {
        "scope": {
            "source": os.path.abspath(EVENTS),
            "boundary_seal": os.path.abspath(F_SEAL),
            "boundary_seal_sha256": seal_sha,
            "period": ["2024-01-01", "2026-01-01"],
            "reserves_closed": ["2019-2023", "2026"],
            "method": "por cada vela M15 con cruces, la frontera más cercana al cierre anterior; empates de distancia contados",
            "limitations": [
                "sin OHLC intradía: no hay toque, salto, barrido ni ruptura físicos",
                "primera visita por cercanía al cierre anterior, no por orden intradía",
                "no excluye fronteras ya consumidas",
                "censo, no experimento histórico ni certificación H4",
            ],
        },
        "counts": {
            "source_events": len(events),
            "m15_closes_with_crossings": len(by_m15),
            "first_visits": len(first),
            "outcomes": dict(outcomes),
            "directions": dict(directions),
            "first_visit_ties": ties,
            "episodes": episodes,
        },
        "checks": checks,
        "all_pass": all(c["ok"] for c in checks),
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(details, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    lines = [
        "Censo de primeras visitas C sobre F (M15→H4, 2024-2025)",
        f"eventos de fuente / cierres con cruces / primeras visitas: {len(events)} / {len(by_m15)} / {len(first)}",
        f"desenlaces: {dict(outcomes)}",
        f"direcciones: {dict(directions)}",
        f"empates de primera visita / episodios: {ties} / {episodes}",
        f"RESULTADO: {'PASS' if details['all_pass'] else 'FAIL'}",
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\nRESULTADO:", "PASS" if details["all_pass"] else "FAIL")
    print("recibos/censo_c_v1.json")
    print("recibos/censo_c_v1.txt")
    return 0 if details["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())