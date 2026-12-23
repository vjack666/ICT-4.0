#!/usr/bin/env python3
"""Controles de datos para B3 (disponibilidad), B4 (secuencia de estados) y
B5 (orden de procesamiento) sobre el almacén V1 en modo lectura.

No ejecuta el motor ni lo modifica. Produce recuentos y distribuciones que la
matriz usa como control de datos; no sustituyen la matriz de casos ni la
inversión real del procesamiento.
"""
import json
import os
import sqlite3
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3"))


def main():
    con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
    cur = con.cursor()
    out = {}

    # B3: creación de objetos por escala y rol
    rows = cur.execute("""
        select frame,
               json_extract(body,'$.payload.type') as role,
               count(*) as created,
               min(available - json_extract(body,'$.origin_time')) as lag_min,
               max(available - json_extract(body,'$.origin_time')) as lag_max,
               sum(case when available = json_extract(body,'$.origin_time') then 1 else 0 end) as eq_origin,
               sum(case when available > json_extract(body,'$.origin_time') then 1 else 0 end) as gt_origin,
               sum(case when available < json_extract(body,'$.origin_time') then 1 else 0 end) as lt_origin
        from events
        where kind='OBJECT_CREATED'
        group by frame, role
        order by frame, role
    """).fetchall()
    out["b3_creaciones"] = [
        {"frame": r[0], "rol": r[1], "creados": r[2], "lag_min_s": r[3],
         "lag_max_s": r[4], "avail_eq_origin": r[5], "avail_gt_origin": r[6],
         "avail_lt_origin": r[7]}
        for r in rows
    ]
    out["b3_total_creados"] = cur.execute(
        "select count(*) from events where kind='OBJECT_CREATED'").fetchone()[0]
    out["b3_creaciones_sin_retraso"] = cur.execute("""
        select count(*) from events
        where kind='OBJECT_CREATED'
          and available <= json_extract(body,'$.origin_time')
    """).fetchone()[0]

    # B4: estados por objeto y transiciones
    out["b4_estados_totales"] = cur.execute(
        "select count(*) from events where kind='OBJECT_STATE'").fetchone()[0]
    out["b4_objetos_con_estado"] = cur.execute(
        "select count(distinct object_id) from events where kind='OBJECT_STATE' and object_id is not null").fetchone()[0]
    out["b4_estados_sin_creacion"] = cur.execute("""
        select count(distinct s.object_id) from events s
        left join events c on c.object_id=s.object_id and c.kind='OBJECT_CREATED'
        where s.kind='OBJECT_STATE' and s.object_id is not null and c.object_id is null
    """).fetchone()[0]
    out["b4_objetos_multi_estado"] = cur.execute("""
        select count(*) from (
          select object_id from events where kind='OBJECT_STATE' and object_id is not null
          group by object_id having count(*)>1
        )""").fetchone()[0]
    out["b4_estados_por_valor"] = {
        r[0]: r[1] for r in cur.execute("""
            select json_extract(body,'$.payload.state'), count(*)
            from events where kind='OBJECT_STATE'
            group by 1 order by 2 desc""")
    }
    out["b4_ultimos_estados"] = {
        r[0]: r[1] for r in cur.execute("""
            with last as (
              select object_id, json_extract(body,'$.payload.state') st,
                     row_number() over (partition by object_id order by seq desc) rn
              from events where kind='OBJECT_STATE' and object_id is not null
            )
            select st, count(*) from last where rn=1 group by st order by 2 desc""")
    }

    # B5: empates de disponibilidad y orden
    out["b5_ties_objetos"] = cur.execute("""
        select count(distinct object_id) from (
          select object_id, available from events
          where kind='OBJECT_STATE' and object_id is not null
          group by object_id, available having count(*)>1
        )""").fetchone()[0]
    out["b5_ties_grupos"] = cur.execute("""
        select count(*) from (
          select object_id, available, count(*) c from events
          where kind='OBJECT_STATE' and object_id is not null
          group by object_id, available having c>1
        )""").fetchone()[0]
    out["b5_filas_no_estrictas"] = cur.execute("""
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

    # Retraso mediano por escala para creaciones
    lags = {}
    for frame, lag in cur.execute("""
        select frame, available - json_extract(body,'$.origin_time')
        from events where kind='OBJECT_CREATED'
    """):
        lags.setdefault(frame, []).append(lag)
    out["b3_lag_mediano_s"] = {f: int(statistics.median(v)) for f, v in sorted(lags.items())}

    con.close()
    text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    outpath = os.path.join(HERE, "..", "recibos", "controles_b_datos.json")
    with open(outpath, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())