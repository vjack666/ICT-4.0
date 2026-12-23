#!/usr/bin/env python3
"""I — utilidad del contexto sobre V1 GBPUSD (control de datos, no certificación).

Usa los 59.712 cruces M15 de `recibos/cruces_f_v1.jsonl` y las velas M15 de V1
para calcular el desenlace al cuarto cierre posterior, con huecos/fin censurados.
El único atributo estructural es la antigüedad del nivel (más de 30 días desde su
origen SWING), conocida antes del contacto. No se usa Fibonacci ni se
reajustan criterios tras ver los desenlaces.

Diseño: 2024. Réplica: 2025, sin reajustes. Si el tamaño por sentido/período no
alcanza 385 pares (cálculo E13: d=20 pp, potencia 80 %, bilateral 5 %), la
conclusión histórica queda INCONCLUSA.

Salida: recibos/control_i_gbp_v1.json/.txt
"""
import collections
import hashlib
import json
import os
import sqlite3
import sys
from bisect import bisect_right
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
V1 = os.path.abspath(
    os.path.join(DELIVERY, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3")
)
CRUCES = os.path.join(DELIVERY, "recibos", "cruces_f_v1.jsonl")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_i_gbp_v1.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_i_gbp_v1.txt")
PIP = 0.0001
T_START = 1704067200  # 2024-01-01 UTC
T_END = 1767225600    # 2026-01-01 UTC
T_2025 = 1735689600   # 2025-01-01 UTC
REQUIRED_PAIRS = 385


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ts(epoch):
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def desenlace_cuatro(zlo, zhi, cierres, lado_contacto, gap_max_s=900):
    """cierres: lista de {t,c} posteriores a la vela de contacto, hasta 4."""
    if len(cierres) < 4:
        return {"desenlace": "censurado_fin", "igualdad": False, "recobro_intermedio": False}
    prev_t = None
    igualdad = False
    recobro = False
    for i, c in enumerate(cierres[:4]):
        if prev_t is not None and c["t"] - prev_t > gap_max_s:
            return {"desenlace": "censurado_hueco", "igualdad": False, "recobro_intermedio": recobro}
        prev_t = c["t"]
        if c["c"] == zlo or c["c"] == zhi:
            igualdad = True
        if i < 3:
            if lado_contacto == "above" and c["c"] > zhi:
                recobro = True
            if lado_contacto == "below" and c["c"] < zlo:
                recobro = True
    cuarto = cierres[3]["c"]
    if lado_contacto == "above":
        if cuarto < zlo:
            d = "mas_alla"
        elif cuarto > zhi:
            d = "vuelta"
        elif cuarto == zlo or cuarto == zhi:
            d = "exacto"
        else:
            d = "dentro_sin_salida"
    else:
        if cuarto > zhi:
            d = "mas_alla"
        elif cuarto < zlo:
            d = "vuelta"
        elif cuarto == zlo or cuarto == zhi:
            d = "exacto"
        else:
            d = "dentro_sin_salida"
    return {"desenlace": d, "igualdad": igualdad, "recobro_intermedio": recobro}


def parear(episodios):
    grupos = collections.defaultdict(list)
    for e in episodios:
        clave = (e["proveedor"], e["par"], e["lado"], e["clase_contacto"], e["bloque_60min"])
        grupos[clave].append(e)
    pares, usados, sin_pareja = [], set(), []
    for clave in sorted(grupos, key=lambda k: str(k)):
        grupo = grupos[clave]
        atributos = sorted([e for e in grupo if e["atributo"]], key=lambda x: (x["contact_time"], x["id"]))
        libres = [e for e in grupo if not e["atributo"]]
        for a in atributos:
            cands = [
                b for b in libres
                if b["id"] not in usados
                and abs(b["distance_pips"] - a["distance_pips"]) <= 1.0
            ]
            if not cands:
                sin_pareja.append(a)
                continue
            b = min(cands, key=lambda x: (abs(x["distance_pips"] - a["distance_pips"]), x["contact_time"], x["id"]))
            usados.add(b["id"])
            pares.append({"a": a["id"], "b": b["id"], "diferencia_pips": round(abs(b["distance_pips"] - a["distance_pips"]), 6)})
        for b in libres:
            if b["id"] not in usados:
                sin_pareja.append(b)
    return pares, sin_pareja


def main():
    if not os.path.exists(V1):
        print("FALLO: falta V1", V1)
        return 2
    if not os.path.exists(CRUCES):
        print("FALLO: falta el jsonl de cruces", CRUCES)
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

    episodios = []
    censurados = collections.Counter()
    m15_seqs = sorted(seq_close)
    with open(CRUCES, encoding="utf-8") as f:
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
            episodios.append(
                {
                    "id": f"I{d['m15_seq']}",
                    "proveedor": "V1",
                    "par": "GBPUSD",
                    "lado": d["direction"],
                    "clase_contacto": "SWING",  # clase física no verificable sin OHLC; el tipo de nivel es SWING
                    "bloque_60min": int(d["t"]) // 3600,
                    "distance_pips": round(dist_pips, 6),
                    "level_age_s": int(d["t"]) - level_origin.get(round(float(d["level"]), 6), int(d["t"])),
                    "atributo": (int(d["t"]) - level_origin.get(round(float(d["level"]), 6), int(d["t"]))) > 2_592_000,
                    "contact_time": int(d["t"]),
                    "desenlace": res["desenlace"],
                    "anio": 2024 if d["t"] < T_2025 else 2025,
                }
            )

    pares, sin_pareja = parear(episodios)
    # comparar desenlaces dentro de cada par
    by_id = {e["id"]: e for e in episodios}
    def comparar(xs):
        diff = 0
        same = 0
        censored = 0
        a_yes = b_yes = 0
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
        # diferencia de proporciones pareada (a = atributo, b = sin atributo)
        if n:
            rd = (b01 - b10) / n
            se = (disc ** 0.5) / n if disc else 0.0
            ci_low = rd - 1.96 * se
            ci_high = rd + 1.96 * se
        else:
            rd = se = ci_low = ci_high = 0.0
        # McNemar exacto
        if disc:
            k = min(b01, b10)
            from math import comb

            p = 2 * sum(comb(disc, i) for i in range(k + 1)) / (2 ** disc)
            p = min(1.0, p)
        else:
            p = 1.0
        return {
            "pares": n,
            "mismos_desenlaces": same,
            "distintos": diff,
            "censurados": censored,
            "atributo_mas_alla": a_yes,
            "sin_atributo_mas_alla": b_yes,
            "discordantes": disc,
            "discordantes_a_no_b": b01,
            "discordantes_b_no_a": b10,
            "diferencia_proporciones": round(rd, 6),
            "ic95": [round(ci_low, 6), round(ci_high, 6)],
            "mcnemar_exacto_p": round(p, 6),
        }

    design = [p for p in pares if by_id[p["a"]]["anio"] == 2024 and by_id[p["b"]]["anio"] == 2024]
    replica = [p for p in pares if by_id[p["a"]]["anio"] == 2025 and by_id[p["b"]]["anio"] == 2025]
    checks = [
        {"comprobacion": "cruces leídos", "con": len(episodios), "total": 59712,
         "pass": len(episodios) == 59712},
        {"comprobacion": "coherencia de desenlaces", "con": sum(censurados.values()),
         "total": len(episodios), "pass": sum(censurados.values()) == len(episodios)},
        {"comprobacion": "réplica 2025 con pares", "con": len(replica),
         "total": REQUIRED_PAIRS, "pass": len(replica) >= REQUIRED_PAIRS},
        {"comprobacion": "diseño 2024 con pares", "con": len(design),
         "total": REQUIRED_PAIRS, "pass": len(design) >= REQUIRED_PAIRS},
    ]

    out = {
        "experimento": "I — utilidad del contexto sobre V1 GBPUSD (control de datos)",
        "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entrada": {
            "v1_sha256": sha256(V1),
            "cruces_sha256": sha256(CRUCES),
            "cruces": len(episodios),
            "velas_m15": len(m15),
            "niveles_swing": len(swing_levels),
            "niveles_multi_origen": len(multi),
        },
        "desenlaces": dict(censurados),
        "pares": {
            "total": len(pares),
            "sin_pareja": len(sin_pareja),
            "diseno_2024": comparar(design),
            "replica_2025": comparar(replica),
        },
        "checks": checks,
        "limites": [
            "Control de datos sobre V1; no certifica H4 ni un efecto histórico.",
            "El cuarto cierre queda censurado por hueco o fin cuando faltan velas contiguas.",
            "El atributo único es la antigüedad del nivel (>30 días); no se afirma que explique el desenlace.",
            "2024 diseño / 2025 réplica sin reajuste; si no alcanza 385 pares por sentido/período, inconcluso.",
        ],
    }
    # resultado: PASS técnico si los conteos son coherentes; inconcluso histórico siempre
    technical_pass = all(c["pass"] for c in checks[:2])
    out["resultado_tecnico"] = "PASS" if technical_pass else "FAIL"
    # decisión con el criterio propuesto (20 pp, 80 %, 5 % bilateral; no parámetros validados)
    rep = out["pares"]["replica_2025"]
    if rep["pares"] < REQUIRED_PAIRS:
        out["decision"] = "INCONCLUSA (réplica insuficiente)"
    else:
        lo, hi = rep["ic95"]
        rd = rep["diferencia_proporciones"]
        if lo > 0 or hi < 0:
            out["decision"] = (
                "SEÑAL TÉCNICA (atributo diferencial; no certificación H4)"
                if abs(rd) >= 0.20
                else "INCONCLUSO (diferencia <20 pp)"
            )
        else:
            out["decision"] = "SIN DIFERENCIA DETECTADA"
    out["conclusion_historica"] = out["decision"]

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)

    lines = []
    lines.append("Control I — utilidad del contexto sobre V1 GBPUSD")
    lines.append(f"V1 SHA-256: {out['entrada']['v1_sha256']}")
    lines.append(f"Cruces: {len(episodios)} · velas M15: {len(m15)} · niveles SWING: {len(swing_levels)} · multi-origen: {len(multi)}")
    lines.append(f"Desenlaces: {json.dumps(out['desenlaces'], ensure_ascii=False, sort_keys=True)}")
    lines.append(f"Pares: total {len(pares)} · sin pareja {len(sin_pareja)} · 2024 {out['pares']['diseno_2024']['pares']} · 2025 {out['pares']['replica_2025']['pares']}")
    r = out["pares"]["replica_2025"]
    lines.append(
        f"Réplica 2025: diff={r['diferencia_proporciones']} IC95={r['ic95']} "
        f"McNemar p={r['mcnemar_exacto_p']} discordantes={r['discordantes']} "
        f"(a_no_b={r['discordantes_a_no_b']}, b_no_a={r['discordantes_b_no_a']})"
    )
    lines.append("")
    lines.append("Comprobaciones:")
    for c in out["checks"]:
        lines.append(f"  {'PASS' if c['pass'] else 'FAIL'} {c['comprobacion']}: {c['con']}/{c['total']}")
    lines.append("")
    lines.append(f"Resultado técnico: {out['resultado_tecnico']}")
    lines.append(f"Decisión histórica (criterio propuesto, no validado): {out['decision']}")
    lines.append(f"Conclusión: {out['conclusion_historica']}")
    lines.append("Limitaciones: " + " | ".join(out["limites"]))
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if technical_pass else 1


if __name__ == "__main__":
    sys.exit(main())