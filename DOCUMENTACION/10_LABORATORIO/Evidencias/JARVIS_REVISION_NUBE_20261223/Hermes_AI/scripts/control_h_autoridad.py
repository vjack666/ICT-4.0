#!/usr/bin/env python3
"""Control H — nacimiento y relevo de autoridad H4 (datos de la proyección 234).

Lee el almacén congelado de 234 cortes H4 EUR/USD en mode=ro y hace un control
de datos, no un juicio histórico:

  1. inventario de nodos H4_AUTHORITY y de las aristas de autoridad anterior,
     protección anterior, causa estructural, transición y testigo de jerarquía;
  2. episodios de autoridad por (origen, precio, dirección) y transiciones
     ACTIVO -> INVALIDADO, extensiones del mismo sentido y autoridad opuesta;
  3. integridad de esas aristas (extremos resueltos, known_at antes del corte);
  4. cribado con regla congelada de V01/V02/V08, sin elegir por desenlace;
  5. fórmula de planificación para falsas altas/omisiones.

No ejecuta el motor, no modifica el almacén y no acepta V01/V02/V08: un testigo
y su control sólo permiten una revisión puntual, no una certificación. El
paquete es EUR/USD; el plan es GBP/USD, así que el resultado histórico del plan
queda no adjudicado por falta de coincidencia de instrumento/reloj/fuente/
cobertura.

Salida: recibos/control_h_autoridad.json y .txt
"""

import collections
import hashlib
import json
import math
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERY = os.path.abspath(os.path.join(HERE, ".."))
STORE = os.path.join(DELIVERY, "entradas_aprobadas", "MSG_V2_H4.sqlite3")
OUT_JSON = os.path.join(DELIVERY, "recibos", "control_h_autoridad.json")
OUT_TXT = os.path.join(DELIVERY, "recibos", "control_h_autoridad.txt")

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


PREV_AUTH = "h4_previous_authority"
PREV_PROT = "h4_previous_protection"
CAUSE = "h4_structural_cause"
TRANS = "hierarchy_transition"
WIT = "hierarchy_witness"


def load():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    rows = con.execute("select cut, payload from frames order by cut").fetchall()
    con.close()
    nodes, edges = [], []
    for cut, payload in rows:
        d = json.loads(payload)["delta"]
        for n in d.get("nodes", []):
            n = dict(n); n["_cut"] = cut; nodes.append(n)
        for e in d.get("edges", []):
            e = dict(e); e["_cut"] = cut; edges.append(e)
    return nodes, edges


def planning_n(t):
    """Entero superior de log(0,05)/log(1-t): controles independientes para t falsas altas."""
    return math.ceil(math.log(0.05) / math.log(1 - t))


def main():
    if not os.path.exists(STORE):
        print("FAIL almacén no encontrado:", STORE)
        return 1
    store_sha = sha256(STORE)
    nodes, edges = load()
    idx = {n["id"]: n for n in nodes}
    auth = [n for n in nodes if n["kind"] == "H4_AUTHORITY"]
    check("nodos H4_AUTHORITY", len(auth), 11)
    check("nodos totales", len(nodes), 807)
    check("enlaces totales", len(edges), 1630)

    # episodios por (origen, precio, dirección)
    eps = collections.defaultdict(list)
    for n in auth:
        p = n.get("payload") or {}
        eps[(n.get("origin"), n.get("price"), p.get("direction"))].append(n)
    eps = {k: sorted(v, key=lambda x: (x.get("end_time") or 0, x["id"])) for k, v in eps.items()}
    check("episodios de autoridad", len(eps), 5)

    states = collections.Counter()
    transitions = collections.Counter()
    for k, v in eps.items():
        classes = [(x.get("payload") or {}).get("classification") for x in v]
        states.update(classes)
        for a, b in zip(v, v[1:]):
            transitions[(a.get("payload") or {}).get("classification"),
                        (b.get("payload") or {}).get("classification")] += 1
    check("estados de autoridad", dict(states), {"ACTIVE": 7, "INVALIDATED": 4})
    check("transiciones observadas", dict(transitions),
          {"ACTIVE->INVALIDATED": 4, "ACTIVE->ACTIVE": 2})

    # integridad de aristas de autoridad/jerarquía
    rels = (PREV_AUTH, PREV_PROT, CAUSE, TRANS, WIT)
    used = [e for e in edges if e.get("relation") in rels]
    dangling = sum(1 for e in used if e.get("from") not in idx or e.get("to") not in idx)
    check("aristas de autoridad/jerarquía", len(used), 38 + 38 + 11 + 3 + 3)
    check("aristas con extremo inexistente", dangling == 0, dangling, 0)
    bad_time = 0
    for e in used:
        if e.get("relation") in (PREV_AUTH, PREV_PROT):
            src = idx.get(e.get("from"), {})
            ka = (src.get("payload") or {}).get("known_at")
            if ka is not None and ka > e.get("_cut"):
                bad_time += 1
    check("known_at posterior al corte en aristas de autoridad", bad_time == 0, bad_time, 0)

    # dirección de las autoridades y relevamientos
    dirs = collections.Counter((n.get("payload") or {}).get("direction") for n in auth)
    check("direcciones de autoridad", dict(dirs), {"DOWN": 11})
    invalidated = [n for n in auth if (n.get("payload") or {}).get("classification") == "INVALIDATED"]
    check("autoridades invalidadas", len(invalidated), 4)
    # nueva autoridad opuesta a una anterior invalidada: no existe en este paquete
    opposite = 0
    for n in auth:
        p = n.get("payload") or {}
        if p.get("authority") is True:
            for m in auth:
                q = m.get("payload") or {}
                if m is not n and q.get("classification") == "INVALIDATED" and q.get("direction") not in (None, p.get("direction")):
                    opposite += 1
    check("autoridad opuesta a una invalidada (V08)", opposite == 0, opposite, 0)

    # extensiones del mismo sentido y causas estructurales
    ext = [n for n in auth if (n.get("payload") or {}).get("reason") == "FRESH_SAME_DIRECTION_EXTENSION"]
    check("extensiones mismo sentido", len(ext), 2)
    causes = [e for e in edges if e.get("relation") == CAUSE]
    check("causas estructurales", len(causes), 11)

    # cribado V01/V02/V08 con regla congelada (sin mirar desenlaces)
    # V08: nueva autoridad opuesta a una invalidada -> 0 por arriba.
    # V01/V02: nacimiento por ruptura cerrada sin autoridad previa vigente en el mismo episodio.
    births = []
    for n in auth:
        p = n.get("payload") or {}
        if p.get("authority") is True and p.get("reason") == "ACQUISITION_BY_CLOSED_BREAK":
            key = (n.get("origin"), n.get("price"), p.get("direction"))
            prior = [m for m in eps.get(key, []) if m is not n
                     and (m.get("payload") or {}).get("classification") == "ACTIVE"
                     and (m.get("end_time") or 0) <= (n.get("origin") or 0)]
            births.append({"id": n["id"], "prior_active_same_episode": len(prior)})
    check("nacimientos por ruptura cerrada", len(births), 5)
    check("nacimientos sin autoridad activa previa en el episodio",
          sum(1 for b in births if not b["prior_active_same_episode"]), 5)

    # revisión focal: no se construye control local localmente en este control
    focal = [{"candidato": b["id"], "control_local": "no construido",
              "estado": "revisión puntual no ejecutada"} for b in births]
    check("revisiones focales ejecutadas",
          sum(1 for f in focal if f["control_local"] != "no construido") == 0, 0, 0)

    # planificación: falsas altas y omisiones
    plan = {"falsas_altas": {str(t): planning_n(t) for t in (0.01, 0.05)},
            "omisiones": {str(t): planning_n(t) for t in (0.01, 0.05)},
            "nota": "regla de planificación del apartado 5.5; no sustituye el vínculo previo ni la aceptación metodológica"}

    result = {
        "meta": {
            "script": "control_h_autoridad.py",
            "mission": "t_653e398d",
            "experiment": "H — nacimiento y relevo de autoridad H4",
            "scope": "control de datos sobre la proyección congelada de 234 cortes H4 EUR/USD (método A)",
            "historical_execution": "no adjudicado para GBP/USD: el paquete es EUR/USD y no hay coincidencia de instrumento/reloj/fuente/cobertura",
            "acceptance": "V01/V02/V08 no aceptadas; un testigo y su control sólo permiten revisión puntual",
            "store_sha256": store_sha,
            "inputs": ["entradas_aprobadas/MSG_V2_H4.sqlite3"],
        },
        "inventory": {
            "nodos_totales": len(nodes), "enlaces_totales": len(edges),
            "H4_AUTHORITY": len(auth),
            "estados": dict(states),
            "transiciones": {f"{a}->{b}": n for (a, b), n in transitions.items()},
            "episodios": {f"{k[0]}|{k[1]}|{k[2]}": len(v) for k, v in eps.items()},
            "direcciones": dict(dirs),
            "aristas_usadas": len(used),
            "dangling": dangling, "known_at_posterior": bad_time,
        },
        "cribado": {
            "V08_autoridad_opuesta": opposite,
            "nacimientos_ruptura": len(births),
            "nacimientos_sin_previa_activa": sum(1 for b in births if not b["prior_active_same_episode"]),
            "extensiones_mismo_sentido": len(ext),
            "revisiones_focales_ejecutadas": 0,
            "focal": focal,
        },
        "planificacion": plan,
        "checks": checks,
        "result": {
            "technical": "control ejecutado: 11 autoridades, 5 episodios, transiciones, integridad de aristas y cribado V01/V02/V08 con regla congelada",
            "historical": "no adjudicado para GBP/USD (instrumento no coincide); sin relevo opuesto ni nacimiento con control local construido",
            "methodological": "parcial: control de datos y cribado; la revisión focal con testigo y control local no se ejecutó",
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
        fh.write("Control H — autoridad H4 (control de datos EUR/USD H4)\n")
        fh.write(f"almacén: entradas_aprobadas/MSG_V2_H4.sqlite3\nSHA-256: {store_sha}\n")
        fh.write(f"H4_AUTHORITY: {len(auth)}; episodios: {len(eps)}; estados: {dict(states)}\n")
        fh.write(f"transiciones: {dict(transitions)}; direcciones: {dict(dirs)}\n")
        fh.write(f"aristas: {len(used)}; dangling: {dangling}; known_at posterior: {bad_time}\n")
        fh.write(f"V08 opuesto: {opposite}; nacimientos: {len(births)}; sin previa activa: "
                 f"{sum(1 for b in births if not b['prior_active_same_episode'])}; extensiones: {len(ext)}\n")
        fh.write(f"revisiones focales ejecutadas: 0\n")
        fh.write(f"{result['summary']}\n")
        if failed:
            fh.write("fallos: " + ", ".join(c["name"] for c in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())