#!/usr/bin/env python3
"""Censo de datos B sobre V1 (GBPUSD): identidad, roles, niveles, estados y orden.

No ejecuta el motor y no reconstruye contactos físicos: V1 guarda CANDLE solo
con close/momentum, sin high/low. El censo mide objetos, tipos, lados, niveles,
estados, transiciones, disponibilidad y empates; el contacto físico queda
como no verificable por falta de OHLC intradía.

Salida: recibos/censo_b_v1.json y .txt. Código 0 si todas las comprobaciones
de reconciliación pasan.
"""
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3")
OUT_JSON = os.path.join(ROOT, "recibos", "censo_b_v1.json")
OUT_TXT = os.path.join(ROOT, "recibos", "censo_b_v1.txt")

checks = []
details = {}


def check(name, got, want):
    ok = got == want
    checks.append({"name": name, "got": got, "want": want, "ok": ok})
    print(("PASS" if ok else "FAIL"), "-", name, f"got={got!r} want={want!r}")
    return ok


def main():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = con.cursor()

    # 1. Clasificación de objetos por creación/estado.
    obj_rows = cur.execute("""
        select object_id,
               sum(case when kind='OBJECT_CREATED' then 1 else 0 end) c,
               sum(case when kind='OBJECT_STATE' then 1 else 0 end) s
        from events
        where object_id is not null and object_id<>''
        group by object_id
    """).fetchall()
    details["objects_with_events"] = len(obj_rows)
    details["created_only"] = sum(1 for _, c, s in obj_rows if c == 1 and s == 0)
    details["states_only"] = sum(1 for _, c, s in obj_rows if c == 0 and s > 0)
    details["both"] = sum(1 for _, c, s in obj_rows if c > 0 and s > 0)
    details["multi_creation"] = sum(1 for _, c, s in obj_rows if c > 1)
    details["multi_state"] = sum(1 for _, c, s in obj_rows if s > 1)
    details["total_creations"] = sum(c for _, c, s in obj_rows)
    details["total_states"] = sum(s for _, c, s in obj_rows)

    check("objetos con eventos", details["objects_with_events"], 81193)
    check("solo creación", details["created_only"], 144)
    check("solo estado", details["states_only"], 0)
    check("creación + estado", details["both"], 47675)
    check("creaciones múltiples", details["multi_creation"], 0)
    check("objetos multi-estado", details["multi_state"], 20172)
    check("creaciones totales", details["total_creations"], 47819)
    check("estados totales", details["total_states"], 107985)

    # 2. Creaciones por frame/tipo/lado.
    created = cur.execute("""
        select frame,
               json_extract(body,'$.payload.type') typ,
               json_extract(body,'$.payload.side') side,
               count(*)
        from events
        where kind='OBJECT_CREATED'
        group by frame, typ, side
        order by frame, typ, side
    """).fetchall()
    details["created_by_frame_type_side"] = [
        {"frame": r[0], "type": r[1], "side": r[2], "count": r[3]} for r in created
    ]
    check("suma creaciones por frame/tipo/lado", sum(r[3] for r in created), 47819)

    # 3. Estados por frame/estado.
    states = cur.execute("""
        select frame,
               json_extract(body,'$.payload.state') state,
               count(*)
        from events
        where kind='OBJECT_STATE'
        group by frame, state
        order by frame, state
    """).fetchall()
    details["states_by_frame_state"] = [
        {"frame": r[0], "state": r[1], "count": r[2]} for r in states
    ]
    check("suma estados por frame/estado", sum(r[2] for r in states), 107985)

    # 4. Niveles: objetos con level, niveles distintos y niveles multi-origen.
    level_rows = cur.execute("""
        select frame,
               json_extract(body,'$.payload.type') typ,
               json_extract(body,'$.payload.side') side,
               object_id,
               round(json_extract(body,'$.payload.level'), 6) lvl
        from events
        where kind='OBJECT_CREATED'
          and json_extract(body,'$.payload.level') is not null
          and object_id is not null and object_id<>''
    """).fetchall()
    by_level = defaultdict(set)
    for frame, typ, side, oid, lvl in level_rows:
        by_level[lvl].add(oid)
    multi_levels = {lvl: oids for lvl, oids in by_level.items() if len(oids) > 1}
    details["objects_with_level"] = len(level_rows)
    details["distinct_levels"] = len(by_level)
    details["multi_object_levels"] = len(multi_levels)
    details["max_objects_per_level"] = max(len(v) for v in by_level.values()) if by_level else 0

    check("objetos con level", details["objects_with_level"], 24770)
    check("niveles distintos", details["distinct_levels"], 9605)
    check("niveles con >1 objeto", details["multi_object_levels"], 6199)
    check("máximo objetos por nivel", details["max_objects_per_level"], 15)

    agg = defaultdict(lambda: {"objects": set(), "levels": set(), "multi_entries": 0})
    for frame, typ, side, oid, lvl in level_rows:
        k = (frame, typ, side)
        agg[k]["objects"].add(oid)
        agg[k]["levels"].add(lvl)
        if len(by_level[lvl]) > 1:
            agg[k]["multi_entries"] += 1
    details["levels_by_frame_type_side"] = [
        {
            "frame": k[0], "type": k[1], "side": k[2],
            "objects": len(v["objects"]),
            "levels": len(v["levels"]),
            "multi_level_entries": v["multi_entries"],
        }
        for k, v in sorted(agg.items())
    ]
    check("suma objetos con level por celda", sum(len(v["objects"]) for v in agg.values()), 24770)
    check("suma entradas de nivel multi-origen", sum(v["multi_entries"] for v in agg.values()), 21364)

    # 5. Transiciones de estado consecutivas.
    trans_rows = cur.execute("""
        select object_id, prev_state, state from (
            select object_id, seq,
                   json_extract(body,'$.payload.state') state,
                   lag(json_extract(body,'$.payload.state'))
                       over (partition by object_id order by seq) prev_state
            from events
            where kind='OBJECT_STATE' and object_id is not null and object_id<>''
        ) where prev_state is not null
    """).fetchall()
    trans = Counter((a, b) for _, a, b in trans_rows)
    details["transitions_total"] = len(trans_rows)
    details["transitions"] = [
        {"from": a, "to": b, "count": n} for (a, b), n in sorted(trans.items())
    ]
    check("transiciones totales", details["transitions_total"], 60310)
    for (a, b), want in [
        (("TOCADO", "MITAD"), 20155),
        (("MITAD", "MITIGADO"), 20097),
        (("MITIGADO", "INVALIDADO"), 20022),
        (("MITAD", "INVALIDADO"), 19),
        (("TOCADO", "INVALIDADO"), 17),
    ]:
        check(f"transición {a}->{b}", trans.get((a, b), 0), want)

    # 6. Disponibilidad y empates (sin ejecutar el motor).
    no_delay = cur.execute("""
        select count(*) from events
        where kind='OBJECT_CREATED'
          and available <= json_extract(body,'$.origin_time')
    """).fetchone()[0]
    tie_objects = cur.execute("""
        select count(distinct object_id) from (
            select object_id, available from events
            where kind='OBJECT_STATE' and object_id is not null
            group by object_id, available having count(*)>1
        )
    """).fetchone()[0]
    tie_groups = cur.execute("""
        select count(*) from (
            select object_id, available, count(*) c from events
            where kind='OBJECT_STATE' and object_id is not null
            group by object_id, available having c>1
        )
    """).fetchone()[0]
    non_incr = cur.execute("""
        with s as (
            select object_id, seq, available,
                   row_number() over (partition by object_id order by seq) rn
            from events where kind='OBJECT_STATE' and object_id is not null
        )
        select count(*) from s s2
        where s2.rn>1 and s2.available <= (
            select max(e.available) from events e
            where e.object_id=s2.object_id and e.kind='OBJECT_STATE' and e.seq < s2.seq
        )
    """).fetchone()[0]
    details["creations_without_delay"] = no_delay
    details["tie_objects"] = tie_objects
    details["tie_groups"] = tie_groups
    details["non_increasing_rows"] = non_incr
    check("creaciones sin retraso", no_delay, 0)
    check("objetos con empates de disponibilidad", tie_objects, 18619)
    check("grupos de empate", tie_groups, 20179)
    check("filas no estrictamente crecientes", non_incr, 37499)

    # 7. Límite de contacto: V1 no guarda OHLC intradía.
    details["candles_with_high_low"] = cur.execute("""
        select count(*) from events where kind='CANDLE'
          and body like '%high%' and body like '%low%'
    """).fetchone()[0]
    details["events_with_high_low_anywhere"] = cur.execute("""
        select count(*) from events
        where body like '%high%' and body like '%low%'
    """).fetchone()[0]
    check("velas CANDLE con high/low", details["candles_with_high_low"], 0)
    details["contact_classification"] = "NO_VERIFICABLE"
    details["contact_limitation"] = (
        "V1 CANDLE guarda close/momentum, sin high/low; los high/low aparecen en "
        f"{details['events_with_high_low_anywhere']} eventos de SWING/STRUCTURE/GAP, "
        "no en velas. El contacto físico (toque, salto, barrido, ruptura, igualdad, "
        "recobro) no se puede reconstruir sin OHLC intradía."
    )

    con.close()

    details["checks"] = checks
    details["all_pass"] = all(c["ok"] for c in checks)
    details["db"] = os.path.abspath(DB)
    details["scope"] = "Censo de datos B sobre V1; no ejecuta el motor ni reconstruye contactos físicos."

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(details, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    lines = [
        "Censo de datos B sobre V1 (GBPUSD)",
        f"objetos con eventos: {details['objects_with_events']}",
        f"solo creación / solo estado / ambos: {details['created_only']} / {details['states_only']} / {details['both']}",
        f"creaciones / estados: {details['total_creations']} / {details['total_states']}",
        f"objetos con level / niveles distintos / niveles multi-origen / máximo: "
        f"{details['objects_with_level']} / {details['distinct_levels']} / "
        f"{details['multi_object_levels']} / {details['max_objects_per_level']}",
        f"transiciones: {details['transitions_total']}",
        f"creaciones sin retraso / objetos con empates / grupos / filas no estrictas: "
        f"{details['creations_without_delay']} / {details['tie_objects']} / "
        f"{details['tie_groups']} / {details['non_increasing_rows']}",
        f"velas CANDLE con high/low: {details['candles_with_high_low']}",
        f"contacto: {details['contact_classification']}",
        f"RESULTADO: {'PASS' if details['all_pass'] else 'FAIL'}",
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\nRESULTADO:", "PASS" if details["all_pass"] else "FAIL")
    print("recibos/censo_b_v1.json")
    print("recibos/censo_b_v1.txt")
    return 0 if details["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())