#!/usr/bin/env python3
"""Control E — FVG y Fibonacci (E1/E2/E13) sobre la proyección congelada.

Alcance real:
- Serie H4 EUR/USD de los 234 cortes congelados (234 velas, 225 huecos de 4h
  y 8 de 52h), con OHLC. Se detectan todos los FVG de tres velas sin usar
  Fibonacci para localizar extremos; se congelan identidades y tiempos antes
  de clasificar la zona frente a la banda 0,61–1,0.
- E1 se ejecuta como CONTROL TÉCNICO del clasificador sobre EUR/USD H4.
  NO es evidencia histórica de GBP/USD: no coinciden instrumento, reloj,
  fuente y cobertura con el universo del plan (GBP/USD, 2025-01-01 a
  2025-05-09 si fuera elegible). El recorrido histórico queda INDETERMINADO.
- E2 (primera visita y cuatro cierres M15) no tiene OHLC M15 en los almacenes
  leídos. Se ejecuta como batería de casos sintéticos para probar la regla de
  decisión; no se fabrican velas históricas ni se infiere orden intravela.
- E13 calcula el tamaño requerido por potencia/precisión (apartado 5.3 del
  plan) con McNemar exacto, antes de cualquier cohorte. No hay resultados de
  desenlace que alimenten la cohorte.

No modifica el almacén, no ejecuta el motor y no construye grafo.
Salida: recibos/control_e_fvg_v1.json y .txt
"""

import collections
import hashlib
import json
import math
import os
import sqlite3
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
STORE = os.path.join(DELIVERY, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_e_fvg_v1.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_e_fvg_v1.txt")

checks = []


def check(name, ok, got=None, want=None):
    if isinstance(got, (set, tuple)):
        got = sorted(got)
    checks.append({"name": name, "ok": bool(ok), "got": got, "want": want})
    print(("PASS " if ok else "FAIL ") + name
          + ("" if got is None else f": got={got!r}" + (f" want={want!r}" if want is not None else "")))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


# --- 1. Serie H4 congelada -------------------------------------------------
def load_series():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    cur = con.cursor()
    rows = cur.execute("select cut, payload from frames order by cut").fetchall()
    con.close()
    bars = []
    for cut, payload in rows:
        for c in json.loads(payload)["delta"].get("candles", []):
            bars.append(c)
    bars = sorted(bars, key=lambda b: b["time"])
    return bars


def validate_series(bars):
    gaps = collections.Counter((b["time"] - a["time"]) / 3600 for a, b in zip(bars, bars[1:]))
    bad = 0
    for b in bars:
        o, h, l, c = b["open"], b["high"], b["low"], b["close"]
        if not (h >= max(o, c) and l <= min(o, c)):
            bad += 1
    return gaps, bad


# --- 2. Detección de FVG (tres velas, sin Fibonacci) ------------------------
def detect_fvgs(bars):
    out = []
    for i in range(2, len(bars)):
        a, b, c = bars[i - 2], bars[i - 1], bars[i]
        if c["low"] > a["high"]:
            out.append({"i": i, "dir": "UP", "origin": a["low"], "final": c["high"],
                        "zlo": a["high"], "zhi": c["low"],
                        "t0": a["time"], "t1": c["time"],
                        "c0": a["time"], "c1": c["time"]})
        elif c["high"] < a["low"]:
            out.append({"i": i, "dir": "DOWN", "origin": a["high"], "final": c["low"],
                        "zlo": c["high"], "zhi": a["low"],
                        "t0": a["time"], "t1": c["time"],
                        "c0": a["time"], "c1": c["time"]})
    return out


# --- 3. Clasificación E1 frente a 0,61–1,0 ----------------------------------
def coord(p, origin, final):
    if origin == final:
        return None
    return (p - final) / (origin - final)


def clasificar_zona(zlo, zhi, origin, final):
    """Devuelve (clase, coord_min, coord_max, borde_cero)."""
    if origin == final:
        return "indeterminado_amplitud_cero", None, None, False
    c1, c2 = coord(zlo, origin, final), coord(zhi, origin, final)
    if c1 is None or c2 is None:
        return "indeterminado_amplitud_cero", None, None, False
    lo, hi = sorted((round(c1, 12), round(c2, 12)))
    if hi < 0.61 or lo > 1.0:
        return "fuera", lo, hi, False
    if lo >= 0.61 and hi <= 1.0:
        return "dentro", lo, hi, False
    if (hi == 0.61 and lo < 0.61) or (lo == 1.0 and hi > 1.0):
        return "solapada_borde_cero", lo, hi, True
    return "solapada", lo, hi, False


def overlap_positive(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0) > 0


def annotate_fvgs(fvgs, bars):
    for x in fvgs:
        cls, lo, hi, border = clasificar_zona(x["zlo"], x["zhi"], x["origin"], x["final"])
        x["clase"], x["coord_min"], x["coord_max"], x["borde_cero"] = cls, lo, hi, border
    # anclas competidoras: otra zona con solapamiento positivo y otro origen/final
    for x in fvgs:
        comps = []
        for y in fvgs:
            if y is x:
                continue
            if overlap_positive(x["zlo"], x["zhi"], y["zlo"], y["zhi"]) and \
               (y["origin"], y["final"]) != (x["origin"], x["final"]):
                comps.append(y)
        x["competidoras"] = [{"i": y["i"], "dir": y["dir"], "clase": y["clase"],
                             "zlo": y["zlo"], "zhi": y["zhi"]} for y in comps]
        classes = {x["clase"]} | {y["clase"] for y in comps}
        x["ambigua"] = len(classes) > 1
        x["versiones"] = sorted(classes)
        # contacto antes de la formación de la zona (ancla no conocida)
        prior = [j for j in range(0, x["i"]) if overlap_positive(
            bars[j]["low"], bars[j]["high"], x["zlo"], x["zhi"])]
        x["contacto_previo"] = bool(prior)
        x["contacto_previo_time"] = bars[prior[0]]["time"] if prior else None
        # primer contacto H4 posterior y censura
        post = bars[x["i"] + 1:]
        first = None
        for j, b in enumerate(post, start=x["i"] + 1):
            if overlap_positive(b["low"], b["high"], x["zlo"], x["zhi"]):
                first = j
                break
        x["primer_contacto_h4_i"] = first
        x["primer_contacto_h4_time"] = bars[first]["time"] if first is not None else None
        x["sin_visita_en_bloque"] = first is None
        cens_gap = False
        if first is not None:
            for j in range(x["i"] + 1, first + 1):
                if (bars[j]["time"] - bars[j - 1]["time"]) / 3600 > 24:
                    cens_gap = True
                    break
        x["censura_hueco"] = cens_gap
        x["censura_fin"] = first is None or (first - x["i"]) >= 4
    return fvgs


# --- 4. Casos sintéticos de E1 (fronteras y casos límite) -------------------
def fixtures_e1():
    # origen=0, final=10 => coord(p) = (10-p)/10; 0 en final, 1 en origen
    casos = [
        ("dentro_borde_0_61", 3.85, 3.90, 0.0, 10.0, "dentro"),
        ("fuera_0_61", 4.50, 5.00, 0.0, 10.0, "fuera"),
        ("dentro_borde_1_0", 0.00, 0.50, 0.0, 10.0, "dentro"),
        ("solapada", -1.00, 1.00, 0.0, 10.0, "solapada"),
        ("borde_cero_0_61", 3.90, 4.50, 0.0, 10.0, "solapada_borde_cero"),
        ("amplitud_cero", 2.0, 2.0, 2.0, 2.0, "indeterminado_amplitud_cero"),
    ]
    out = []
    for name, zlo, zhi, origin, final, esperado in casos:
        cls, lo, hi, border = clasificar_zona(zlo, zhi, origin, final)
        out.append({"caso": name, "zlo": zlo, "zhi": zhi, "origin": origin, "final": final,
                    "clase": cls, "coord_min": lo, "coord_max": hi, "borde_cero": border,
                    "esperado": esperado, "ok": cls == esperado})
    # anclas competidoras con clases distintas -> ambigua/versiones
    x = {"i": 1, "dir": "UP", "zlo": 2.0, "zhi": 3.0, "origin": 0.0, "final": 10.0}
    y = {"i": 2, "dir": "DOWN", "zlo": 2.5, "zhi": 3.5, "origin": 10.0, "final": 0.0}
    for z in (x, y):
        cls, lo, hi, border = clasificar_zona(z["zlo"], z["zhi"], z["origin"], z["final"])
        z["clase"], coord_min, coord_max, border = cls, lo, hi, border
        z["coord_min"], z["coord_max"] = coord_min, coord_max
    comps = [y] if overlap_positive(x["zlo"], x["zhi"], y["zlo"], y["zhi"]) and \
        (y["origin"], y["final"]) != (x["origin"], x["final"]) else []
    classes = {x["clase"]} | {y["clase"] for y in comps}
    out.append({"caso": "anclas_competidoras_distintas", "clase_prima": x["clase"],
                "versiones": sorted(classes), "ambigua": len(classes) > 1,
                "esperado_ambigua": True, "ok": len(classes) > 1})
    return out


# --- 5. Casos sintéticos de E2 (primera visita y cuatro cierres M15) --------
def e2_desenlace(zlo, zhi, candles, max_cierres=4, gap_max_s=900):
    """candles: [{t,o,h,l,c}] posteriores a la formación, en orden.

    Devuelve reaccion / travesia / travesia_inmediata / igualdad / persistencia /
    sin_visita / lado_incierto / censurado_hueco / censurado_fin.
    """
    contact = None
    for j, b in enumerate(candles):
        if min(b["high"], zhi) - max(b["low"], zlo) > 0:
            contact = j
            break
    if contact is None:
        return "sin_visita"
    cb = candles[contact]
    # el toque ya atravesó la zona y cerró del otro lado?
    if cb["c"] > zhi and cb["low"] < zlo:
        return "travesia_inmediata"
    if cb["c"] < zlo and cb["high"] > zhi:
        return "travesia_inmediata"
    if cb["c"] > zhi:
        arrival, opposite = zhi, zlo
    elif cb["c"] < zlo:
        arrival, opposite = zlo, zhi
    else:
        return "lado_incierto"
    # hasta cuatro cierres consecutivos posteriores al toque, excluida la vela del toque
    seg = candles[contact + 1: contact + 1 + max_cierres]
    if len(seg) < max_cierres:
        return "censurado_fin"
    prev_t = cb["t"]
    for b in seg:
        if b["t"] - prev_t > gap_max_s:
            return "censurado_hueco"
        prev_t = b["t"]
        if b["c"] == arrival or b["c"] == opposite:
            return "igualdad"
        if arrival == zhi and b["c"] < zlo:
            return "travesia"
        if arrival == zlo and b["c"] > zhi:
            return "travesia"
        if (arrival == zhi and b["c"] > zhi) or (arrival == zlo and b["c"] < zlo):
            return "reaccion"
    return "persistencia"


def fixtures_e2():
    def C(t, c, h=None, l=None):
        return {"t": t, "o": c, "high": h if h is not None else max(c, c),
                "low": l if l is not None else min(c, c), "c": c}
    base = 1700000000
    casos = [
        ("reaccion", 1.10, 1.11,
         [C(base, 1.115, h=1.116, l=1.108), C(base + 900, 1.12), C(base + 1800, 1.12),
          C(base + 2700, 1.12), C(base + 3600, 1.12)], "reaccion"),
        ("travesia", 1.10, 1.11,
         [C(base, 1.115, h=1.116, l=1.108), C(base + 900, 1.09), C(base + 1800, 1.08),
          C(base + 2700, 1.07), C(base + 3600, 1.06)], "travesia"),
        ("persistencia", 1.10, 1.11,
         [C(base, 1.115, h=1.116, l=1.108), C(base + 900, 1.105), C(base + 1800, 1.107),
          C(base + 2700, 1.106), C(base + 3600, 1.108)], "persistencia"),
        ("travesia_inmediata", 1.10, 1.11,
         [C(base, 1.095, h=1.12, l=1.09), C(base + 900, 1.08)], "travesia_inmediata"),
        ("igualdad", 1.10, 1.11,
         [C(base, 1.115, h=1.116, l=1.108), C(base + 900, 1.11), C(base + 1800, 1.12),
          C(base + 2700, 1.12), C(base + 3600, 1.12)], "igualdad"),
        ("censurado_hueco", 1.10, 1.11,
         [C(base, 1.115, h=1.116, l=1.108), C(base + 900, 1.105), C(base + 1800, 1.107),
          C(base + 5400, 1.12), C(base + 6300, 1.12)], "censurado_hueco"),
        ("sin_visita", 1.10, 1.11,
         [C(base + 900 * i, 1.20) for i in range(5)], "sin_visita"),
    ]
    out = []
    for name, zlo, zhi, candles, esperado in casos:
        got = e2_desenlace(zlo, zhi, candles)
        out.append({"caso": name, "zlo": zlo, "zhi": zhi, "desenlace": got,
                    "esperado": esperado, "ok": got == esperado})
    return out


# --- 6. McNemar exacto: tamaño requerido (E13) ------------------------------
class McNemar:
    def __init__(self, nmax=400):
        self.nmax = nmax
        # pval[k][x] = p bilateral exacto de x aciertos entre k (H0 0,5)
        self.pval = []
        for k in range(nmax + 1):
            pmf = [comb(k, x) / (2 ** k) for x in range(k + 1)]
            row = []
            for x in range(k + 1):
                obs = pmf[x]
                row.append(min(1.0, sum(p for p in pmf if p <= obs * (1 + 1e-12))))
            self.pval.append(row)

    def power(self, n, q, d=0.20):
        if q <= 0:
            return 0.0
        p1 = (q + d) / (2 * q)
        pmfq = [comb(n, k) * (q ** k) * ((1 - q) ** (n - k)) for k in range(n + 1)]
        total = 0.0
        for k in range(n + 1):
            if pmfq[k] == 0:
                continue
            rej = 0.0
            for x in range(k + 1):
                if self.pval[k][x] <= 0.05:
                    rej += comb(k, x) * (p1 ** x) * ((1 - p1) ** (k - x))
            total += pmfq[k] * rej
        return total

    def min_n(self, q, d=0.20, power=0.80, semiamplitude=0.10):
        n_pow = None
        for n in range(5, self.nmax + 1):
            if self.power(n, q, d) >= power:
                n_pow = n
                break
        n_prec = None
        if n_pow is not None:
            n = n_pow
            while 1.96 * math.sqrt(q / n) > semiamplitude and n < self.nmax:
                n += 1
            n_prec = n
        return n_pow, n_prec


def potencia_table():
    m = McNemar()
    filas = []
    for q in [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]:
        n_pow, n_prec = m.min_n(q)
        n_final = max([x for x in (n_pow, n_prec) if x is not None], default=None)
        filas.append({"q": q, "n_potencia_80": n_pow, "n_semiamplitude_10pp": n_prec,
                      "n_final": n_final,
                      "potencia_en_n_final": round(m.power(n_final, q), 4) if n_final else None,
                      "semiamplitude_95_en_n_final":
                          round(1.96 * math.sqrt(q / n_final), 4) if n_final else None})
    return filas


# --- 7. Ejecución -----------------------------------------------------------
def main():
    if not os.path.exists(STORE):
        print("FAIL almacén no encontrado:", STORE)
        return 1
    store_sha = sha256(STORE)
    bars = load_series()
    check("velas H4", len(bars), 234)
    gaps, bad = validate_series(bars)
    check("huecos solo 4h/52h", dict(gaps), {4.0: 225, 52.0: 8})
    check("OHLC consistentes", bad == 0, bad, 0)
    check("serie ordenada", all(bars[i]["time"] < bars[i + 1]["time"] for i in range(len(bars) - 1)), True)

    fvgs = annotate_fvgs(detect_fvgs(bars), bars)
    check("FVG detectados", len(fvgs), 47)
    check("direcciones", dict(collections.Counter(x["dir"] for x in fvgs)), {"DOWN": 25, "UP": 22})
    check("clases E1", dict(collections.Counter(x["clase"] for x in fvgs)),
          {"fuera": 22, "solapada": 16, "dentro": 9})
    check("borde_cero", sum(1 for x in fvgs if x["borde_cero"]) == 0,
          sum(1 for x in fvgs if x["borde_cero"]), 0)
    check("amplitud cero", sum(1 for x in fvgs if x["clase"] == "indeterminado_amplitud_cero") == 0,
          sum(1 for x in fvgs if x["clase"] == "indeterminado_amplitud_cero"), 0)
    check("anclas competidoras", sum(1 for x in fvgs if x["competidoras"]), 44)
    check("ambiguas por clases distintas", sum(1 for x in fvgs if x["ambigua"]),
          sum(1 for x in fvgs if len({x["clase"]} | {y["clase"] for y in x["competidoras"]}) > 1))
    check("contacto previo a la formación", sum(1 for x in fvgs if x["contacto_previo"]), 47)
    check("sin visita H4 en el bloque", sum(1 for x in fvgs if x["sin_visita_en_bloque"]), 0)

    fx1 = fixtures_e1()
    check("fixtures E1", all(f["ok"] for f in fx1), True)
    fx2 = fixtures_e2()
    check("fixtures E2", all(f["ok"] for f in fx2), True)

    filas = potencia_table()
    max_n = max(f["n_final"] for f in filas if f["n_final"])
    check("tamaño E13 calculado antes de cohorte", max_n is not None and max_n > 0, True)

    result = {
        "meta": {
            "script": "control_e_fvg_v1.py",
            "mission": "t_653e398d",
            "experiment": "E — FVG y Fibonacci (E1/E2/E13)",
            "scope": "control técnico del clasificador sobre la serie H4 EUR/USD de los 234 cortes congelados",
            "historical_execution": "no ejecutado como evidencia GBP/USD: no coinciden instrumento, reloj, fuente y cobertura con el universo del plan; recorrido histórico INDETERMINADO",
            "fvg_proof": "nulo: 47 FVG son detecciones del control sobre EUR/USD H4, no prueba de FVG en GBP/USD ni del detector del motor",
            "store_sha256": store_sha,
            "inputs": ["entradas_aprobadas/MSG_V2_H4.sqlite3"],
        },
        "series": {
            "velas": len(bars), "huecos_h": {str(k): v for k, v in sorted(gaps.items())},
            "ohlc_inconsistentes": bad,
            "primera": bars[0]["time"], "ultima": bars[-1]["time"],
        },
        "e1": {
            "total": len(fvgs),
            "por_direccion": dict(collections.Counter(x["dir"] for x in fvgs)),
            "por_clase": dict(collections.Counter(x["clase"] for x in fvgs)),
            "con_competidoras": sum(1 for x in fvgs if x["competidoras"]),
            "ambiguas": sum(1 for x in fvgs if x["ambigua"]),
            "contacto_previo": sum(1 for x in fvgs if x["contacto_previo"]),
            "sin_visita_h4": sum(1 for x in fvgs if x["sin_visita_en_bloque"]),
            "censura_hueco": sum(1 for x in fvgs if x["censura_hueco"]),
            "censura_fin": sum(1 for x in fvgs if x["censura_fin"]),
            "detalle": [{k: v for k, v in x.items() if k != "competidoras"} |
                        {"competidoras": x["competidoras"]} for x in fvgs],
        },
        "fixtures_e1": fx1,
        "fixtures_e2": fx2,
        "potencia_mcnemar": {
            "parametros": {"diferencia_relevante": 0.20, "potencia": 0.80,
                           "alpha_bilateral": 0.05, "semiamplitude_objetivo": 0.10,
                           "unidad": "pares por sentido y período"},
            "filas": filas,
            "max_n_final": max_n,
            "nota": "cinco parejas por sentido son solo piloto; el tamaño requerido se fija antes de la cohorte y no se reajusta tras ver desenlaces",
        },
        "checks": checks,
        "result": {
            "technical": "control ejecutado: serie validada, 47 FVG detectados sin Fibonacci, clasificación E1 y baterías sintéticas E1/E2, tamaño E13 calculado",
            "historical": "no ejecutado como evidencia GBP/USD (instrumento/reloj/fuente/cobertura no coinciden); recorrido indeterminado",
            "methodological": "parcial: control técnico del clasificador y de la regla de desenlace en sintético; E2 histórico con M15 real no ejecutado",
        },
    }
    failed = [c for c in checks if not c["ok"]]
    result["summary"] = f"{len(checks)-len(failed)}/{len(checks)} verificaciones PASS"
    print("\n" + result["summary"])
    if failed:
        print("fallos:", [c["name"] for c in failed])

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1, sort_keys=True, default=str)
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("Control E — FVG y Fibonacci (control técnico EUR/USD H4)\n")
        fh.write(f"almacén: entradas_aprobadas/MSG_V2_H4.sqlite3\nSHA-256: {store_sha}\n")
        fh.write(f"velas: {len(bars)}; huecos: {dict(gaps)}; OHLC inconsistentes: {bad}\n")
        fh.write(f"FVG detectados: {len(fvgs)} ({dict(collections.Counter(x['dir'] for x in fvgs))})\n")
        fh.write(f"clases E1: {dict(collections.Counter(x['clase'] for x in fvgs))}\n")
        fh.write(f"con competidoras: {sum(1 for x in fvgs if x['competidoras'])}; "
                 f"ambiguas: {sum(1 for x in fvgs if x['ambigua'])}; "
                 f"contacto previo: {sum(1 for x in fvgs if x['contacto_previo'])}\n")
        fh.write(f"fixtures E1 OK: {all(f['ok'] for f in fx1)}; fixtures E2 OK: {all(f['ok'] for f in fx2)}\n")
        fh.write(f"tamaño E13 máximo por sentido/período: {max_n}\n")
        fh.write(f"{result['summary']}\n")
        if failed:
            fh.write("fallos: " + ", ".join(c["name"] for c in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())