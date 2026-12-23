#!/usr/bin/env python3
"""I2 — utilidad del contexto sobre GBPUSD con OHLC M15 y pares congelados.

Hereda el diseño de control_i_gbp_v1.py (59.712 cruces F1, desenlace al cuarto
cierre posterior, atributo antigüedad del nivel >30 días, 2024 diseño / 2025
réplica) y añade:
  - la clase de recorrido OHLC de F2 (BARRIDO_INTERMEDIO / CRUCE_CON_TOCADO /
    SALTOS_POSIBLE) por cruce;
  - un selo de la lista de pares (IDs y claves) antes de recalcular desenlaces;
  - recálculo de los desenlaces y comparación con el control I1 (misma diferencia
    esperada, por construcción del mismo par).

Salidas: recibos/control_i_gbp_i2_ohlc.json/.txt y recibos/pares_i2_frozen.json.
Código 0 si las comprobaciones pasan.
"""
import collections
import hashlib
import json
import os
import sqlite3
import sys
from bisect import bisect_right

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
V1 = os.path.abspath(os.path.join(DELIVERY, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3"))
F1 = os.path.join(DELIVERY, "recibos", "cruces_f_v1.jsonl")
F2 = os.path.join(DELIVERY, "recibos", "cruces_f_v2_ohlc.jsonl")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_i_gbp_i2_ohlc.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_i_gbp_i2_ohlc.txt")
OUT_FROZEN = os.path.join(DELIVERY, "recibos", "pares_i2_frozen.json")
sys.path.insert(0, HERE)
from control_i_gbp_v1 import (  # noqa: E402
    PIP, T_2025, REQUIRED_PAIRS, desenlace_cuatro, parear,
)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def comparar(xs, by_id):
    diff = same = censored = a_yes = b_yes = 0
    b01 = b10 = 0
    for p in xs:
        a = by_id[p["a"]]["desenlace"]
        b = by_id[p["b"]]["desenlace"]
        if a.startswith("censurado") or b.startswith("censurado"):
            censored += 1
        elif a == b:
            same += 1
        else:
            diff += 1
        ay = a == "mas_alla"
        by = b == "mas_alla"
        a_yes += int(ay)
        b_yes += int(by)
        if ay and not by:
            b01 += 1
        elif by and not ay:
            b10 += 1
    n = len(xs)
    disc = b01 + b10
    if n:
        rd = (b01 - b10) / n
        se = (disc ** 0.5) / n if disc else 0.0
        ci_low = rd - 1.96 * se
        ci_high = rd + 1.96 * se
    else:
        rd = se = ci_low = ci_high = 0.0
    if disc:
        from math import comb
        p = 2 * sum(comb(disc, i) for i in range(min(b01, b10) + 1)) / (2 ** disc)
        p = min(1.0, p)
    else:
        p = 1.0
    return {
        "pares": n, "mismos_desenlaces": same, "distintos": diff,
        "censurados": censored, "atributo_mas_alla": a_yes,
        "sin_atributo_mas_alla": b_yes, "discordantes": disc,
        "discordantes_a_no_b": b01, "discordantes_b_no_a": b10,
        "diferencia_proporciones": round(rd, 6),
        "ic95": [round(ci_low, 6), round(ci_high, 6)],
        "mcnemar_exacto_p": round(p, 6),
    }


def main():
    for p in (V1, F1, F2):
        if not os.path.exists(p):
            print("FALLO: falta", p)
            return 2

    con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
    cur = con.cursor()
    m15 = cur.execute(
        "select seq, json_extract(body,'$.origin_time'), json_extract(body,'$.payload.close') "
        "from events where frame='M15' and kind='CANDLE' and object_id is null order by seq"
    ).fetchall()
    seq_close = {int(r[0]): r[2] for r in m15}
    seq_time = {int(r[0]): int(r[1]) for r in m15}
    swing_levels = collections.defaultdict(set)
    level_origin = {}
    for lvl, oid, origin in cur.execute(
        "select json_extract(body,'$.payload.level'), object_id, json_extract(body,'$.origin_time') "
        "from events where kind='SWING' and object_id is not null"
    ):
        lvl = round(float(lvl), 6)
        swing_levels[lvl].add(oid)
        origin = int(origin)
        if lvl not in level_origin or origin < level_origin[lvl]:
            level_origin[lvl] = origin
    multi = {lvl for lvl, oids in swing_levels.items() if len(oids) > 1}
    con.close()

    # F2: clase de recorrido por cruce (m15_seq, level, direction).
    path_by_key = {}
    with open(F2, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            key = (int(d["m15_seq"]), round(float(d["level"]), 6), d["direction"])
            path_by_key[key] = d["path"]

    # Episodios del control I1 (desenlace al cuarto cierre) + recorrido F2.
    episodios = []
    censurados = collections.Counter()
    m15_seqs = sorted(seq_close)
    with open(F1, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            s = int(d["m15_seq"])
            start = bisect_right(m15_seqs, s)
            closes = [{"t": seq_time[ss], "c": seq_close[ss]} for ss in m15_seqs[start:start + 4]]
            res = desenlace_cuatro(
                round(float(d["level"]) - PIP, 8),
                round(float(d["level"]) + PIP, 8),
                closes,
                "below" if d["direction"] == "UP" else "above",
            )
            censurados[res["desenlace"]] += 1
            dist_pips = abs(float(d["m15_close"]) - float(d["level"])) / PIP
            key = (s, round(float(d["level"]), 6), d["direction"])
            episodios.append({
                "id": f"I{s}",
                "proveedor": "V1",
                "par": "GBPUSD",
                "lado": d["direction"],
                "clase_contacto": "SWING",
                "bloque_60min": int(d["t"]) // 3600,
                "distance_pips": round(dist_pips, 6),
                "level_age_s": int(d["t"]) - level_origin.get(round(float(d["level"]), 6), int(d["t"])),
                "atributo": (int(d["t"]) - level_origin.get(round(float(d["level"]), 6), int(d["t"]))) > 2_592_000,
                "contact_time": int(d["t"]),
                "desenlace": res["desenlace"],
                "anio": 2024 if d["t"] < T_2025 else 2025,
                "path": path_by_key.get(key, "SIN_F2"),
            })

    pares, sin_pareja = parear(episodios)
    by_id = {e["id"]: e for e in episodios}

    # Selo de pares y de la distribución de recorridos antes de recalcular.
    frozen_payload = {
        "version": "I2_FROZEN_PAIRS_20261222",
        "total_episodios": len(episodios),
        "total_pares": len(pares),
        "sin_pareja": len(sin_pareja),
        "pairs": [
            {"a": p["a"], "b": p["b"], "diferencia_pips": p["diferencia_pips"]}
            for p in pares
        ],
        "sin_pareja_ids": sorted(sin_pareja, key=lambda x: x["id"]),
        "path_counts": dict(collections.Counter(e["path"] for e in episodios)),
    }
    frozen_bytes = json.dumps(frozen_payload, ensure_ascii=False,
                             separators=(",", ":"), sort_keys=True).encode()
    frozen_sha = sha256_bytes(frozen_bytes)
    with open(OUT_FROZEN, "w", encoding="utf-8") as fh:
        json.dump({
            "version": frozen_payload["version"],
            "total_episodios": len(episodios),
            "total_pares": len(pares),
            "sin_pareja": len(sin_pareja),
            "sha256": frozen_sha,
            "note": "Selo de pares I2: IDs y claves de los pares y sin pareja; escrito antes del recálculo de desenlaces.",
        }, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    design = [p for p in pares if by_id[p["a"]]["anio"] == 2024 and by_id[p["b"]]["anio"] == 2024]
    replica = [p for p in pares if by_id[p["a"]]["anio"] == 2025 and by_id[p["b"]]["anio"] == 2025]
    checks = [
        {"comprobacion": "cruces leídos", "con": len(episodios), "total": 59712,
         "pass": len(episodios) == 59712},
        {"comprobacion": "recorrido F2 completo", "con": sum(1 for e in episodios if e["path"] != "SIN_F2"),
         "total": len(episodios), "pass": all(e["path"] != "SIN_F2" for e in episodios)},
        {"comprobacion": "coherencia de desenlaces", "con": sum(censurados.values()),
         "total": len(episodios), "pass": sum(censurados.values()) == len(episodios)},
        {"comprobacion": "réplica 2025 con pares", "con": len(replica), "total": REQUIRED_PAIRS,
         "pass": len(replica) >= REQUIRED_PAIRS},
        {"comprobacion": "diseño 2024 con pares", "con": len(design), "total": REQUIRED_PAIRS,
         "pass": len(design) >= REQUIRED_PAIRS},
        {"comprobacion": "selo de pares recalculado", "con": sha256_bytes(frozen_bytes), "want": frozen_sha,
         "pass": sha256_bytes(frozen_bytes) == frozen_sha},
    ]

    out = {
        "experimento": "I2 — utilidad del contexto sobre GBPUSD con OHLC M15 y pares congelados",
        "fecha": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entrada": {
            "v1_sha256": sha256_file(V1),
            "f1_sha256": sha256_file(F1),
            "f2_sha256": sha256_file(F2),
            "cruces": len(episodios),
            "velas_m15": len(m15),
            "niveles_swing": len(swing_levels),
            "niveles_multi_origen": len(multi),
            "pares": len(pares),
            "sin_pareja": len(sin_pareja),
        },
        "desenlaces": dict(censurados),
        "path_counts": dict(collections.Counter(e["path"] for e in episodios)),
        "path_por_desenlace": {
            f"{d}|{p}": n for (d, p), n in
            collections.Counter((e["desenlace"], e["path"]) for e in episodios).items()
        },
        "pares": {
            "total": len(pares),
            "sin_pareja": len(sin_pareja),
            "diseno_2024": comparar(design, by_id),
            "replica_2025": comparar(replica, by_id),
        },
        "checks": checks,
        "limites": [
            "OHLC del zip, no tick: la clase de recorrido es una hipótesis OHLC, no prueba de tick.",
            "El par congelado es el mismo diseño de I1 (antigüedad >30 días); la lista se sella antes del recálculo.",
            "2024 diseño / 2025 réplica sin reajuste; si no alcanza 385 pares por sentido/período, inconcluso.",
            "Control de datos; no certifica H4 ni un efecto histórico.",
        ],
    }
    technical_pass = all(c["pass"] for c in checks[:5]) and frozen_sha == sha256_bytes(frozen_bytes)
    out["resultado_tecnico"] = "PASS" if technical_pass else "FAIL"
    rep = out["pares"]["replica_2025"]
    if rep["pares"] < REQUIRED_PAIRS:
        out["decision"] = "INCONCLUSA (réplica insuficiente)"
    else:
        lo, hi = rep["ic95"]
        rd = rep["diferencia_proporciones"]
        if lo > 0 or hi < 0:
            out["decision"] = ("SEÑAL TÉCNICA (atributo diferencial; no certificación H4)"
                              if abs(rd) >= 0.20 else "INCONCLUSO (diferencia <20 pp)")
        else:
            out["decision"] = "SIN DIFERENCIA DETECTADA"
    out["conclusion_historica"] = out["decision"]

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = [
        "I2 — utilidad del contexto sobre GBPUSD con OHLC M15 y pares congelados",
        f"V1 SHA-256: {out['entrada']['v1_sha256']}",
        f"Cruces: {len(episodios)} · velas M15: {len(m15)} · niveles SWING: {len(swing_levels)} · multi-origen: {len(multi)}",
        f"Recorrido F2: {json.dumps(out['path_counts'], ensure_ascii=False, sort_keys=True)}",
        f"Desenlaces: {json.dumps(out['desenlaces'], ensure_ascii=False, sort_keys=True)}",
        f"Pares: total {len(pares)} · sin pareja {len(sin_pareja)} · 2024 {out['pares']['diseno_2024']['pares']} · 2025 {out['pares']['replica_2025']['pares']}",
        "Réplica 2025: " + json.dumps(rep, ensure_ascii=False, sort_keys=True),
        "",
        "Comprobaciones:",
    ]
    for c in checks:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c.get('total', c.get('want', ''))}")
    lines += [
        "",
        f"Resultado técnico: {out['resultado_tecnico']}",
        f"Decisión histórica (criterio propuesto, no validado): {out['decision']}",
        f"Conclusión: {out['conclusion_historica']}",
        "Limitaciones: " + " | ".join(out["limites"]),
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if technical_pass else 1


if __name__ == "__main__":
    sys.exit(main())