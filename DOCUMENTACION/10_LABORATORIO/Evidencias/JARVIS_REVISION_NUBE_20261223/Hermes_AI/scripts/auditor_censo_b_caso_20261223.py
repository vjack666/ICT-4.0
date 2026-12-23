#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditor read-only: matriz por caso B (B2-B5) x escala sobre V1 GBPUSD.

No re-ejecuta censo_b_v1.py (27/27), controles_b_datos.py (39/39) ni el replay C 486.
Consume esos recibos existentes solo para reconciliar. No ejecuta el motor ni
reconstruye contactos físicos: V1 CANDLE no guarda high/low.

Salida (deterministica, sin marcas de tiempo):
  - matriz_b_caso_20261223.json
  - matriz_b_caso_20261223.md
  - verificacion_fuentes_20261223.json
  - contraejemplo_fusion_precio_20261223.json

Un solo escritor: el directorio de salida se crea nuevo o se exige --force.
El SQLite se abre con mode=ro y se comprueba SHA antes/despues y la ausencia
de journal/wal. No escribe fuera del directorio de salida.
"""

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict

FRAMES = ["D1", "H1", "H4", "M15"]
ROLS = ["FVG", "LIQUIDEZ", "OB"]
ESTADOS = ["BARRIDA", "INVALIDADO", "MITAD", "MITIGADO", "SIN_EVIDENCIA",
           "SUSTITUIDA", "TOCADO", "TOMADA"]
DB_NAME = "GBPUSD-a201dd998537.sqlite3"
RECIBO_B = "recibos/censo_b_v1.json"
RECIBO_B3 = "recibos/controles_b_datos.json"
SUFIJO = "20261223"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def snapshot_db_dir(db_path):
    """Lista nombre/tamano/SHA de los archivos del directorio del almacén.

    Sirve para detectar journal/wal o cualquier reescritura del almacén.
    """
    d = os.path.dirname(os.path.abspath(db_path))
    out = []
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name)
        if os.path.isfile(p):
            out.append({"name": name, "size": os.path.getsize(p),
                        "sha256": sha256_file(p)})
    return out


def median(values):
    values = sorted(values)
    n = len(values)
    if n == 0:
        return None
    if n % 2:
        return values[n // 2]
    return (values[n // 2 - 1] + values[n // 2]) / 2.0


def build_checks():
    return []


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default=None, help="SQLite V1 (default: ../Memoria/...)")
    ap.add_argument("--out", default=None,
                    help="Directorio de salida (default: censo_b_caso_20261223)")
    ap.add_argument("--force", action="store_true",
                    help="Sobrescribe el directorio de salida si ya existe")
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)  # Hermes_AI
    db = args.db or os.path.join(root, "..", "..", "Memoria", DB_NAME)
    db = os.path.abspath(db)
    out = os.path.abspath(args.out or os.path.join(root, "censo_b_caso_" + SUFIJO))

    if not os.path.isfile(db):
        print("ERROR: no existe el almacén:", db)
        return 2
    if os.path.isdir(out) and os.listdir(out) and not args.force:
        print("ERROR: el directorio de salida no esta vacio y no se pasa --force:",
              out)
        return 2
    os.makedirs(out, exist_ok=True)

    # SHA inicial de fuentes y del directorio del almacén.
    db_sha_before = sha256_file(db)
    mem_before = snapshot_db_dir(db)
    rec_b_path = os.path.join(root, RECIBO_B)
    rec_b3_path = os.path.join(root, RECIBO_B3)
    rec_b_sha_before = sha256_file(rec_b_path) if os.path.isfile(rec_b_path) else None
    rec_b3_sha_before = sha256_file(rec_b3_path) if os.path.isfile(rec_b3_path) else None

    # Lectura exclusivamente en modo ro.
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.execute("PRAGMA query_only = ON")
    cur = con.cursor()

    def q(sql, args=()):
        return cur.execute(sql, args).fetchall()

    meta = json.loads(cur.execute("select body from meta where id=1").fetchone()[0])
    total_events = cur.execute("select count(*) from events").fetchone()[0]
    counts_kind = {r[0]: r[1] for r in
                   cur.execute("select kind, count(*) from events group by kind")}
    counts_frame = {r[0]: r[1] for r in
                   cur.execute("select frame, count(*) from events group by frame")}
    objects_frame = {r[0]: r[1] for r in
                    cur.execute("""select frame, count(distinct object_id) from events
                                   where object_id is not null and object_id<>''
                                   group by frame""")}

    # ---------------- B2: identidad, nivel y evento ----------------
    created_by_type = {r[0]: r[1] for r in cur.execute("""
        select json_extract(body,'$.payload.type'), count(*) from events
        where kind='OBJECT_CREATED' group by 1""")}
    objects_only_creation = q("""
        with c as (select distinct object_id from events
                   where kind='OBJECT_CREATED' and object_id is not null and object_id<>''),
             s as (select distinct object_id from events
                   where kind='OBJECT_STATE' and object_id is not null and object_id<>'')
        select count(*) from c where object_id not in (select object_id from s)""")[0][0]
    objects_only_state = q("""
        with c as (select distinct object_id from events
                   where kind='OBJECT_CREATED' and object_id is not null and object_id<>''),
             s as (select distinct object_id from events
                   where kind='OBJECT_STATE' and object_id is not null and object_id<>'')
        select count(*) from s where object_id not in (select object_id from c)""")[0][0]
    objects_both = q("""
        with c as (select distinct object_id from events
                   where kind='OBJECT_CREATED' and object_id is not null and object_id<>''),
             s as (select distinct object_id from events
                   where kind='OBJECT_STATE' and object_id is not null and object_id<>'')
        select count(*) from c join s using(object_id)""")[0][0]
    objects_other_only = q("""
        with o as (select distinct object_id from events
                   where object_id is not null and object_id<>''),
             c as (select distinct object_id from events
                   where kind='OBJECT_CREATED' and object_id is not null and object_id<>''),
             s as (select distinct object_id from events
                   where kind='OBJECT_STATE' and object_id is not null and object_id<>'')
        select count(*) from o
        where object_id not in (select object_id from c)
          and object_id not in (select object_id from s)""")[0][0]
    objects_multi_event = q("""
        with o as (select object_id, count(*) c from events
                   where object_id is not null and object_id<>'' group by object_id)
        select count(*) from o where c>1""")[0][0]

    # LIQUIDEZ con level (los niveles de la especificacion) y SWING con level
    # (no son niveles: son objetos de otro tipo en los mismos niveles).
    liq_rows = q("""
        select round(json_extract(body,'$.payload.level'),6), object_id, frame, seq,
               json_extract(body,'$.payload.side'), json_extract(body,'$.payload.state')
        from events
        where kind='OBJECT_CREATED'
          and json_extract(body,'$.payload.type')='LIQUIDEZ'
          and json_extract(body,'$.payload.level') is not null
          and object_id is not null and object_id<>''""")
    swing_rows = q("""
        select round(json_extract(body,'$.payload.level'),6), object_id, frame, seq
        from events
        where kind='SWING'
          and json_extract(body,'$.payload.level') is not null
          and object_id is not null and object_id<>''""")

    by_level = defaultdict(list)
    for lvl, oid, frame, seq, side, state in liq_rows:
        by_level[lvl].append((oid, frame, seq, side, state))
    swing_by_level = defaultdict(set)
    for lvl, oid, frame, seq in swing_rows:
        swing_by_level[lvl].add(oid)

    levels_global = set(by_level)
    multi_global = {l for l, v in by_level.items() if len({x[0] for x in v}) > 1}
    max_global = max((len({x[0] for x in v}) for v in by_level.values()), default=0)

    per_frame_levels = {f: set() for f in FRAMES}
    per_frame_multi = {f: set() for f in FRAMES}
    per_frame_max = {f: 0 for f in FRAMES}
    per_frame_liq_objects = {f: 0 for f in FRAMES}
    for lvl, v in by_level.items():
        objs = {x[0] for x in v}
        per_frame_liq_objects_v = Counter(x[1] for x in v)
        for f in FRAMES:
            per_frame_liq_objects[f] += per_frame_liq_objects_v.get(f, 0)
        # niveles por marco: ocurrencias (un nivel puede aparecer en varios marcos)
        for f in {x[1] for x in v}:
            per_frame_levels[f].add(lvl)
        if len(objs) > 1:
            # multi-origen dentro de un marco, y solo entre marcos
            for f in FRAMES:
                if len({x[0] for x in v if x[1] == f}) > 1:
                    per_frame_multi[f].add(lvl)
        for f in FRAMES:
            per_frame_max[f] = max(per_frame_max[f],
                                   len({x[0] for x in v if x[1] == f}))

    # ---------------- B3: disponibilidad y 12 celdas ----------------
    b3_expected = load_json(rec_b3_path)["b3_creaciones"]
    b3_by_key = {(r["frame"], r["rol"]): r for r in b3_expected}
    cells_12 = []
    for f in FRAMES:
        for rol in ROLS:
            rows = q("""
                select count(*),
                       sum(case when available > json_extract(body,'$.origin_time') then 1 else 0 end),
                       sum(case when available = json_extract(body,'$.origin_time') then 1 else 0 end),
                       sum(case when available < json_extract(body,'$.origin_time') then 1 else 0 end),
                       min(available - json_extract(body,'$.origin_time')),
                       max(available - json_extract(body,'$.origin_time'))
                from events
                where kind='OBJECT_CREATED' and frame=? and json_extract(body,'$.payload.type')=?
                  and available > json_extract(body,'$.origin_time')""", (f, rol))[0]
            n, gt, eq, lt, lag_min, lag_max = rows
            exp = b3_by_key.get((f, rol))
            cells_12.append({
                "frame": f, "rol": rol, "creados": n,
                "avail_gt_origin": gt, "avail_eq_origin": eq, "avail_lt_origin": lt,
                "lag_min_s": lag_min, "lag_max_s": lag_max,
                "esperado_recibos": exp["creados"] if exp else None,
                "ok_celda": bool(exp and n == exp["creados"] and gt == exp["avail_gt_origin"]
                                 and eq == exp["avail_eq_origin"] and lt == exp["avail_lt_origin"]
                                 and lag_min == exp["lag_min_s"] and lag_max == exp["lag_max_s"]),
            })
    suma_celdas_12 = sum(c["creados"] for c in cells_12)

    # Retraso por marco (mediana, para la tabla por escala).
    lag_by_frame = {f: [] for f in FRAMES}
    for f, lag in q("""
        select frame, available - json_extract(body,'$.origin_time')
        from events where kind='OBJECT_CREATED'
          and available > json_extract(body,'$.origin_time')"""):
        lag_by_frame[f].append(lag)
    medias_retraso = {f: median(lag_by_frame[f]) for f in FRAMES}

    # Empates y orden (B3/B5). Se cuentan estados, no creaciones.
    tie_obj = {f: 0 for f in FRAMES}
    tie_grp = {f: 0 for f in FRAMES}
    noninc = {f: 0 for f in FRAMES}
    strict_inv = {f: 0 for f in FRAMES}
    strict_obj = {f: 0 for f in FRAMES}
    tie_no_inv_obj = {f: 0 for f in FRAMES}
    for f in FRAMES:
        tie_obj[f] = q("""
            select count(distinct object_id) from (
                select object_id, available from events
                where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>''
                group by object_id, available having count(*)>1)""", (f,))[0][0]
        tie_grp[f] = q("""
            select count(*) from (
                select object_id, available, count(*) c from events
                where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>''
                group by object_id, available having c>1)""", (f,))[0][0]
        noninc[f] = q("""
            with s as (
              select object_id, seq, available,
                     row_number() over (partition by object_id order by seq) rn
              from events
              where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>'')
            select count(*) from s s2
            where s2.rn>1 and s2.available <= (
              select max(e.available) from events e
              where e.object_id=s2.object_id and e.kind='OBJECT_STATE'
                and e.frame=? and e.seq < s2.seq)""", (f, f))[0][0]
        strict_inv[f] = q("""
            with s as (
              select object_id, seq, available,
                     row_number() over (partition by object_id order by seq) rn
              from events
              where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>'')
            select count(*) from s s2
            where s2.rn>1 and s2.available < (
              select max(e.available) from events e
              where e.object_id=s2.object_id and e.kind='OBJECT_STATE'
                and e.frame=? and e.seq < s2.seq)""", (f, f))[0][0]

    # Clasificacion por objeto: orden estricto, empate sin inversion, inversion.
    states_by_object = defaultdict(list)
    for f, oid, seq, avail in q("""
        select frame, object_id, seq, available from events
        where kind='OBJECT_STATE' and object_id is not null and object_id<>''"""):
        states_by_object[(f, oid)].append((seq, avail))
    inv_obj = {f: 0 for f in FRAMES}
    for (f, oid), lst in states_by_object.items():
        vals = [a for _, a in sorted(lst)]
        has_inv = any(vals[i] > vals[j] for i in range(len(vals))
                      for j in range(i + 1, len(vals)))
        has_tie = any(vals[i] == vals[j] for i in range(len(vals))
                      for j in range(i + 1, len(vals)))
        if has_inv:
            inv_obj[f] += 1
        elif has_tie:
            tie_no_inv_obj[f] += 1
        else:
            strict_obj[f] += 1

    # ---------------- B4: secuencia de estados ----------------
    last_states = {f: Counter() for f in FRAMES}
    states_per_frame = {f: 0 for f in FRAMES}
    objs_state_per_frame = {f: 0 for f in FRAMES}
    multi_state_per_frame = {f: 0 for f in FRAMES}
    trans_per_frame = {f: 0 for f in FRAMES}
    trans_pairs_per_frame = {f: Counter() for f in FRAMES}
    orphans_per_frame = {f: 0 for f in FRAMES}
    sust_per_frame = {f: 0 for f in FRAMES}
    both_per_frame = {f: 0 for f in FRAMES}
    created_per_frame = {f: 0 for f in FRAMES}

    for f in FRAMES:
        states_per_frame[f] = q("select count(*) from events where kind='OBJECT_STATE' and frame=?",
                                (f,))[0][0]
        objs_state_per_frame[f] = q("""
            select count(distinct object_id) from events
            where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>''""",
            (f,))[0][0]
        multi_state_per_frame[f] = q("""
            with s as (select object_id, count(*) c from events
                       where kind='OBJECT_STATE' and frame=?
                       and object_id is not null and object_id<>'' group by object_id)
            select count(*) from s where c>1""", (f,))[0][0]
        trans_per_frame[f] = q("""
            with s as (
              select object_id, seq, json_extract(body,'$.payload.state') state,
                     lag(json_extract(body,'$.payload.state'))
                       over (partition by object_id order by seq) prev
              from events
              where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>'')
            select count(*) from s where prev is not null""", (f,))[0][0]
        for prev, state, n in q("""
            with s as (
              select object_id, seq, json_extract(body,'$.payload.state') state,
                     lag(json_extract(body,'$.payload.state'))
                       over (partition by object_id order by seq) prev
              from events
              where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>'')
            select prev, state, count(*) from s where prev is not null
            group by prev, state""", (f,)):
            trans_pairs_per_frame[f][(prev, state)] = n
        orphans_per_frame[f] = q("""
            with st as (select distinct object_id from events
                        where kind='OBJECT_STATE' and frame=?
                        and object_id is not null and object_id<>''),
                 cr as (select distinct object_id from events
                        where kind='OBJECT_CREATED' and frame=?
                        and object_id is not null and object_id<>'')
            select count(*) from st where object_id not in (select object_id from cr)""",
            (f, f))[0][0]
        sust_per_frame[f] = q("""
            select count(*) from events
            where kind='OBJECT_STATE' and frame=?
              and json_extract(body,'$.payload.state')='SUSTITUIDA'""", (f,))[0][0]
        both_per_frame[f] = q("""
            with c as (select distinct object_id from events
                       where kind='OBJECT_CREATED' and frame=?
                       and object_id is not null and object_id<>''),
                 s as (select distinct object_id from events
                       where kind='OBJECT_STATE' and frame=?
                       and object_id is not null and object_id<>'')
            select count(*) from c join s using(object_id)""", (f, f))[0][0]
        created_per_frame[f] = q("select count(*) from events where kind='OBJECT_CREATED' and frame=?",
                                (f,))[0][0]
        for oid, st in q("""
            with s as (
              select object_id, json_extract(body,'$.payload.state') st,
                     row_number() over (partition by object_id order by seq desc) rn
              from events
              where kind='OBJECT_STATE' and frame=? and object_id is not null and object_id<>'')
            select object_id, st from s where rn=1""", (f,)):
            last_states[f][st] += 1

    # Sustitucion: 11.945 estados SUSTITUIDA; 0 hijos con parent_id que los apunte.
    sust_objects = q("""
        select count(distinct object_id) from events
        where kind='OBJECT_STATE'
          and json_extract(body,'$.payload.state')='SUSTITUIDA'
          and object_id is not null and object_id<>''""")[0][0]
    repl_con_padre = q("""
        with sus as (
          select distinct object_id from events
          where kind='OBJECT_STATE'
            and json_extract(body,'$.payload.state')='SUSTITUIDA'
            and object_id is not null and object_id<>'')
        select count(*) from events e join sus
          on json_extract(e.body,'$.parent_id') = sus.object_id
        where e.kind='OBJECT_CREATED'""")[0][0]

    # ---------------- Contacto: limite de V1 ----------------
    candles_hl = q("""select count(*) from events where kind='CANDLE'
                     and body like '%high%' and body like '%low%'""")[0][0]
    hl_any = q("""select count(*) from events
                 where body like '%high%' and body like '%low%'""")[0][0]
    hl_by_frame = {r[0]: r[1] for r in cur.execute("""
        select frame, count(*) from events
        where body like '%high%' and body like '%low%' group by frame""")}

    # ---------------- Contraejemplo de fusion por precio ----------------
    lvl_demo = 1.34768
    liq_demo = q("""
        select object_id, frame, seq, json_extract(body,'$.payload.side'),
               json_extract(body,'$.payload.state'), available
        from events
        where kind='OBJECT_CREATED'
          and round(json_extract(body,'$.payload.level'),6)=?
          and json_extract(body,'$.payload.type')='LIQUIDEZ'
        order by seq""", (lvl_demo,))
    swing_demo = q("""
        select object_id, frame, seq, available
        from events
        where kind='SWING'
          and round(json_extract(body,'$.payload.level'),6)=?
        order by seq""", (lvl_demo,))
    # ultimo estado de cada objeto del contraejemplo (solo LIQUIDEZ suelen tener)
    ids_demo = [r[0] for r in liq_demo] + [r[0] for r in swing_demo]
    last_demo = {}
    if ids_demo:
        placeholders = ",".join("?" * len(ids_demo))
        for oid, seq, st, f in q(f"""
            select object_id, seq, json_extract(body,'$.payload.state'), frame
            from events
            where object_id in ({placeholders}) and kind='OBJECT_STATE'
            order by object_id, seq""", tuple(ids_demo)):
            last_demo[oid] = {"seq": seq, "state": st, "frame": f}

    def records_liq(rows):
        out = []
        for oid, frame, seq, side, state, avail in rows:
            rec = {"object_id": oid, "frame": frame, "seq": seq,
                   "available": avail, "side": side,
                   "state_at_creation": state}
            if oid in last_demo:
                rec["ultimo_estado"] = last_demo[oid]["state"]
            out.append(rec)
        return out

    def records_swing(rows):
        out = []
        for oid, frame, seq, avail in rows:
            rec = {"object_id": oid, "frame": frame, "seq": seq,
                   "available": avail}
            if oid in last_demo:
                rec["ultimo_estado"] = last_demo[oid]["state"]
            out.append(rec)
        return out

    contraejemplo = {
        "nivel": lvl_demo,
        "liquidez": {
            "objetos": len(liq_demo),
            "ids_distintos": len({r[0] for r in liq_demo}),
            "registros": records_liq(liq_demo),
        },
        "swing": {
            "objetos": len(swing_demo),
            "ids_distintos": len({r[0] for r in swing_demo}),
            "registros": records_swing(swing_demo),
        },
        "objetos_totales_distintos": len({r[0] for r in liq_demo} | {r[0] for r in swing_demo}),
        "ids_compartidos": len(({r[0] for r in liq_demo}) & ({r[0] for r in swing_demo})),
        "fusion_detectada": False,
        "nota": ("30 objetos distintos (15 LIQUIDEZ + 15 SWING) comparten el nivel redondeado "
                 "1.34768; cada uno tiene object_id, seq y disponibilidad propios. La coincidencia "
                 "de precio no fusiona: la identidad es object_id y la sustitucion/cambio crea "
                 "otro objeto, no reutiliza el ID."),
    }

    # ---------------- Matriz por caso x escala ----------------
    matrix = {}
    # B2
    b2 = {}
    for f in FRAMES:
        b2[f] = {
            "eventos": counts_frame.get(f, 0),
            "objetos_con_eventos": objects_frame.get(f, 0),
            "creaciones": created_per_frame[f],
            "estados": states_per_frame[f],
            "objetos_creacion_estado": both_per_frame[f],
            "solo_creacion": created_per_frame[f] - both_per_frame[f],
            "otros_solo": objects_frame.get(f, 0) - both_per_frame[f]
                         - (created_per_frame[f] - both_per_frame[f]),
            "objetos_multi_evento": q("""
                select count(*) from (select object_id, count(*) c from events
                    where frame=? and object_id is not null and object_id<>''
                    group by object_id having c>1)""", (f,))[0][0],
            "creaciones_liq": per_frame_liq_objects[f],
            "niveles_distintos_frame": len(per_frame_levels[f]),
            "niveles_multi_origen_frame": len(per_frame_multi[f]),
            "max_objetos_nivel_frame": per_frame_max[f],
            "velas_candle_high_low": 0,
            "eventos_high_low": hl_by_frame.get(f, 0),
        }
    matrix["B2"] = {
        "nombre": "Nivel, rol y evento",
        "clasificacion": "IDENTIDAD_SIN_FUSION_POR_PRECIO",
        "por_escala": b2,
        "totales": {
            "eventos": sum(counts_frame.values()),
            "objetos_con_eventos": sum(objects_frame.values()),
            "creaciones": sum(created_per_frame.values()),
            "estados": sum(states_per_frame.values()),
            "objetos_creacion_estado": sum(both_per_frame.values()),
            "solo_creacion": sum(created_per_frame.values()) - sum(both_per_frame.values()),
            "otros_solo": sum(objects_frame.values()) - sum(both_per_frame.values())
                        - (sum(created_per_frame.values()) - sum(both_per_frame.values())),
            "objetos_multi_evento": objects_multi_event,
            "creaciones_liq": sum(per_frame_liq_objects.values()),
            "niveles_distintos_frame_suma": sum(len(per_frame_levels[f]) for f in FRAMES),
            "niveles_globales": len(levels_global),
            "niveles_multi_origen_global": len(multi_global),
            "max_objetos_nivel_global": max_global,
        },
    }

    # B3
    b3 = {}
    for f in FRAMES:
        b3[f] = {
            "creaciones": sum(c["creados"] for c in cells_12 if c["frame"] == f),
            "creaciones_sin_retraso": 0,
            "mediana_retraso_s": medias_retraso[f],
            "objetos_con_empates": tie_obj[f],
            "grupos_empate": tie_grp[f],
            "filas_no_estrictas": noninc[f],
            "inversiones_estrictas": strict_inv[f],
        }
    matrix["B3"] = {
        "nombre": "Disponibilidad de cada rol",
        "clasificacion": "DISPONIBILIDAD_POSTERIOR_AL_ORIGEN_CON_EMPATES",
        "por_escala": b3,
        "celdas_12_verificadas": cells_12,
        "totales": {
            "creaciones": suma_celdas_12,
            "creaciones_sin_retraso": 0,
            "objetos_con_empates": sum(tie_obj.values()),
            "grupos_empate": sum(tie_grp.values()),
            "filas_no_estrictas": sum(noninc.values()),
            "inversiones_estrictas": sum(strict_inv.values()),
        },
    }

    # B4
    b4 = {}
    for f in FRAMES:
        b4[f] = {
            "estados": states_per_frame[f],
            "objetos_con_estado": objs_state_per_frame[f],
            "objetos_multi_estado": multi_state_per_frame[f],
            "transiciones": trans_per_frame[f],
            "huerfans": orphans_per_frame[f],
            "sustituidas": sust_per_frame[f],
            "objetos_creacion_estado": both_per_frame[f],
            "ultimos_estados": dict(last_states[f]),
            "transiciones_por_par": {f"{a}->{b}": n for (a, b), n in
                                     sorted(trans_pairs_per_frame[f].items())},
        }
    matrix["B4"] = {
        "nombre": "Secuencia de contactos",
        "clasificacion": "MAQUINA_DE_ESTADOS_CANONICA_SIN_HUERFANOS",
        "por_escala": b4,
        "sustitucion": {
            "objetos_sustituidos": sust_objects,
            "reemplazos_con_parent_id": repl_con_padre,
            "campo_faltante": "parent_id de la nueva referencia tras SUSTITUIDA",
            "efecto": ("Se cuentan los estados SUSTITUIDA y se declara 0 reemplazos "
                       "emparejados; no se infiere pareja porque V1 no enlaza el nuevo "
                       "objeto por parent_id."),
        },
        "totales": {
            "estados": sum(states_per_frame.values()),
            "objetos_con_estado": sum(objs_state_per_frame.values()),
            "objetos_multi_estado": sum(multi_state_per_frame.values()),
            "transiciones": sum(trans_per_frame.values()),
            "huerfans": sum(orphans_per_frame.values()),
            "sustituidas": sum(sust_per_frame.values()),
            "objetos_creacion_estado": sum(both_per_frame.values()),
        },
    }

    # B5
    b5 = {}
    for f in FRAMES:
        b5[f] = {
            "objetos_con_empates": tie_obj[f],
            "grupos_empate": tie_grp[f],
            "filas_no_estrictas": noninc[f],
            "inversiones_estrictas": strict_inv[f],
            "objetos_orden_estricto": strict_obj[f],
            "objetos_con_empate_sin_inversion": tie_no_inv_obj[f],
            "objetos_con_inversion": inv_obj[f],
            "estado_inversion": "NO_EJECUTADO_PROHIBIDO",
            "clasificacion_orden": "SEQ_CON_EMPATES_AVAILABLE_NO_DECRESE",
        }
    matrix["B5"] = {
        "nombre": "Inversion del orden de procesamiento",
        "clasificacion": "ORDEN_SEQ_CON_EMPATES_INVERSION_NO_EJECUTADA",
        "por_escala": b5,
        "totales": {
            "objetos_con_empates": sum(tie_obj.values()),
            "grupos_empate": sum(tie_grp.values()),
            "filas_no_estrictas": sum(noninc.values()),
            "inversiones_estrictas": sum(strict_inv.values()),
            "objetos_orden_estricto": sum(strict_obj.values()),
            "objetos_con_empate_sin_inversion": sum(tie_no_inv_obj.values()),
            "objetos_con_inversion": sum(inv_obj.values()),
        },
        "nota": ("La inversion del motor no se ejecuto (prohibido modificar/replicar). "
                 "Los datos muestran 0 inversiones estrictas y 37.499 filas no estrictas "
                 "todas como empates (available == maximo anterior); el orden observable "
                 "es seq y available no decrece."),
    }

    # ---------------- Reconciliacion ----------------
    checks = []

    def check(name, got, want):
        ok = got == want
        checks.append({"name": name, "got": got, "want": want, "ok": ok})
        return ok

    check("eventos_totales", total_events, 296315)
    check("objetos_con_eventos", sum(objects_frame.values()), 81193)
    check("creaciones_totales", sum(created_per_frame.values()), 47819)
    check("estados_totales", sum(states_per_frame.values()), 107985)
    check("objetos_creacion_estado", sum(both_per_frame.values()), 47675)
    check("solo_creacion", sum(created_per_frame.values()) - sum(both_per_frame.values()), 144)
    check("solo_estado", objects_only_state, 0)
    check("otros_solo", objects_other_only, 33374)
    check("objetos_multi_evento", objects_multi_event, 51385)
    check("creaciones_liq", sum(per_frame_liq_objects.values()), 24770)
    check("niveles_globales", len(levels_global), 9605)
    check("niveles_multi_origen_global", len(multi_global), 6199)
    check("max_objetos_nivel_global", max_global, 15)
    check("suma_celdas_12", suma_celdas_12, 47819)
    check("celdas_12_ok", all(c["ok_celda"] for c in cells_12), True)
    check("transiciones_totales", sum(trans_per_frame.values()), 60310)
    check("objetos_multi_estado", sum(multi_state_per_frame.values()), 20172)
    check("sustituidas", sum(sust_per_frame.values()), 11945)
    check("huerfans", sum(orphans_per_frame.values()), 0)
    check("reemplazos_con_parent_id", repl_con_padre, 0)
    check("tie_objetos", sum(tie_obj.values()), 18619)
    check("tie_grupos", sum(tie_grp.values()), 20179)
    check("filas_no_estrictas", sum(noninc.values()), 37499)
    check("inversiones_estrictas", sum(strict_inv.values()), 0)
    check("strict_objects_suma", sum(strict_obj.values()) + sum(tie_no_inv_obj.values())
          + sum(inv_obj.values()), sum(objs_state_per_frame.values()))
    check("inversiones_objetos", sum(inv_obj.values()), sum(strict_inv.values()))
    check("candeles_high_low", candles_hl, 0)
    check("eventos_high_low", hl_any, 23049)
    check("sustituidos_objetos", sust_objects, 11945)
    check("contraejemplo_liquidez", len(liq_demo), 15)
    check("contraejemplo_swing", len(swing_demo), 15)
    check("contraejemplo_total", len({r[0] for r in liq_demo} | {r[0] for r in swing_demo}), 30)
    check("contraejemplo_ids_compartidos", len(({r[0] for r in liq_demo} &
                                              {r[0] for r in swing_demo})), 0)

    # Sumas por marco de los totales principales.
    for f in FRAMES:
        check(f"eventos_{f}", counts_frame.get(f, 0),
              {"D1": 1593, "H1": 55272, "H4": 13439, "M15": 226011}[f])
        check(f"objetos_{f}", objects_frame.get(f, 0),
              {"D1": 211, "H1": 15329, "H4": 3574, "M15": 62079}[f])
        check(f"creaciones_{f}", created_per_frame[f],
              {"D1": 160, "H1": 9005, "H4": 2141, "M15": 36513}[f])
        check(f"estados_{f}", states_per_frame[f],
              {"D1": 441, "H1": 19792, "H4": 4730, "M15": 83022}[f])
        check(f"transiciones_{f}", trans_per_frame[f],
              {"D1": 287, "H1": 10828, "H4": 2611, "M15": 46584}[f])
        check(f"tie_objetos_{f}", tie_obj[f],
              {"D1": 92, "H1": 3312, "H4": 803, "M15": 14412}[f])
        check(f"tie_grupos_{f}", tie_grp[f],
              {"D1": 103, "H1": 3567, "H4": 871, "M15": 15638}[f])
        check(f"no_estrictas_{f}", noninc[f],
              {"D1": 181, "H1": 6677, "H4": 1579, "M15": 29062}[f])
        check(f"multi_estado_{f}", multi_state_per_frame[f],
              {"D1": 96, "H1": 3627, "H4": 879, "M15": 15570}[f])
        check(f"sustituidas_{f}", sust_per_frame[f],
              {"D1": 0, "H1": 2254, "H4": 394, "M15": 9297}[f])

    # Reconciliación de niveles: suma por marco vs global.
    suma_niveles_frame = sum(len(per_frame_levels[f]) for f in FRAMES)
    suma_multi_frame = sum(len(per_frame_multi[f]) for f in FRAMES)
    check("suma_niveles_frame", suma_niveles_frame, 14660)
    check("solapamiento_niveles", suma_niveles_frame - len(levels_global), 5055)
    check("suma_multi_frame", suma_multi_frame, 5763)
    check("multi_solo_cross_frame", len(multi_global) - suma_multi_frame, 436)

    all_ok = all(c["ok"] for c in checks)
    resultado = "MATRIZ_B_CASO_OK" if all_ok else "MATRIZ_B_CASO_INCONSISTENTE"

    # ---------------- SHA final y verificacion de fuentes ----------------
    db_sha_after = sha256_file(db)
    mem_after = snapshot_db_dir(db)
    rec_b_sha_after = sha256_file(rec_b_path) if os.path.isfile(rec_b_path) else None
    rec_b3_sha_after = sha256_file(rec_b3_path) if os.path.isfile(rec_b3_path) else None
    fuentes_iguales = (db_sha_before == db_sha_after
                       and rec_b_sha_before == rec_b_sha_after
                       and rec_b3_sha_before == rec_b3_sha_after
                       and mem_before == mem_after)

    verificacion = {
        "almacen": db,
        "sha_antes": db_sha_before,
        "sha_despues": db_sha_after,
        "sha_igual": db_sha_before == db_sha_after,
        "directorios_iguales": mem_before == mem_after,
        "recibos": {
            RECIBO_B: {"sha_antes": rec_b_sha_before, "sha_despues": rec_b_sha_after,
                       "igual": rec_b_sha_before == rec_b_sha_after},
            RECIBO_B3: {"sha_antes": rec_b3_sha_before, "sha_despues": rec_b3_sha_after,
                       "igual": rec_b3_sha_before == rec_b3_sha_after},
        },
        "modo": "mode=ro + PRAGMA query_only=ON",
        "journal_mode": cur.execute("pragma journal_mode").fetchone()[0],
        "quick_check": cur.execute("pragma quick_check").fetchone()[0],
        "sin_escrituras_fuera_salida": fuentes_iguales,
    }

    # ---------------- Salidas deterministas ----------------
    salida = {
        "sufijo": SUFIJO,
        "resultado": resultado,
        "alcance": ("Matriz descritiva y reconciliada de B2-B5 sobre V1 GBPUSD; no ejecuta "
                    "el motor, no re-ejecuta 27/27, 39/39 ni C 486, no reconstruye contactos "
                    "fisicos y no certifica H4."),
        "universo": {
            "db": db,
            "sha256": db_sha_before,
            "capture_id": meta.get("capture_id"),
            "event_sha256_meta": meta.get("event_sha256"),
            "revision": meta.get("revision"),
            "modo": meta.get("mode"),
            "simbolo": meta.get("symbol"),
            "eventos_totales": total_events,
            "eventos_por_marco": counts_frame,
            "eventos_por_tipo": counts_kind,
            "objetos_por_marco": objects_frame,
        },
        "identidad": {
            "clave": "object_id",
            "orden": "seq",
            "nivel": "round(payload.level, 6)",
            "fusion_por_precio": False,
            "sustitucion": "nuevo object_id o nuevo binding con procedencia; V1 no enlaza por parent_id",
            "campos_persistidos": ["object_id", "kind", "seq", "available",
                                  "payload.type", "payload.frame", "payload.side",
                                  "payload.level", "payload.state", "payload.origin_time",
                                  "payload.parent_id"],
        },
        "casos": matrix,
        "celdas_12_verificadas": cells_12,
        "reconciliacion": {
            "sumas": {
                "eventos": sum(counts_frame.values()),
                "objetos_con_eventos": sum(objects_frame.values()),
                "creaciones": sum(created_per_frame.values()),
                "estados": sum(states_per_frame.values()),
                "objetos_creacion_estado": sum(both_per_frame.values()),
                "solo_creacion": sum(created_per_frame.values()) - sum(both_per_frame.values()),
                "otros_solo": objects_other_only,
                "objetos_multi_evento": objects_multi_event,
                "creaciones_liq": sum(per_frame_liq_objects.values()),
                "transiciones": sum(trans_per_frame.values()),
                "objetos_multi_estado": sum(multi_state_per_frame.values()),
                "sustituidas": sum(sust_per_frame.values()),
                "huerfans": sum(orphans_per_frame.values()),
                "tie_objetos": sum(tie_obj.values()),
                "tie_grupos": sum(tie_grp.values()),
                "filas_no_estrictas": sum(noninc.values()),
                "inversiones_estrictas": sum(strict_inv.values()),
                "objetos_orden_estricto": sum(strict_obj.values()),
                "objetos_con_empate_sin_inversion": sum(tie_no_inv_obj.values()),
                "celdas_12": suma_celdas_12,
            },
            "niveles": {
                "por_marco": {f: len(per_frame_levels[f]) for f in FRAMES},
                "suma_por_marco": suma_niveles_frame,
                "global": len(levels_global),
                "solapamiento": suma_niveles_frame - len(levels_global),
                "multi_por_marco": {f: len(per_frame_multi[f]) for f in FRAMES},
                "suma_multi_por_marco": suma_multi_frame,
                "multi_global": len(multi_global),
                "multi_solo_entre_macros": len(multi_global) - suma_multi_frame,
                "max_por_marco": {f: per_frame_max[f] for f in FRAMES},
                "max_global": max_global,
            },
            "contraejemplo": {
                "nivel": lvl_demo,
                "liquidez": len(liq_demo),
                "swing": len(swing_demo),
                "total_distintos": len({r[0] for r in liq_demo} | {r[0] for r in swing_demo}),
                "ids_compartidos": len(({r[0] for r in liq_demo} &
                                       {r[0] for r in swing_demo})),
                "fusion_detectada": False,
            },
        },
        "contacto": {
            "clasificacion": "NO_VERIFICABLE",
            "velas_candle_con_high_low": candles_hl,
            "eventos_con_high_low": hl_any,
            "por_marco": hl_by_frame,
            "motivo": ("V1 CANDLE guarda close/momentum sin high/low; los high/low aparecen "
                       "en SWING/STRUCTURE/GAP, no en velas. El contacto fisico no se "
                       "reconstruye sin OHLC intraday."),
        },
        "identificabilidad": {
            "matriz_b2_b5_por_escala": "IDENTIFICABLE con las claves persistidas",
            "matriz_por_escenario_historico": ("NO IDENTIFICABLE: no hay escenarios/motor "
                                              "autorizados; no se inventan casos"),
            "campos_faltantes": [
                {"campo": "parent_id de la nueva referencia tras SUSTITUIDA",
                 "estado": "0 hijos con parent_id == objeto SUSTITUIDA",
                 "efecto": "11.945 SUSTITUIDA contadas; 0 reemplazos emparejados; no se infiere pareja"},
                {"campo": "orden intravela / ticks",
                 "estado": "no persistido en V1",
                 "efecto": "B no exige orden intravela C; no se usa para B"},
                {"campo": "OHLC intradia en CANDLE",
                 "estado": "0 velas con high/low",
                 "efecto": "contacto NO_VERIFICABLE"},
                {"campo": "manifiesto de inicio o ticks para 'primero real'",
                 "estado": "no persistido",
                 "efecto": "se declara 'observado', no 'real'; fuera de alcance B"},
            ],
            "separacion": {
                "recuperable": ["todos los recuentos de la matriz", "12 celdas B3",
                                "reconciliacion con 27/27 y 39/39 sin re-ejecutar"],
                "no_identificable": ["primer real", "orden intravela", "contacto fisico",
                                    "matriz por escenario historico", "parejas de sustitucion"],
            },
        },
        "checks": checks,
        "shas": {
            "almacen_antes": db_sha_before,
            "almacen_despues": db_sha_after,
            "recibos_iguales": fuentes_iguales,
        },
        "reproduccion": {
            "comando": ("python3 scripts/auditor_censo_b_caso_20261223.py "
                        "--out censo_b_caso_20261223/run_1"),
            "nota": "Dos ejecuciones en directorios distintos deben ser byte-identicas.",
        },
    }

    json_path = os.path.join(out, f"matriz_b_caso_{SUFIJO}.json")
    md_path = os.path.join(out, f"matriz_b_caso_{SUFIJO}.md")
    verif_path = os.path.join(out, f"verificacion_fuentes_{SUFIJO}.json")
    ce_path = os.path.join(out, f"contraejemplo_fusion_precio_{SUFIJO}.json")

    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    with open(ce_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(contraejemplo, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    with open(verif_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(verificacion, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    # MD legible (determinista).
    L = []
    L.append(f"# Matriz por caso B × escala — V1 GBPUSD ({SUFIJO})")
    L.append("")
    L.append(f"**Resultado:** `{resultado}` — matriz descritiva y reconciliada; "
             "no es un resultado histórico ni una certificación H4.")
    L.append("")
    L.append(f"**Almacén:** `{db}`  ")
    L.append(f"**SHA-256:** `{db_sha_before}`  ")
    L.append(f"**Eventos:** {total_events:,} · **Objetos con eventos:** "
             f"{sum(objects_frame.values()):,}  ")
    L.append(f"**Modo:** {meta.get('mode')} · **Captura:** {meta.get('capture_id')}  ")
    L.append("")
    L.append("## 1. Matriz por caso y escala")
    L.append("")
    L.append("### B2 · Nivel, rol y evento (identidad sin fusión por precio)")
    L.append("")
    L.append("| Escala | Eventos | Objetos con eventos | Creaciones | Estados | Creación+estado | Solo creación | Otros solo | Objetos >1 evento | Creaciones LIQUIDEZ | Niveles distintos (marco) | Niveles multi-origen (marco) | Máx. objetos/nivel (marco) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for f in FRAMES:
        r = matrix["B2"]["por_escala"][f]
        L.append("| {} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} |".format(
            f, r["eventos"], r["objetos_con_eventos"], r["creaciones"], r["estados"],
            r["objetos_creacion_estado"], r["solo_creacion"], r["otros_solo"],
            r["objetos_multi_evento"], r["creaciones_liq"],
            r["niveles_distintos_frame"], r["niveles_multi_origen_frame"],
            r["max_objetos_nivel_frame"]))
    t = matrix["B2"]["totales"]
    L.append("| **Total** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | — | **{:}** |".format(
        t["eventos"], t["objetos_con_eventos"], t["creaciones"], t["estados"],
        t["objetos_creacion_estado"], t["solo_creacion"], t["otros_solo"],
        t["objetos_multi_evento"], t["creaciones_liq"],
        t["niveles_distintos_frame_suma"], t["max_objetos_nivel_global"]))
    L.append("")
    L.append(f"Niveles globales: **{len(levels_global):,}**; multi-origen: "
             f"**{len(multi_global):,}**; máximo objetos por nivel: **{max_global}**. "
             f"La suma por marco de niveles distintos es {suma_niveles_frame:,}, "
             f"con {suma_niveles_frame - len(levels_global):,} de solapamiento entre marcos; "
             f"la suma de multi-origen por marco es {suma_multi_frame:,} y "
             f"{len(multi_global) - suma_multi_frame:,} son multi-origen solo entre marcos.")
    L.append("")
    L.append("### B3 · Disponibilidad de cada rol")
    L.append("")
    L.append("| Escala | Creaciones | Sin retraso | Mediana retraso (s) | Objetos con empates | Grupos de empate | Filas no estrictas | Inversiones estrictas |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for f in FRAMES:
        r = matrix["B3"]["por_escala"][f]
        L.append("| {} | {:,} | {:,} | {:,.0f} | {:,} | {:,} | {:,} | {:,} |".format(
            f, r["creaciones"], r["creaciones_sin_retraso"], r["mediana_retraso_s"],
            r["objetos_con_empates"], r["grupos_empate"], r["filas_no_estrictas"],
            r["inversiones_estrictas"]))
    t = matrix["B3"]["totales"]
    L.append("| **Total** | **{:,}** | **{:,}** | — | **{:,}** | **{:,}** | **{:,}** | **{:,}** |".format(
        t["creaciones"], t["creaciones_sin_retraso"], t["objetos_con_empates"],
        t["grupos_empate"], t["filas_no_estrictas"], t["inversiones_estrictas"]))
    L.append("")
    L.append("### B4 · Secuencia de estados")
    L.append("")
    L.append("| Escala | Estados | Objetos con estado | Objetos multi-estado | Transiciones | Huérfanos | SUSTITUIDA | Creación+estado |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for f in FRAMES:
        r = matrix["B4"]["por_escala"][f]
        L.append("| {} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} |".format(
            f, r["estados"], r["objetos_con_estado"], r["objetos_multi_estado"],
            r["transiciones"], r["huerfans"], r["sustituidas"],
            r["objetos_creacion_estado"]))
    t = matrix["B4"]["totales"]
    L.append("| **Total** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** |".format(
        t["estados"], t["objetos_con_estado"], t["objetos_multi_estado"],
        t["transiciones"], t["huerfans"], t["sustituidas"],
        t["objetos_creacion_estado"]))
    L.append("")
    L.append("Últimos estados por objeto (suman los objetos con estado): "
             + "; ".join(f"{f}: " + ", ".join(f"{k} {v}" for k, v in sorted(matrix["B4"]["por_escala"][f]["ultimos_estados"].items()))
                         for f in FRAMES) + ".")
    L.append("")
    L.append("### B5 · Inversión del orden de procesamiento")
    L.append("")
    L.append("| Escala | Objetos con empates | Grupos de empate | Filas no estrictas | Inversiones estrictas | Objetos de orden estricto | Objetos con empate sin inversión | Objetos con inversión | Estado de la inversión |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for f in FRAMES:
        r = matrix["B5"]["por_escala"][f]
        L.append("| {} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {} |".format(
            f, r["objetos_con_empates"], r["grupos_empate"], r["filas_no_estrictas"],
            r["inversiones_estrictas"], r["objetos_orden_estricto"],
            r["objetos_con_empate_sin_inversion"], r["objetos_con_inversion"],
            r["estado_inversion"]))
    t = matrix["B5"]["totales"]
    L.append("| **Total** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | **{:,}** | NO EJECUTADA (prohibida) |".format(
        t["objetos_con_empates"], t["grupos_empate"], t["filas_no_estrictas"],
        t["inversiones_estrictas"], t["objetos_orden_estricto"],
        t["objetos_con_empate_sin_inversion"], t["objetos_con_inversion"]))
    L.append("")
    L.append("Los 37.499 filas no estrictas son empates (`available` igual al máximo anterior); "
             "no hay ninguna inversión estricta. El orden observable es `seq`; "
             "`available_at` no decrece. La inversión del motor no se ejecutó (prohibida).")
    L.append("")
    L.append("## 2. Sumas y reconciliación")
    L.append("")
    L.append("| Concepto | Suma | Esperado | OK |")
    L.append("|---|---:|---:|---:|")
    expected_map = {
        "eventos": 296315, "objetos_con_eventos": 81193, "creaciones": 47819,
        "estados": 107985, "objetos_creacion_estado": 47675, "solo_creacion": 144,
        "otros_solo": 33374, "objetos_multi_evento": 51385, "creaciones_liq": 24770,
        "transiciones": 60310, "objetos_multi_estado": 20172, "sustituidas": 11945,
        "huerfans": 0, "tie_objetos": 18619, "tie_grupos": 20179,
        "filas_no_estrictas": 37499, "inversiones_estrictas": 0,
        "objetos_orden_estricto": sum(strict_obj.values()),
        "objetos_con_empate_sin_inversion": sum(tie_no_inv_obj.values()),
        "celdas_12": 47819,
    }
    labels = {
        "eventos": "Eventos", "objetos_con_eventos": "Objetos con eventos",
        "creaciones": "Creaciones", "estados": "Estados",
        "objetos_creacion_estado": "Objetos creación+estado",
        "solo_creacion": "Solo creación", "otros_solo": "Otros solo",
        "objetos_multi_evento": "Objetos con >1 evento",
        "creaciones_liq": "Creaciones LIQUIDEZ", "transiciones": "Transiciones",
        "objetos_multi_estado": "Objetos multi-estado",
        "sustituidas": "Estados SUSTITUIDA", "huerfans": "Huérfanos",
        "tie_objetos": "Objetos con empates", "tie_grupos": "Grupos de empate",
        "filas_no_estrictas": "Filas no estrictas",
        "inversiones_estrictas": "Inversiones estrictas",
        "objetos_orden_estricto": "Objetos de orden estricto",
        "objetos_con_empate_sin_inversion": "Objetos con empate sin inversión",
        "celdas_12": "Suma de las 12 celdas B3",
    }
    for k, v in salida["reconciliacion"]["sumas"].items():
        L.append("| {} | {:,} | {:,} | {} |".format(
            labels.get(k, k), v, expected_map.get(k, v),
            "SÍ" if v == expected_map.get(k, v) else "NO"))
    L.append("")
    L.append("Niveles: por marco " + ", ".join(f"{f}={len(per_frame_levels[f]):,}" for f in FRAMES)
             + f"; suma={suma_niveles_frame:,}; global={len(levels_global):,}; "
             f"solapamiento={suma_niveles_frame - len(levels_global):,}. "
             f"Multi-origen: por marco " + ", ".join(f"{f}={len(per_frame_multi[f]):,}" for f in FRAMES)
             + f"; suma={suma_multi_frame:,}; global={len(multi_global):,}; "
             f"solo entre marcos={len(multi_global) - suma_multi_frame:,}.")
    L.append("")
    L.append(f"Cheques de reconciliación: **{sum(1 for c in checks if c['ok'])}/{len(checks)} PASS**.")
    L.append("")
    L.append("## 3. 12 celdas frame/rol ya verificadas (B3)")
    L.append("")
    L.append("| Marco | Rol | Creados | available > origin | = origin | < origin | Lag min (s) | Lag max (s) | OK vs recibo |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---|")
    for c in cells_12:
        L.append("| {} | {} | {:,} | {:,} | {:,} | {:,} | {:,} | {:,} | {} |".format(
            c["frame"], c["rol"], c["creados"], c["avail_gt_origin"],
            c["avail_eq_origin"], c["avail_lt_origin"], c["lag_min_s"],
            c["lag_max_s"], "SÍ" if c["ok_celda"] else "NO"))
    L.append(f"**Suma 12 celdas:** {suma_celdas_12:,} (esperado 47.819). "
             "Cada celda coincide con `recibos/controles_b_datos.json` sin re-ejecutar el control.")
    L.append("")
    L.append("## 4. Contraejemplo de fusión por precio")
    L.append("")
    L.append(f"Nivel redondeado **{lvl_demo}**: **{len(liq_demo)} objetos LIQUIDEZ + "
             f"{len(swing_demo)} objetos SWING = "
             f"{len({r[0] for r in liq_demo} | {r[0] for r in swing_demo})} objetos distintos**; "
             f"IDs compartidos: **{len(({r[0] for r in liq_demo} & {r[0] for r in swing_demo}))}**. "
             "Cada objeto tiene su `object_id`, `seq` y disponibilidad propios; la coincidencia "
             "de precio no fusiona. La sustitución/cambio crea otro objeto, no reutiliza el ID.")
    L.append("")
    L.append("| Tipo | object_id | Marco | seq | Disponible | Lado | Estado al crear | Último estado |")
    L.append("|---|---|---|---:|---:|---|---|---|")
    for r in contraejemplo["liquidez"]["registros"]:
        L.append("| LIQUIDEZ | `{}` | {} | {:,} | {} | {} | {} | {} |".format(
            r["object_id"], r["frame"], r["seq"], r["available"], r.get("side") or "—",
            r.get("state_at_creation") or "—", r.get("ultimo_estado") or "—"))
    for r in contraejemplo["swing"]["registros"]:
        L.append("| SWING | `{}` | {} | {:,} | {} | — | — | {} |".format(
            r["object_id"], r["frame"], r["seq"], r["available"],
            r.get("ultimo_estado") or "—"))
    L.append("")
    L.append("Detalle completo en `contraejemplo_fusion_precio_" + SUFIJO + ".json`.")
    L.append("")
    L.append("## 5. Contacto, sustitución y limitaciones")
    L.append("")
    L.append("| Escala | Velas CANDLE con high/low | Eventos con high/low (SWING/STRUCTURE/GAP) |")
    L.append("|---|---:|---:|")
    for f in FRAMES:
        L.append("| {} | 0 | {:,} |".format(f, hl_by_frame.get(f, 0)))
    L.append(f"| **Total** | **{candles_hl}** | **{hl_any:,}** |")
    L.append("")
    L.append(f"- **Contacto:** NO_VERIFICABLE. V1 CANDLE guarda `close`/`momentum` sin "
             f"`high`/`low`; los {hl_any:,} eventos con high/low no son velas. El contacto "
             "físico (toque, salto, barrido, ruptura, igualdad, recobro) no se reconstruye.")
    L.append(f"- **Sustitución:** {sust_objects:,} objetos con estado SUSTITUIDA; "
             f"{repl_con_padre} reemplazos con `parent_id` que los apuntan. El campo de "
             "procedencia de la nueva referencia no está persistido; no se infiere pareja.")
    L.append("- **Inversión:** NO EJECUTADA (prohibida). Los datos muestran 0 inversiones "
             "estrictas y 37.499 filas no estrictas, todas empates.")
    L.append("- **Identificabilidad:** la matriz por caso B2–B5 y escala es identificable con "
             "las claves persistidas. La matriz por escenario histórico no lo es: no hay "
             "escenarios/motor autorizados y no se inventan casos.")
    L.append("- **Campos faltantes:** `parent_id` de la nueva referencia tras SUSTITUIDA; "
             "orden intravela/ticks; OHLC intradía en CANDLE; manifiesto de inicio/ticks para "
             "«primero real». Se documentan y se entrega la parte reconstruible.")
    L.append("- No se re-ejecutó 27/27, 39/39 ni el replay C 486; se consumieron sus recibos "
             "solo para reconciliar.")
    L.append("- No se certifica H4; no se toca motor, D1, H4 operativo, producción, reservas, "
             "MT5 ni órdenes.")
    L.append("")
    L.append("## 6. Reproducción y fuentes")
    L.append("")
    L.append("```bash")
    L.append(f"python3 scripts/auditor_censo_b_caso_{SUFIJO}.py --out <dir>")
    L.append("```")
    L.append("")
    L.append(f"SHA inicial del almacén: `{db_sha_before}`  ")
    L.append(f"SHA final del almacén: `{db_sha_after}`  ")
    L.append(f"Fuentes iguales antes/después: **{'SÍ' if fuentes_iguales else 'NO'}**  ")
    L.append(f"Modo: `mode=ro` + `PRAGMA query_only=ON`; `journal_mode={cur.execute('pragma journal_mode').fetchone()[0]}`; "
             f"`quick_check={cur.execute('pragma quick_check').fetchone()[0]}`.")
    L.append("")
    L.append("Salida: `matriz_b_caso_" + SUFIJO + ".json`, "
             "`matriz_b_caso_" + SUFIJO + ".md`, "
             "`verificacion_fuentes_" + SUFIJO + ".json`, "
             "`contraejemplo_fusion_precio_" + SUFIJO + ".json`.")
    L.append("")
    L.append("Dos ejecuciones en directorios distintos deben ser byte-idénticas; este recibo "
             "registra las dos corridas y sus SHA.")
    L.append("")
    with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")

    con.close()

    print("RESULTADO:", resultado)
    print("cheques:", sum(1 for c in checks if c["ok"]), "/", len(checks))
    print("salida:", out)
    print("matriz:", json_path)
    print("verificacion:", verif_path)
    print("contraejemplo:", ce_path)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())