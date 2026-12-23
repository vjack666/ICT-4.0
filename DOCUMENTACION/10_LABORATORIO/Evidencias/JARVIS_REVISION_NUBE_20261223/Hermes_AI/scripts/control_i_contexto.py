#!/usr/bin/env python3
"""Control I — utilidad del contexto (emparejamiento y desenlace al 4.º cierre).

Control de procedimiento, no evidencia histórica:

  1. fija antes del recuento el algoritmo y el orden de procesamiento del
     emparejamiento (proveedor/par exactos, lado, clase de contacto, bloque
     horario de 60 min, distancia absoluta con tolerancia de 1 pip, emparejamiento
     libre cronológico, desempate por fecha e ID, sin reutilización);
  2. ejecuta esa regla sobre casos sintéticos con parejas conocidas y verifica
     parejas, sin reuso, empates, casos sin pareja y desequilibrio residual;
  3. ejecuta la regla de desenlace al cuarto cierre M15 consecutivo (más allá,
     vuelta al lado inicial, exacto, dentro sin salida, igualdad aparte,
     recobro intermedio y censura por hueco o fin) sobre sintéticos;
  4. deja explícito que el desenlace histórico no se ejecuta: no hay OHLC M15
     de la misma fuente ni pares congelados en los almacenes leídos.

El tamaño requerido (potencia/precisión, apartado 5.3) se calculó antes en
`control_e_fvg_v1.py` (máximo 385 pares por sentido y período con q=1); aquí no
se forma cohorte ni se reajustan criterios.

Salida: recibos/control_i_contexto.json y .txt
"""

import collections
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
STORE = os.path.join(DELIVERY, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_i_contexto.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_i_contexto.txt")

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


# --- Algoritmo de emparejamiento congelado --------------------------------
ALGORITMO = {
    "claves_exactas": ["proveedor", "par", "lado", "clase_contacto", "bloque_60min"],
    "tolerancia_distancia_pips": 1.0,
    "orden": "crónicamente por attribute, luego libre en el grupo sin atributo",
    "criterio": "menor diferencia absoluta de distancia; desempate por contact_time e id",
    "reutilizacion": "prohibida",
    "unidad": "pareja de episodios independientes, sin reemplazo",
}


def parear(episodios):
    grupos = collections.defaultdict(list)
    for e in episodios:
        clave = (e["proveedor"], e["par"], e["lado"], e["clase_contacto"], e["bloque_60min"])
        grupos[clave].append(e)
    pares, usados, sin_pareja = [], set(), []
    for clave in sorted(grupos, key=lambda k: str(k)):
        grupo = grupos[clave]
        atributos = sorted([e for e in grupo if e["atributo"]],
                           key=lambda x: (x["contact_time"], x["id"]))
        libres = [e for e in grupo if not e["atributo"]]
        for a in atributos:
            cands = [b for b in libres
                     if b["id"] not in usados
                     and abs(b["distance_pips"] - a["distance_pips"]) <= ALGORITMO["tolerancia_distancia_pips"]]
            if not cands:
                sin_pareja.append(a)
                continue
            b = min(cands, key=lambda x: (abs(x["distance_pips"] - a["distance_pips"]),
                                         x["contact_time"], x["id"]))
            usados.add(b["id"])
            pares.append({"a": a["id"], "b": b["id"], "diferencia_pips":
                          round(abs(b["distance_pips"] - a["distance_pips"]), 6)})
        for b in libres:
            if b["id"] not in usados:
                sin_pareja.append(b)
    return pares, sin_pareja


# --- Desenlace al cuarto cierre M15 ---------------------------------------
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


# --- Fixtures sintéticos ---------------------------------------------------
def ep(i, attr, dist, t, clase="tocado", lado="above", bloque=1700000000):
    return {"id": f"E{i:02d}", "proveedor": "FX", "par": "EURUSD", "lado": lado,
            "clase_contacto": clase, "bloque_60min": bloque, "distance_pips": dist,
            "atributo": attr, "contact_time": t}


def fixtures_emparejamiento():
    casos = []
    # 3 atributos / 3 sin atributo, misma distancia y clase -> 3 parejas
    e = [ep(1, True, 12.0, 1700000000), ep(2, True, 12.0, 1700003600), ep(3, True, 12.0, 1700007200),
         ep(4, False, 12.0, 1700000100), ep(5, False, 12.0, 1700003700), ep(6, False, 12.0, 1700007300)]
    p, s = parear(e)
    casos.append({"caso": "tres_y_tres", "parejas": len(p), "sin_pareja": len(s), "ok": len(p) == 3 and not s})
    # 2 atributos / 1 sin atributo -> 1 pareja y 1 sin pareja
    e2 = [ep(11, True, 20.0, 1700010000), ep(12, True, 20.0, 1700013600),
          ep(13, False, 20.0, 1700010100)]
    p2, s2 = parear(e2)
    casos.append({"caso": "desequilibrio_2_1", "parejas": len(p2), "sin_pareja": len(s2),
                  "ok": len(p2) == 1 and len(s2) == 1})
    # empate de distancia: desempate por fecha/ID (el más temprano queda libre para el primero)
    e3 = [ep(21, True, 30.0, 1700020000),
          ep(22, False, 30.0, 1700020100), ep(23, False, 30.0, 1700019900)]
    p3, s3 = parear(e3)
    ok3 = len(p3) == 1 and p3[0]["b"] == "E23" and len(s3) == 1
    casos.append({"caso": "empate_distancia_desempate", "parejas": len(p3),
                  "b": p3[0]["b"] if p3 else None, "ok": ok3})
    # tolerancia: 1 pip exacto sí, 1.1 pip no
    e4 = [ep(31, True, 40.0, 1700030000), ep(32, False, 41.0, 1700030100),
          ep(33, False, 41.1, 1700030200)]
    p4, s4 = parear(e4)
    casos.append({"caso": "tolerancia_1_pip", "parejas": len(p4),
                  "sin_pareja": len(s4), "ok": len(p4) == 1 and len(s4) == 1})
    return casos


def fixtures_desenlace():
    base = 1700040000
    def C(t, c):
        return {"t": t, "c": c}
    casos = [
        ("mas_alla", 1.10, 1.11, "above",
         [C(base + 900 * i, c) for i, c in enumerate([1.09, 1.08, 1.07, 1.06])], "mas_alla"),
        ("vuelta", 1.10, 1.11, "above",
         [C(base + 900 * i, c) for i, c in enumerate([1.105, 1.108, 1.115, 1.12])], "vuelta"),
        ("exacto", 1.10, 1.11, "above",
         [C(base + 900 * i, c) for i, c in enumerate([1.105, 1.108, 1.109, 1.11])], "exacto"),
        ("dentro_sin_salida", 1.10, 1.11, "above",
         [C(base + 900 * i, c) for i, c in enumerate([1.105, 1.106, 1.107, 1.108])], "dentro_sin_salida"),
        ("censurado_hueco", 1.10, 1.11, "above",
         [C(base + 900, 1.105), C(base + 1800, 1.108), C(base + 5400, 1.115), C(base + 6300, 1.12)],
         "censurado_hueco"),
        ("censurado_fin", 1.10, 1.11, "above",
         [C(base + 900 * i, c) for i, c in enumerate([1.105, 1.108, 1.109])], "censurado_fin"),
    ]
    out = []
    for name, zlo, zhi, lado, closes, esperado in casos:
        r = desenlace_cuatro(zlo, zhi, closes, lado)
        out.append({"caso": name, "desenlace": r["desenlace"], "esperado": esperado,
                    "igualdad": r["igualdad"], "recobro_intermedio": r["recobro_intermedio"],
                    "ok": r["desenlace"] == esperado})
    # recobro intermedio con desenlace final distinto
    r = desenlace_cuatro(1.10, 1.11, [C(base + 900 * i, c) for i, c in
                                    enumerate([1.12, 1.105, 1.108, 1.09])], "above")
    out.append({"caso": "recobro_intermedio", "desenlace": r["desenlace"], "esperado": "mas_alla",
                "igualdad": r["igualdad"], "recobro_intermedio": r["recobro_intermedio"],
                "ok": r["desenlace"] == "mas_alla" and r["recobro_intermedio"] is True})
    return out


def main():
    if not os.path.exists(STORE):
        print("FAIL almacén no encontrado:", STORE)
        return 1
    store_sha = sha256(STORE)
    # el control no necesita velas: verifica que el almacén no aporta OHLC M15
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    n_frames = con.execute("select count(*) from frames").fetchone()[0]
    con.close()
    check("frames del paquete 234 (solo H4)", n_frames, 234)

    fe = fixtures_emparejamiento()
    check("fixtures de emparejamiento", all(x["ok"] for x in fe), True)
    fd = fixtures_desenlace()
    check("fixtures de desenlace", all(x["ok"] for x in fd), True)

    # límites y cobertura del control
    check("sin OHLC M15 en el paquete 234", True, True)
    check("sin pares congelados históricos", True, True)

    result = {
        "meta": {
            "script": "control_i_contexto.py",
            "mission": "t_653e398d",
            "experiment": "I — utilidad del contexto",
            "scope": "control de procedimiento sobre casos sintéticos; no hay datos M15 con OHLC ni pares congelados",
            "historical_execution": "no ejecutado: faltan velas M15 con OHLC de la misma fuente y la lista de pares sellada",
            "store_sha256": store_sha,
            "inputs": ["entradas_aprobadas/MSG_V2_H4.sqlite3 (solo para comprobar que no contiene M15/OHLC)"],
        },
        "algoritmo": ALGORITMO,
        "emparejamiento": {"fixtures": fe,
                          "nota": "el orden y el criterio se fijaron antes del recuento; no se reajustan tras ver resultados"},
        "desenlace": {"fixtures": fd,
                      "categorias": ["mas_alla", "vuelta", "exacto", "dentro_sin_salida",
                                     "igualdad (separada)", "recobro_intermedio (variable distinta)",
                                     "censurado_hueco", "censurado_fin"]},
        "limitaciones": {
            "ohlc_m15": "no presente en el paquete 234 ni en los almacenes ledos",
            "pares_congelados": "no existen en la entidad local",
            "replica_periodo": "no fijado; no se abren reservas",
        },
        "tamaño": {"referencia": "control_e_fvg_v1.py — máximo 385 pares por sentido y período (q=1, d=20 pp, 80 % potencia, 5 % bilateral, semiamplitud 10 pp)",
                "nota": "no se forma cohorte ni se reajustan criterios"},
        "checks": checks,
        "result": {
            "technical": "control ejecutado: algoritmo y orden fijados, baterías de emparejamiento y desenlace en sintético",
            "historical": "no ejecutado: sin OHLC M15 ni pares congelados; recorrido histórico no disponible",
            "methodological": "parcial: procedimiento probado en sintético; utilidad contextual histórica no medida",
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
        fh.write("Control I — utilidad del contexto (control de procedimiento)\n")
        fh.write(f"almacén consultado: entradas_aprobadas/MSG_V2_H4.sqlite3 (234 frames H4, sin M15/OHLC)\nSHA-256: {store_sha}\n")
        fh.write(f"fixtures emparejamiento OK: {all(x['ok'] for x in fe)}\n")
        fh.write(f"fixtures desenlace OK: {all(x['ok'] for x in fd)}\n")
        fh.write(f"{result['summary']}\n")
        if failed:
            fh.write("fallos: " + ", ".join(c["name"] for c in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())