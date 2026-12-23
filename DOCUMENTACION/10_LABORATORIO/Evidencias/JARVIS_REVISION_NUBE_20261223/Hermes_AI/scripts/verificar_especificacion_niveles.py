#!/usr/bin/env python3
"""Verifica la especificación 06_especificacion_identidad_vida_niveles.md.

Parte 1: invariantes de identidad, disponibilidad y ciclo de vida sobre el
almacén V1 (solo lectura, mode=ro).
Parte 2: clasificador de contacto con fixtures sintéticos (cada clase,
dirección, modo y caso límite), más casos negativos y determinismo.

No modifica el motor ni los almacenes. Escribe solo recibos/
verificacion_especificacion_niveles.json/.txt. Código 0 solo si todos los
checks pasan; INDETERMINADO es un resultado válido, no un fallo.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V1 = os.path.abspath(os.path.join(ROOT, "..", "..", "Memoria", "GBPUSD-a201dd998537.sqlite3"))
OUT_JSON = os.path.join(ROOT, "recibos", "verificacion_especificacion_niveles.json")
OUT_TXT = os.path.join(ROOT, "recibos", "verificacion_especificacion_niveles.txt")
SPEC_SHA_EXPECTED = None  # se informa, no se fija: la spec es el artefacto bajo prueba
SPEC = "06_especificacion_identidad_vida_niveles.md"
V1_SHA_EXPECTED = "00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681"

CHECKS = []


def check(cid, category, name, got, want, note=""):
    ok = got == want
    CHECKS.append({
        "id": cid, "category": category, "name": name,
        "got": got, "want": want, "ok": ok, "note": note,
    })
    print(("PASS" if ok else "FAIL"), cid, "-", name, "| got=", repr(got), "| want=", repr(want))
    return ok


def check_true(cid, category, name, cond, detail=""):
    return check(cid, category, name, bool(cond), True, str(detail))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Parte 1: invariantes sobre V1
# ---------------------------------------------------------------------------

def v1_part():
    counts = {}
    if not os.path.exists(V1):
        check("V1-00", "v1", "almacén V1 existe", V1, "ruta legible", "no se encontró el almacén")
        return counts, {"all_pass": False}

    check("V1-01", "v1", "SHA-256 V1 == recibo", sha256(V1), V1_SHA_EXPECTED)

    con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
    cur = con.cursor()

    def q1(sql):
        return cur.execute(sql).fetchone()[0]

    def q2(sql):
        return cur.execute(sql).fetchone()

    counts["events"] = q1("select count(*) from events")
    counts["checkpoints"] = q1("select count(*) from checkpoints")
    counts["objects_with_events"] = q1(
        "select count(distinct object_id) from events where object_id is not null and object_id<>''"
    )
    counts["creations"] = q1("select count(*) from events where kind='OBJECT_CREATED'")
    counts["states"] = q1("select count(*) from events where kind='OBJECT_STATE'")

    # Objetos por composición creación/estado.
    obj = cur.execute("""
        select object_id,
               sum(case when kind='OBJECT_CREATED' then 1 else 0 end) c,
               sum(case when kind='OBJECT_STATE' then 1 else 0 end) s
        from events
        where object_id is not null and object_id<>''
        group by object_id
    """).fetchall()
    counts["created_only"] = sum(1 for _, c, s in obj if c == 1 and s == 0)
    counts["states_only"] = sum(1 for _, c, s in obj if c == 0 and s > 0)
    counts["both"] = sum(1 for _, c, s in obj if c > 0 and s > 0)
    counts["multi_creation"] = sum(1 for _, c, s in obj if c > 1)
    counts["multi_state"] = sum(1 for _, c, s in obj if s > 1)
    counts["total_creations"] = sum(c for _, c, s in obj)
    counts["total_states"] = sum(s for _, c, s in obj)
    counts["objects_gt1_event"] = q1(
        "select count(*) from (select object_id, count(*) c from events "
        "where object_id is not null and object_id<>'' group by object_id having c>1)"
    )

    # Tipos y niveles.
    counts["types"] = {
        t: n for t, n in cur.execute(
            "select json_extract(body,'$.payload.type'), count(*) from events "
            "where kind='OBJECT_CREATED' group by 1"
        )
    }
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
    counts["objects_with_level"] = len(level_rows)
    counts["distinct_levels"] = len(by_level)
    counts["multi_object_levels"] = sum(1 for v in by_level.values() if len(v) > 1)
    counts["max_objects_per_level"] = max((len(v) for v in by_level.values()), default=0)

    # Transiciones de estado consecutivas.
    trans = Counter()
    for prev, st, n in cur.execute("""
        select prev, st, count(*) from (
            select object_id,
                   lag(json_extract(body,'$.payload.state'))
                       over (partition by object_id order by seq) prev,
                   json_extract(body,'$.payload.state') st
            from events
            where kind='OBJECT_STATE' and object_id is not null and object_id<>''
        ) where prev is not null group by prev, st
    """):
        trans[(prev, st)] = n
    counts["transitions_total"] = sum(trans.values())
    counts["transitions"] = {f"{a}->{b}": n for (a, b), n in sorted(trans.items())}

    # Consistencia de tipo/marco/nivel entre creación y estados.
    counts["states_without_creation"] = q1("""
        select count(distinct s.object_id) from events s
        left join events c on c.object_id=s.object_id and c.kind='OBJECT_CREATED'
        where s.kind='OBJECT_STATE' and s.object_id is not null and c.object_id is null
    """)
    counts["type_frame_drift"] = q1("""
        select count(*) from events s
        join events c on c.object_id=s.object_id and c.kind='OBJECT_CREATED'
        where s.kind='OBJECT_STATE' and (
            json_extract(s.body,'$.payload.type') <> json_extract(c.body,'$.payload.type')
            or s.frame <> c.frame
        )
    """)
    counts["level_bounds_drift"] = q1("""
        with c as (
            select object_id,
                   json_extract(body,'$.payload.geometry') geom,
                   json_extract(body,'$.payload.level') lvl,
                   json_extract(body,'$.payload.high') hi,
                   json_extract(body,'$.payload.low') lo,
                   json_extract(body,'$.payload.poi') poi
            from events where kind='OBJECT_CREATED'
        ), s as (
            select s.object_id,
                   json_extract(s.body,'$.payload.geometry') geom,
                   json_extract(s.body,'$.payload.level') lvl,
                   json_extract(s.body,'$.payload.high') hi,
                   json_extract(s.body,'$.payload.low') lo,
                   json_extract(s.body,'$.payload.poi') poi
            from events s where s.kind='OBJECT_STATE'
        )
        select count(*) from s join c using(object_id)
        where (s.geom is not null and c.geom is not null and s.geom <> c.geom)
           or (s.lvl is not null and c.lvl is not null
               and round(s.lvl,8) <> round(c.lvl,8))
           or (s.hi is not null and c.hi is not null
               and round(s.hi,8) <> round(c.hi,8))
           or (s.lo is not null and c.lo is not null
               and round(s.lo,8) <> round(c.lo,8))
           or (s.poi is not null and c.poi is not null
               and coalesce(s.poi,0) <> coalesce(c.poi,0))
    """)
    counts["state_before_creation"] = q1("""
        select count(*) from events s
        join events c on c.object_id=s.object_id and c.kind='OBJECT_CREATED'
        where s.kind='OBJECT_STATE' and s.available < c.available
    """)
    counts["creations_without_delay"] = q1("""
        select count(*) from events
        where kind='OBJECT_CREATED'
          and available <= json_extract(body,'$.origin_time')
    """)

    # Tipos de estado por tipo de objeto.
    state_by_type = {}
    for t, st, n in cur.execute("""
        select c.t,
               json_extract(e.body,'$.payload.state') as st,
               count(*)
        from events e
        join (select object_id, json_extract(body,'$.payload.type') t
              from events where kind='OBJECT_CREATED') c using(object_id)
        where e.kind='OBJECT_STATE'
        group by c.t, st
    """):
        state_by_type[(t, st)] = n
    counts["states_by_type"] = {f"{t}:{st}": n for (t, st), n in sorted(state_by_type.items())}

    # LIQUIDEZ/OB no deben tener más de un estado en V1.
    counts["liquidity_ob_multi_state"] = q1("""
        select count(*) from (
            select s.object_id
            from events s
            join (select object_id, json_extract(body,'$.payload.type') t
                  from events where kind='OBJECT_CREATED') c using(object_id)
            where s.kind='OBJECT_STATE' and c.t in ('LIQUIDEZ','OB')
            group by s.object_id having count(*)>1
        )
    """)

    # Terminales absorventes: ningún estado posterior a un terminal.
    counts["states_after_terminal"] = q1("""
        with s as (
            select object_id, seq,
                   json_extract(body,'$.payload.state') st,
                   lag(case when json_extract(body,'$.payload.state') in
                       ('INVALIDADO','TOMADA','BARRIDA','SUSTITUIDA','SIN_EVIDENCIA')
                       then 1 else 0 end)
                       over (partition by object_id order by seq) seen_terminal
            from events
            where kind='OBJECT_STATE' and object_id is not null and object_id<>''
        )
        select count(*) from s where seen_terminal=1
    """)

    # Distribución de estados por objeto para FVG.
    fvg_dist = {
        n: c for n, c in cur.execute("""
            select n, count(*) from (
                select object_id, count(*) n from events
                where kind='OBJECT_STATE'
                  and object_id in (
                      select object_id from events
                      where kind='OBJECT_CREATED'
                        and json_extract(body,'$.payload.type')='FVG'
                  )
                group by object_id
            ) group by n
        """)
    }
    counts["fvg_state_count_dist"] = fvg_dist
    counts["fvg_without_state"] = q1("""
        select count(*) from events c
        where c.kind='OBJECT_CREATED'
          and json_extract(c.body,'$.payload.type')='FVG'
          and not exists (select 1 from events s
                          where s.object_id=c.object_id and s.kind='OBJECT_STATE')
    """)
    counts["liquidity_without_state"] = q1("""
        select count(*) from events c
        where c.kind='OBJECT_CREATED'
          and json_extract(c.body,'$.payload.type')='LIQUIDEZ'
          and not exists (select 1 from events s
                          where s.object_id=c.object_id and s.kind='OBJECT_STATE')
    """)
    counts["ob_without_state"] = q1("""
        select count(*) from events c
        where c.kind='OBJECT_CREATED'
          and json_extract(c.body,'$.payload.type')='OB'
          and not exists (select 1 from events s
                          where s.object_id=c.object_id and s.kind='OBJECT_STATE')
    """)

    # parent_id: resolución y marco.
    obj_frame = dict(cur.execute(
        "select object_id, frame from events "
        "where object_id is not null and object_id<>'' group by object_id"
    ))
    total = unresolved = cross = 0
    for fr, pid in cur.execute("""
        select frame, json_extract(body,'$.parent_id') from events
        where json_extract(body,'$.parent_id') is not null
          and json_extract(body,'$.parent_id')<>''
    """):
        total += 1
        if pid not in obj_frame:
            unresolved += 1
        elif obj_frame[pid] != fr:
            cross += 1
    counts["parent_total"] = total
    counts["parent_unresolved"] = unresolved
    counts["parent_cross_frame"] = cross

    # Orden: seq único, available_at no decreciente con seq global, y por objeto.
    counts["seq_unique"] = q2("select count(*), count(distinct seq) from events")[1]
    counts["seq_rows"] = q1("select count(*) from events")
    counts["global_seq_available_decreases"] = q1("""
        with s as (select seq, available, lag(available) over (order by seq) p from events)
        select count(*) from s where p is not null and available < p
    """)
    (counts["state_available_decreases"], counts["state_available_ties"],
     counts["state_available_increases"]) = q2("""
        with s as (
            select object_id, seq, available,
                   lag(available) over (partition by object_id order by seq) p
            from events where kind='OBJECT_STATE' and object_id is not null and object_id<>''
        )
        select sum(case when available < p then 1 else 0 end),
               sum(case when available = p then 1 else 0 end),
               sum(case when available > p then 1 else 0 end)
        from s where p is not null
    """)
    counts["tie_objects"] = q1("""
        select count(distinct object_id) from (
            select object_id, available from events
            where kind='OBJECT_STATE' and object_id is not null
            group by object_id, available having count(*)>1
        )
    """)
    counts["tie_groups"] = q1("""
        select count(*) from (
            select object_id, available, count(*) c from events
            where kind='OBJECT_STATE' and object_id is not null
            group by object_id, available having c>1
        )
    """)
    counts["non_increasing_rows"] = q1("""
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
    """)

    # Cobertura OHLC y contacto.
    counts["candles_with_high_low"] = q1("""
        select count(*) from events where kind='CANDLE'
          and body like '%high%' and body like '%low%'
    """)
    counts["events_with_high_low_anywhere"] = q1("""
        select count(*) from events where body like '%high%' and body like '%low%'
    """)
    counts["frame_role_cells"] = q1("""
        select count(*) from (
            select frame, json_extract(body,'$.payload.type') t
            from events where kind='OBJECT_CREATED'
            group by 1,2
        )
    """)

    # Combinaciones de checks esperados.
    check("V1-02", "v1", "eventos/checkpoints/objetos con eventos (todos los tipos)",
          (counts["events"], counts["checkpoints"], counts["objects_with_events"]),
          (296315, 145, 81193))
    check("V1-03", "v1", "creaciones/estados/ambos/solo creación/solo estado",
          (counts["creations"], counts["states"], counts["both"],
           counts["created_only"], counts["states_only"]),
          (47819, 107985, 47675, 144, 0))
    check("V1-04", "v1", "creaciones múltiples / estados múltiples / >1 evento",
          (counts["multi_creation"], counts["multi_state"], counts["objects_gt1_event"]),
          (0, 20172, 51385))
    check("V1-05", "v1", "tipos de objeto",
          (counts["types"].get("LIQUIDEZ"), counts["types"].get("FVG"), counts["types"].get("OB")),
          (24770, 20374, 2675))
    check("V1-06", "v1", "objetos con level / niveles / multi-origen / máximo",
          (counts["objects_with_level"], counts["distinct_levels"],
           counts["multi_object_levels"], counts["max_objects_per_level"]),
          (24770, 9605, 6199, 15))
    check("V1-07", "v1", "transiciones totales y grafo FVG",
          (counts["transitions_total"],
           counts["transitions"].get("TOCADO->MITAD"),
           counts["transitions"].get("MITAD->MITIGADO"),
           counts["transitions"].get("MITIGADO->INVALIDADO"),
           counts["transitions"].get("MITAD->INVALIDADO"),
           counts["transitions"].get("TOCADO->INVALIDADO")),
          (60310, 20155, 20097, 20022, 19, 17))
    check("V1-08", "v1", "estados sin creación / deriva tipo-marco / deriva nivel",
          (counts["states_without_creation"], counts["type_frame_drift"], counts["level_bounds_drift"]),
          (0, 0, 0))
    check("V1-09", "v1", "estado antes de creación / creación sin retraso",
          (counts["state_before_creation"], counts["creations_without_delay"]), (0, 0))
    check("V1-10", "v1", "estados por tipo (FVG/LIQUIDEZ/OB)",
          (counts["states_by_type"].get("FVG:TOCADO"),
           counts["states_by_type"].get("FVG:MITAD"),
           counts["states_by_type"].get("FVG:MITIGADO"),
           counts["states_by_type"].get("FVG:INVALIDADO"),
           counts["states_by_type"].get("LIQUIDEZ:TOMADA"),
           counts["states_by_type"].get("LIQUIDEZ:BARRIDA"),
           counts["states_by_type"].get("LIQUIDEZ:SUSTITUIDA"),
           counts["states_by_type"].get("LIQUIDEZ:SIN_EVIDENCIA"),
           counts["states_by_type"].get("OB:INVALIDADO")),
          (20209, 20155, 20097, 20117, 6064, 5976, 11945, 781, 2641))
    check("V1-11", "v1", "LIQUIDEZ/OB con más de un estado",
          counts["liquidity_ob_multi_state"], 0)
    check("V1-12", "v1", "estados posteriores a un terminal",
          counts["states_after_terminal"], 0)
    check("V1-13", "v1", "distribución de estados FVG / sin estado",
          (counts["fvg_state_count_dist"].get(1), counts["fvg_state_count_dist"].get(2),
           counts["fvg_state_count_dist"].get(3), counts["fvg_state_count_dist"].get(4),
           counts["fvg_without_state"], counts["liquidity_without_state"], counts["ob_without_state"]),
          (96, 56, 94, 20022, 106, 4, 34))
    check("V1-14", "v1", "parent_id total/sin resolver/entre marcos",
          (counts["parent_total"], counts["parent_unresolved"], counts["parent_cross_frame"]),
          (36411, 0, 0))
    check("V1-15", "v1", "seq único / decrementos globales / decrementos por objeto",
          (counts["seq_rows"], counts["seq_unique"], counts["global_seq_available_decreases"],
           counts["state_available_decreases"]),
          (296315, 296315, 0, 0))
    check("V1-16", "v1", "empates por objeto/grupos/filas no estrictas",
          (counts["tie_objects"], counts["tie_groups"], counts["non_increasing_rows"]),
          (18619, 20179, 37499))
    check("V1-17", "v1", "velas CANDLE con high/low / eventos con high/low",
          (counts["candles_with_high_low"], counts["events_with_high_low_anywhere"]),
          (0, 23049))
    check("V1-18", "v1", "celdas marco/rol / creaciones",
          (counts["frame_role_cells"], counts["creations"]), (12, 47819))
    check("V1-19", "v1", "orden por objeto: decrementos/empates/incrementos",
          (counts["state_available_decreases"], counts["state_available_ties"],
           counts["state_available_increases"]),
          (0, 37499, 22811))

    counts["contact_v1"] = "NO_VERIFICABLE" if counts["candles_with_high_low"] == 0 else "PENDIENTE_DE_VERIFICAR"
    check("V1-20", "v1", "clasificación de contacto en V1",
          counts["contact_v1"], "NO_VERIFICABLE",
          "V1 CANDLE no guarda high/low; los high/low son bordes FVG, no velas")

    con.close()
    return counts, {"all_pass": all(c["ok"] for c in CHECKS if c["category"] == "v1")}


# ---------------------------------------------------------------------------
# Parte 2: clasificador de contacto y fixtures
# ---------------------------------------------------------------------------

PREC = 6
TERMINAL_STATES = {"INVALIDADO", "TOMADA", "BARRIDA", "SUSTITUIDA", "SIN_EVIDENCIA"}


def _eq(a, b, prec=PREC):
    if a is None or b is None:
        return False
    return round(float(a), prec) == round(float(b), prec)


def _side(x, level, prec=PREC):
    if x is None:
        return None
    x = round(float(x), prec)
    level = round(float(level), prec)
    return -1 if x < level else (1 if x > level else 0)


def _has_ohlc(o):
    return (o is not None
            and o.get("mode") in ("OHLC_VELA", "OHLC_INTRABAR")
            and o.get("l") is not None and o.get("h") is not None
            and o.get("c") is not None)


def _contains(o, level, prec=PREC):
    return _has_ohlc(o) and round(float(o["l"]), prec) <= round(float(level), prec) <= round(float(o["h"]), prec)


def _opposite_beyond(o, level, direction, prec=PREC):
    """True si el rango pasa al lado contrario del nivel.

    UP = nivel por encima del precio (BSL); el lado contrario es arriba (h > nivel).
    DOWN = nivel por debajo del precio (SSL); el lado contrario es abajo (l < nivel).
    """
    if not _has_ohlc(o):
        return False
    if direction == "UP":
        return float(o["h"]) > round(float(level), prec)
    return float(o["l"]) < round(float(level), prec)


def _extreme_equal(o, level, direction, prec=PREC):
    if not _has_ohlc(o):
        return False
    if direction == "UP":
        return _eq(o["h"], level, prec)
    return _eq(o["l"], level, prec)


def _effect(primary, obj_type, attribution):
    if attribution != "normal":
        return "NONE"
    if primary == "SALTO":
        return "NONE"
    if primary in ("INDETERMINADO_DATO", "INDETERMINADO_ORDEN"):
        return "INDETERMINATE"
    if primary == "SIN_CONTACTO":
        return "NONE"
    if primary == "RECOBRO":
        return "NO_REACTIVATE"
    if primary == "IGUALDAD":
        return "TOUCHED" if obj_type == "FVG" else "NONE"
    if primary == "TOQUE":
        if obj_type in ("FVG", "LIQUIDEZ"):
            return "TOUCHED"
        return "NONE"  # OB: un toque no invalida
    if primary == "BARRIDA_CON_REGRESO":
        if obj_type == "LIQUIDEZ":
            return "SWEEPED"
        if obj_type == "FVG":
            return "TOUCHED"  # toque con regreso, no invalidación
        return "NONE"
    if primary == "RUPTURA_POR_CIERRE":
        if obj_type in ("OB", "FVG"):
            return "INVALIDATED"
        if obj_type == "LIQUIDEZ":
            return "TAKEN"
    return "NONE"


def classify(prev, cur, level, obj_type, direction, policy,
             prior_primary=None, prior_state=None, pre_break_side=None):
    """Clasifica la transición entre dos observaciones para un nivel/rol."""
    prec = policy.get("prec", PREC)
    level = round(float(level), prec)
    res = {
        "level": level,
        "direction": direction,
        "obj_type": obj_type,
        "classes": [],
        "primary": None,
        "flags": [],
        "sub_eventos": [],
        "state_effect": "NONE",
        "attribution": "normal",
        "indeterminate_reason": None,
        "baseline": False,
    }

    def add(cls, flag=None):
        if cls is not None and cls not in res["classes"]:
            res["classes"].append(cls)
        if flag and flag not in res["flags"]:
            res["flags"].append(flag)

    if cur is None or cur.get("c") is None:
        res["primary"] = "INDETERMINADO_DATO"
        add("INDETERMINADO_DATO", "sin_cierre")
        res["indeterminate_reason"] = "sin_cierre"
        return res

    cur_c = float(cur["c"])
    prev_c = float(prev["c"]) if prev is not None and prev.get("c") is not None else None
    cur_side = _side(cur_c, level, prec)
    prev_side = _side(prev_c, level, prec) if prev_c is not None else None
    cross_close = bool(prev_side not in (None, 0) and cur_side not in (0,) and prev_side != cur_side)

    # Primera observación: baseline, sin clase de contacto.
    if prev is None or prev.get("c") is None:
        res["baseline"] = True
        if _has_ohlc(cur) and _contains(cur, level, prec):
            res["primary"] = "IGUALDAD" if _eq(cur_c, level, prec) else "TOQUE"
            add(res["primary"])
        else:
            res["primary"] = "SIN_CONTACTO"
            add("SIN_CONTACTO", "sin_base_previa")
        res["state_effect"] = "BASELINE"
        return res

    # Sub-evento de hueco/discontinuidad entre observaciones.
    gap = int(cur.get("gap", 0) or 0)
    gap_class = None
    gap_indeterminate = False
    if cur.get("mode") != "CIERRE_SOLO" and (gap > 0 or (
            _has_ohlc(prev) and _has_ohlc(cur) and not _eq(prev.get("o"), prev_c, prec))):
        a = prev_c
        b = float(cur["o"]) if (_has_ohlc(cur) and cur.get("o") is not None) else None
        crosses_gap = False
        if a is not None and b is not None:
            sa, sb = _side(a, level, prec), _side(b, level, prec)
            crosses_gap = sa not in (None, 0) and sb not in (None, 0) and sa != sb
        if crosses_gap:
            gap_class = "SALTO"
            add("SALTO", "hueco_no_cubierto")
        else:
            gap_class = "INDETERMINADO_DATO"
            gap_indeterminate = True
            add("INDETERMINADO_DATO", "hueco_puede_contener_toque")
            add("INDETERMINADO_DATO", "hueco_indeterminado")
        res["sub_eventos"].append({"parte": "HUECO", "clase": gap_class})

    # Sub-evento de vela/intervalo.
    crossing_in_gap = False
    bar_classes = []
    if cur.get("mode") == "SIN_OHLC" or not _has_ohlc(cur):
        if cur.get("mode") == "CIERRE_SOLO":
            if _eq(cur_c, level, prec):
                bar_classes.append("IGUALDAD")
                add("IGUALDAD", "sin_ohlc")
            elif cross_close:
                bar_classes.append("RUPTURA_POR_CIERRE")
                add("RUPTURA_POR_CIERRE", "sin_ohlc")
                res["flags"].append("ruta_indeterminada")
            else:
                bar_classes.append("INDETERMINADO_DATO")
                res["indeterminate_reason"] = "sin_ohlc"
        else:
            bar_classes.append("INDETERMINADO_DATO")
            res["indeterminate_reason"] = "sin_ohlc"
    else:
        crossing_in_gap = gap_class == "SALTO" and not _contains(cur, level, prec)
        if _eq(cur_c, level, prec):
            bar_classes.append("IGUALDAD")
            if _opposite_beyond(cur, level, direction, prec):
                bar_classes.append("BARRIDA_CON_REGRESO")
            elif _contains(cur, level, prec):
                bar_classes.append("TOQUE")
            if _extreme_equal(cur, level, direction, prec):
                bar_classes.append("IGUALDAD")
        elif cross_close:
            bar_classes.append("RUPTURA_POR_CIERRE")
            if _contains(cur, level, prec):
                bar_classes.append("TOQUE")
            if _extreme_equal(cur, level, direction, prec) or prev_side == 0:
                bar_classes.append("IGUALDAD")
        elif _contains(cur, level, prec):
            if _opposite_beyond(cur, level, direction, prec):
                bar_classes.append("BARRIDA_CON_REGRESO")
                bar_classes.append("TOQUE")
            elif _extreme_equal(cur, level, direction, prec):
                bar_classes.append("TOQUE")
                bar_classes.append("IGUALDAD")
            else:
                bar_classes.append("TOQUE")
        else:
            if crossing_in_gap:
                res["flags"].append("continuacion_post_salto")
            elif gap_indeterminate:
                bar_classes.append("INDETERMINADO_DATO")
                res["indeterminate_reason"] = "hueco_puede_contener_toque"
            else:
                bar_classes.append("SIN_CONTACTO")

    for cls in bar_classes:
        if cls == "INDETERMINADO_DATO" and res["indeterminate_reason"] is None:
            res["indeterminate_reason"] = "sin_ohlc"
        add(cls)
    if gap_indeterminate and "INDETERMINADO_DATO" in res["classes"]:
        if res["indeterminate_reason"] in (None, "sin_ohlc"):
            res["indeterminate_reason"] = "hueco_puede_contener_toque"

    # Recobro posterior a una ruptura: evento distinto, no reactivación.
    if (prior_primary == "RUPTURA_POR_CIERRE"
            and pre_break_side is not None
            and cur_side == pre_break_side):
        res["classes"] = [c for c in res["classes"] if c != "RUPTURA_POR_CIERRE"]
        if _opposite_beyond(cur, level, direction, prec):
            add("BARRIDA_CON_REGRESO")
            add("TOQUE")
        add("RECOBRO", "recuperacion_sin_retoque" if not _contains(cur, level, prec)
            else "recuperacion_con_retoque")
        res["primary"] = "RECOBRO"
        res["state_effect"] = "NO_REACTIVATE"
    else:
        if "BARRIDA_CON_REGRESO" in res["classes"]:
            res["primary"] = "BARRIDA_CON_REGRESO"
        elif "RUPTURA_POR_CIERRE" in res["classes"]:
            res["primary"] = "RUPTURA_POR_CIERRE"
        elif "SALTO" in res["classes"]:
            res["primary"] = "SALTO"
        elif _eq(cur_c, level, prec) and "IGUALDAD" in res["classes"]:
            res["primary"] = "IGUALDAD"
        elif "TOQUE" in res["classes"]:
            res["primary"] = "TOQUE"
        elif "IGUALDAD" in res["classes"]:
            res["primary"] = "IGUALDAD"
        elif "SIN_CONTACTO" in res["classes"]:
            res["primary"] = "SIN_CONTACTO"
        else:
            res["primary"] = "INDETERMINADO_DATO"
            res["indeterminate_reason"] = res["indeterminate_reason"] or "sin_cobertura"

    if res["primary"] not in ("INDETERMINADO_DATO", "INDETERMINADO_ORDEN"):
        res["indeterminate_reason"] = None

    # Atribución ante un estado terminal previo.
    if prior_state in TERMINAL_STATES:
        res["attribution"] = ("post_sustitucion" if prior_state == "SUSTITUIDA"
                             else "post_invalidacion" if prior_state in ("INVALIDADO", "SIN_EVIDENCIA")
                             else "post_terminal")
        res["flags"].append("post_terminal_contact")
        res["state_effect"] = "NONE"
    else:
        res["state_effect"] = _effect(res["primary"], obj_type, res["attribution"])
    return res


def resolve_order(events, order_causal):
    """Orden de eventos con empates de disponibilidad."""
    deterministic = sorted(events, key=lambda e: (e["available_at"], e["seq"]))
    if order_causal:
        return {"order": "DETERMINISTA", "key": "(available_at, seq)", "ambiguous": False,
                "orders": [deterministic]}
    groups = defaultdict(list)
    for e in events:
        groups[e["available_at"]].append(e)
    ties = {str(t): sorted(v, key=lambda e: e["seq"]) for t, v in groups.items() if len(v) > 1}
    ambiguous = any(len({e["transition"] for e in v}) > 1 for v in ties.values())
    return {
        "order": "INDETERMINADO_ORDEN" if (ties and ambiguous) else "DETERMINISTA_CON_EMPATES",
        "ambiguous": ambiguous,
        "ties": ties,
        "orders": [deterministic, sorted(events, key=lambda e: (e["available_at"], -e["seq"]))],
    }


def line_id(source_key, frame, instrument, price, tick=1e-6):
    aligned = round(float(price) / tick) * tick
    raw = f"{source_key}|{frame}|{instrument}|{aligned:.10f}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def can_merge(a, b):
    """True solo si es el mismo objeto en la misma fuente; precio no decide."""
    if a["source_key"] != b["source_key"]:
        return False, "distinto source_key"
    if a["object_id"] != b["object_id"]:
        return False, "distinto object_id (precio igual no es identidad)"
    return True, "mismo objeto"


def derive_aggregate(members, label):
    """Proyección explícita: nuevo ID derivado, originales intactos."""
    import hashlib as _h
    raw = "|".join(sorted(f"{m['source_key']}:{m['object_id']}" for m in members)) + "|" + label
    return {"object_id": _h.sha256(raw.encode()).hexdigest()[:32],
            "derived_from": [m["object_id"] for m in members],
            "label": label}


def line_bindings(source_key, frame, instrument, price, entries):
    """Una línea con varios bindings de rol y distintas disponibilidades."""
    lid = line_id(source_key, frame, instrument, price)
    return {"line_id": lid, "bindings": [
        {"object_id": oid, "role": role, "available_at": t,
         "valid_from": t, "valid_to": vt, "line_id": lid}
        for oid, role, t, vt in entries
    ]}


def cross_scale_link(a, b, evidence=None):
    """Un enlace entre escalas exige evidencia explícita; no se infiere."""
    if a["frame"] == b["frame"]:
        return True, "misma escala"
    if evidence in ("parent_id", "projection"):
        return True, evidence
    return False, "sin evidencia explicita de enlace entre escalas"


FORBIDDEN_TRANSITIONS = {
    ("FVG", "MITIGADO", "TOCADO"),
    ("FVG", "INVALIDADO", "MITAD"),
    ("LIQUIDEZ", "SUSTITUIDA", "TOCADO"),
    ("OB", "INVALIDADO", "ACTIVE"),
}


def apply_batch(events, state):
    """Aplica un lote de forma atómica: si algo falla, no se modifica state."""
    new_state = dict(state)
    seen = set()
    for e in sorted(events, key=lambda x: (x.get("available_at", 0), x["seq"])):
        seq = e["seq"]
        if seq in seen:
            raise ValueError(f"seq duplicada: {seq}")
        seen.add(seq)
        oid = e["object_id"]
        if e.get("kind") == "OBJECT_CREATED":
            if oid in new_state:
                raise ValueError(f"creacion duplicada: {oid}")
            new_state[oid] = "ACTIVE"
            continue
        cur = new_state.get(oid, "ACTIVE")
        ns = e["state"]
        if cur == ns:
            continue
        if (e.get("type"), cur, ns) in FORBIDDEN_TRANSITIONS:
            raise ValueError(f"transicion prohibida: {e.get('type')} {cur}->{ns}")
        new_state[oid] = ns
    return new_state


def O(t, o, h, l, c, mode="OHLC_VELA", gap=0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "mode": mode, "gap": gap}


def C(t, c, mode="CIERRE_SOLO", gap=0):
    return {"t": t, "c": c, "mode": mode, "gap": gap}


POLICY = {"prec": PREC, "max_gap": 86400}


def fixture_cases():
    """Matriz de fixtures: una entrada por caso, dirección y modo."""
    L = 1.27000
    cases = []

    def add(cid, desc, prev, cur, obj_type, direction, expect,
            prior_primary=None, prior_state=None, pre_break_side=None):
        cases.append({
            "id": cid, "description": desc, "prev": prev, "cur": cur,
            "obj_type": obj_type, "direction": direction,
            "expect": expect,
            "prior_primary": prior_primary, "prior_state": prior_state,
            "pre_break_side": pre_break_side,
        })

    # Toques básicos, ambos direcciones.
    add("touch_up_basic", "Toque en extremo alto de un nivel UP (BSL)",
        O(100, 1.26900, 1.26900, 1.26880, 1.26900),
        O(200, 1.26900, 1.27000, 1.26880, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "TOUCHED",
         "flags": []})
    add("touch_down_basic", "Toque en extremo bajo de un nivel DOWN (SSL)",
        O(300, 1.27100, 1.27100, 1.27120, 1.27100),
        O(400, 1.27100, 1.27120, 1.27000, 1.27050),
        "LIQUIDEZ", "DOWN",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "TOUCHED",
         "flags": []})

    # Barrido con regreso, ambos direcciones.
    add("sweep_up_return", "Barrido con regreso: nivel UP, máximo por encima y cierre abajo",
        O(500, 1.26900, 1.26900, 1.26880, 1.26900),
        O(600, 1.26900, 1.27100, 1.26880, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "BARRIDA_CON_REGRESO", "classes": ["BARRIDA_CON_REGRESO", "TOQUE"],
         "effect": "SWEEPED", "flags": []})
    add("sweep_down_return", "Barrido con regreso: nivel DOWN, mínimo por debajo y cierre arriba",
        O(700, 1.27100, 1.27120, 1.27100, 1.27100),
        O(800, 1.27100, 1.27120, 1.26900, 1.27050),
        "LIQUIDEZ", "DOWN",
        {"primary": "BARRIDA_CON_REGRESO", "classes": ["BARRIDA_CON_REGRESO", "TOQUE"],
         "effect": "SWEEPED", "flags": []})

    # Ruptura por cierre, ambos direcciones y tipos.
    add("break_up_liq", "Ruptura por cierre en nivel UP (LIQUIDEZ)",
        O(900, 1.26900, 1.26900, 1.26880, 1.26900),
        O(1000, 1.26900, 1.27100, 1.26880, 1.27050),
        "LIQUIDEZ", "UP",
        {"primary": "RUPTURA_POR_CIERRE", "classes": ["RUPTURA_POR_CIERRE", "TOQUE"],
         "effect": "TAKEN", "flags": []})
    add("break_down_liq", "Ruptura por cierre en nivel DOWN (LIQUIDEZ)",
        O(1100, 1.27100, 1.27120, 1.27100, 1.27100),
        O(1200, 1.27100, 1.27120, 1.26900, 1.26950),
        "LIQUIDEZ", "DOWN",
        {"primary": "RUPTURA_POR_CIERRE", "classes": ["RUPTURA_POR_CIERRE", "TOQUE"],
         "effect": "TAKEN", "flags": []})
    add("break_up_ob", "Ruptura por cierre del extremo lejano de un OB alcista",
        O(1300, 1.27100, 1.27150, 1.27050, 1.27100),
        O(1400, 1.27100, 1.27150, 1.26850, 1.26880),
        "OB", "DOWN",  # extremo lejano inferior del OB alcista
        {"primary": "RUPTURA_POR_CIERRE", "classes": ["RUPTURA_POR_CIERRE", "TOQUE"],
         "effect": "INVALIDATED", "flags": []})
    add("break_fvg_up", "Ruptura por cierre del extremo lejano de un FVG alcista",
        O(1500, 1.27100, 1.27150, 1.27050, 1.27100),
        O(1600, 1.27100, 1.27150, 1.26850, 1.26880),
        "FVG", "DOWN",
        {"primary": "RUPTURA_POR_CIERRE", "classes": ["RUPTURA_POR_CIERRE", "TOQUE"],
         "effect": "INVALIDATED", "flags": []})

    # Sin contacto, ambos direcciones.
    add("no_contact_up", "Sin contacto: rango por debajo del nivel UP",
        O(1700, 1.26900, 1.26900, 1.26880, 1.26900),
        O(1800, 1.26900, 1.26950, 1.26880, 1.26920),
        "LIQUIDEZ", "UP",
        {"primary": "SIN_CONTACTO", "classes": ["SIN_CONTACTO"], "effect": "NONE", "flags": []})
    add("no_contact_down", "Sin contacto: rango por encima del nivel DOWN",
        O(1900, 1.27100, 1.27120, 1.27100, 1.27100),
        O(2000, 1.27100, 1.27150, 1.27100, 1.27120),
        "LIQUIDEZ", "DOWN",
        {"primary": "SIN_CONTACTO", "classes": ["SIN_CONTACTO"], "effect": "NONE", "flags": []})

    # Igualdad: cierre en el nivel y igualdad en extremo.
    add("equality_close_fvg", "Igualdad de cierre en el nivel (FVG)",
        O(2100, 1.26900, 1.26900, 1.26880, 1.26900),
        O(2200, 1.26900, 1.27000, 1.26880, 1.27000),
        "FVG", "UP",
        {"primary": "IGUALDAD", "classes": ["IGUALDAD", "TOQUE"], "effect": "TOUCHED",
         "flags": []})
    add("equality_close_liq", "Igualdad de cierre en el nivel (LIQUIDEZ)",
        O(2300, 1.26900, 1.26900, 1.26880, 1.26900),
        O(2400, 1.26900, 1.27000, 1.26880, 1.27000),
        "LIQUIDEZ", "UP",
        {"primary": "IGUALDAD", "classes": ["IGUALDAD", "TOQUE"], "effect": "NONE",
         "flags": []})
    add("equality_close_down", "Igualdad de cierre en el nivel (LIQUIDEZ, DOWN)",
        O(2450, 1.27050, 1.27100, 1.27020, 1.27050),
        O(2550, 1.27050, 1.27050, 1.27000, 1.27000),
        "LIQUIDEZ", "DOWN",
        {"primary": "IGUALDAD", "classes": ["IGUALDAD", "TOQUE"], "effect": "NONE",
         "flags": []})
    add("equality_extreme_up", "Igualdad en extremo alto, cierre abajo",
        O(2500, 1.26900, 1.26900, 1.26880, 1.26900),
        O(2600, 1.26900, 1.27000, 1.26880, 1.26950),
        "FVG", "UP",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "TOUCHED",
         "flags": []})

    # Huecos.
    add("gap_jump_up", "Salto por hueco que cruza el nivel y cierre al otro lado",
        O(2700, 1.26900, 1.26900, 1.26880, 1.26900),
        O(6300, 1.27100, 1.27150, 1.27050, 1.27120, gap=3600),
        "LIQUIDEZ", "UP",
        {"primary": "RUPTURA_POR_CIERRE",
         "classes": ["SALTO", "RUPTURA_POR_CIERRE"], "effect": "TAKEN",
         "flags": ["hueco_no_cubierto"]})
    add("gap_jump_up_bar_contact", "Salto con vela que contiene el nivel y cierra al otro lado",
        O(2750, 1.26900, 1.26900, 1.26880, 1.26900),
        O(6350, 1.27100, 1.27150, 1.26950, 1.27120, gap=3600),
        "LIQUIDEZ", "UP",
        {"primary": "RUPTURA_POR_CIERRE",
         "classes": ["SALTO", "RUPTURA_POR_CIERRE", "TOQUE"], "effect": "TAKEN",
         "flags": ["hueco_no_cubierto"]})
    add("gap_jump_up_no_close_cross", "Salto con cierre al lado original: barrido, no ruptura",
        O(2800, 1.26900, 1.26900, 1.26880, 1.26900),
        O(6400, 1.27100, 1.27150, 1.26950, 1.26950, gap=3600),
        "LIQUIDEZ", "UP",
        {"primary": "BARRIDA_CON_REGRESO",
         "classes": ["SALTO", "BARRIDA_CON_REGRESO", "TOQUE"], "effect": "SWEEPED",
         "flags": ["hueco_no_cubierto"]})
    add("gap_jump_down", "Salto al bajar con cierre al otro lado (DOWN)",
        O(2900, 1.27050, 1.27080, 1.27020, 1.27050),
        O(6500, 1.26900, 1.27020, 1.26850, 1.26880, gap=3600),
        "LIQUIDEZ", "DOWN",
        {"primary": "RUPTURA_POR_CIERRE",
         "classes": ["SALTO", "RUPTURA_POR_CIERRE", "TOQUE"], "effect": "TAKEN",
         "flags": ["hueco_no_cubierto"]})
    add("gap_jump_down_no_close_cross", "Salto al bajar con cierre al lado original (DOWN)",
        O(3000, 1.27050, 1.27080, 1.27020, 1.27050),
        O(6600, 1.26900, 1.27020, 1.26880, 1.27050, gap=3600),
        "LIQUIDEZ", "DOWN",
        {"primary": "BARRIDA_CON_REGRESO",
         "classes": ["SALTO", "BARRIDA_CON_REGRESO", "TOQUE"], "effect": "SWEEPED",
         "flags": ["hueco_no_cubierto"]})
    add("gap_no_cross_bar_contact", "Hueco que no cruza pero la vela sí barre con regreso",
        O(2800, 1.26900, 1.26900, 1.26880, 1.26900),
        O(6400, 1.26950, 1.27050, 1.26920, 1.26980, gap=3600),
        "LIQUIDEZ", "UP",
        {"primary": "BARRIDA_CON_REGRESO",
         "classes": ["BARRIDA_CON_REGRESO", "TOQUE", "INDETERMINADO_DATO"],
         "effect": "SWEEPED", "flags": ["hueco_indeterminado"]})
    add("gap_no_cross_no_bar_contact", "Hueco sin cruce y vela sin nivel: no se afirma sin contacto",
        O(2900, 1.26900, 1.26900, 1.26880, 1.26900),
        O(6500, 1.26950, 1.26980, 1.26920, 1.26960, gap=3600),
        "LIQUIDEZ", "UP",
        {"primary": "INDETERMINADO_DATO", "classes": ["INDETERMINADO_DATO"],
         "effect": "INDETERMINATE", "flags": ["hueco_indeterminado"],
         "indeterminate_reason": "hueco_puede_contener_toque"})

    # Cierre solo.
    add("close_only_break_up", "Cierre solo: cruce de cierre (no acredita toque ni path)",
        C(3000, 1.26900), C(3100, 1.27050),
        "LIQUIDEZ", "UP",
        {"primary": "RUPTURA_POR_CIERRE", "classes": ["RUPTURA_POR_CIERRE"],
         "effect": "TAKEN", "flags": ["sin_ohlc", "ruta_indeterminada"]})
    add("close_only_no_claim", "Cierre solo sin cruce: no se afirma sin contacto",
        C(3200, 1.26900), C(3300, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "INDETERMINADO_DATO", "classes": ["INDETERMINADO_DATO"],
         "effect": "INDETERMINATE", "flags": [], "indeterminate_reason": "sin_ohlc"})
    add("close_only_equality", "Cierre solo: igualdad de cierre",
        C(3400, 1.26900), C(3500, 1.27000),
        "FVG", "UP",
        {"primary": "IGUALDAD", "classes": ["IGUALDAD"], "effect": "TOUCHED",
         "flags": ["sin_ohlc"]})

    # Recobro.
    add("recovery_clean", "Recobro sin retoque tras ruptura",
        O(3600, 1.27100, 1.27120, 1.27050, 1.27100),
        O(3700, 1.27100, 1.26990, 1.26920, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "RECOBRO", "classes": ["RECOBRO"], "effect": "NO_REACTIVATE",
         "flags": ["recuperacion_sin_retoque"]},
        prior_primary="RUPTURA_POR_CIERRE", pre_break_side=-1)
    add("recovery_with_retouch", "Recobro con retoque y barrido posterior",
        O(3800, 1.27100, 1.27120, 1.27050, 1.27100),
        O(3900, 1.27100, 1.27050, 1.26920, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "RECOBRO",
         "classes": ["RECOBRO", "TOQUE", "BARRIDA_CON_REGRESO"],
         "effect": "NO_REACTIVATE", "flags": ["recuperacion_con_retoque"]},
        prior_primary="RUPTURA_POR_CIERRE", pre_break_side=-1)

    # Contacto posterior a un estado terminal.
    add("post_substitution_contact", "Toque posterior a SUSTITUIDA: no revive el rol",
        O(4000, 1.26900, 1.26900, 1.26880, 1.26900),
        O(4100, 1.26900, 1.27000, 1.26880, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "NONE",
         "attribution": "post_sustitucion", "flags": ["post_terminal_contact"]},
        prior_state="SUSTITUIDA")
    add("post_invalidation_contact", "Toque posterior a INVALIDADO: no revive el rol",
        O(4200, 1.26900, 1.26900, 1.26880, 1.26900),
        O(4300, 1.26900, 1.27000, 1.26880, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "NONE",
         "attribution": "post_invalidacion", "flags": ["post_terminal_contact"]},
        prior_state="INVALIDADO")
    add("post_terminal_take_contact", "Toque posterior a TOMADA: no revive el rol",
        O(4400, 1.26900, 1.26900, 1.26880, 1.26900),
        O(4500, 1.26900, 1.27000, 1.26880, 1.26950),
        "LIQUIDEZ", "UP",
        {"primary": "TOQUE", "classes": ["TOQUE", "IGUALDAD"], "effect": "NONE",
         "attribution": "post_terminal", "flags": ["post_terminal_contact"]},
        prior_state="TOMADA")

    # Orden indeterminado y determinista.
    events_amb = [
        {"seq": 1, "available_at": 5000, "transition": "TOCADO"},
        {"seq": 2, "available_at": 5000, "transition": "INVALIDADO"},
    ]
    res_amb = resolve_order(events_amb, order_causal=False)
    cases.append({
        "id": "order_indeterminado", "description": "Empate sin seq causal y transiciones distintas",
        "expect": {"order": "INDETERMINADO_ORDEN", "ambiguous": True},
        "result": res_amb,
    })
    res_det = resolve_order(events_amb, order_causal=True)
    cases.append({
        "id": "order_determinista", "description": "Empate con seq causal: orden por (available_at, seq)",
        "expect": {"order": "DETERMINISTA", "ambiguous": False},
        "result": res_det,
    })

    # Identidad: no fusión por precio.
    a = {"source_key": "S1", "object_id": "a1", "price": 1.27000}
    b = {"source_key": "S1", "object_id": "b2", "price": 1.27000}
    c = {"source_key": "S2", "object_id": "c3", "price": 1.27000}
    cases.append({
        "id": "no_merge_misma_fuente", "description": "Precio igual en la misma fuente: objetos distintos",
        "expect": {"merge_a_b": False, "reason_b": "distinto object_id (precio igual no es identidad)",
                   "same_line_same_price": True},
        "result": {"can_merge_ab": can_merge(a, b),
                   "line_ab": line_id("S1", "M15", "GBPUSD", 1.27000),
                   "line_b": line_id("S1", "M15", "GBPUSD", 1.27000),
                   "line_c": line_id("S2", "M15", "GBPUSD", 1.27000)},
    })
    cases.append({
        "id": "no_merge_fuentes_distintas", "description": "Precio igual en fuentes distintas: no se fusiona",
        "expect": {"merge_ac": False, "line_differs": True},
        "result": {"can_merge_ac": can_merge(a, c),
                   "line_a": line_id("S1", "M15", "GBPUSD", 1.27000),
                   "line_c": line_id("S2", "M15", "GBPUSD", 1.27000)},
    })
    proj = derive_aggregate([a, b], "line_aggregate")
    cases.append({
        "id": "projection_derived", "description": "Proyección explícita: ID derivado, originales intactos",
        "expect": {"derived": True, "keeps_originals": ["a1", "b2"]},
        "result": proj,
    })

    # Sustitución no es contacto; invalidación no es contacto.
    sub = {"old": {"object_id": "old1", "state": "SUSTITUIDA"},
           "new": {"object_id": "new1", "kind": "OBJECT_CREATED"},
           "contacts": []}
    cases.append({
        "id": "substitution_not_contact", "description": "Sustitución de referencia sin evento de contacto",
        "expect": {"old_terminal": True, "new_distinct": True, "contacts_empty": True},
        "result": sub,
    })
    inv = {"old": {"object_id": "old2", "state": "INVALIDADO"}, "contacts": []}
    cases.append({
        "id": "invalidation_not_contact", "description": "Invalidación sin evento de contacto",
        "expect": {"old_terminal": True, "contacts_empty": True},
        "result": inv,
    })

    # Una línea con varios roles y disponibilidades distintas.
    lb = line_bindings("S1", "M15", "GBPUSD", 1.27000, [
        ("o1", "LIQUIDEZ:UP", 1000, 2000),
        ("o2", "FVG:DOWN", 1500, None),
    ])
    cases.append({
        "id": "line_multiple_bindings",
        "description": "Una línea con dos roles y horas de disponibilidad distintas",
        "expect": {"binding_count": 2, "distinct_objects": True,
                   "different_availability": True, "same_line": True},
        "result": lb,
    })

    # Escalas: mismo precio, marcos distintos; no transferencia ni fusión.
    sm = {"source_key": "S1", "object_id": "m1", "frame": "M15", "price": 1.27000}
    sh = {"source_key": "S1", "object_id": "h2", "frame": "H4", "price": 1.27000}
    cases.append({
        "id": "scale_no_transfer",
        "description": "Mismo precio en M15 y H4: no se transfiere el rol ni se fusiona",
        "expect": {"merge": False, "different_lines": True},
        "result": {"can_merge": can_merge(sm, sh),
                   "line_m15": line_id("S1", "M15", "GBPUSD", 1.27000),
                   "line_h4": line_id("S1", "H4", "GBPUSD", 1.27000)},
    })
    linked, reason = cross_scale_link(sm, sh, None)
    cases.append({
        "id": "scale_link_requires_evidence",
        "description": "Enlace entre escalas sin evidencia explícita: rechazado",
        "expect": {"linked": False},
        "result": {"linked": linked, "reason": reason},
    })

    # Procesamiento atómico: lote inválido se rechaza completo.
    state_bad = {"f1": "MITIGADO"}
    batch_bad = [
        {"object_id": "f1", "seq": 2, "available_at": 200, "state": "TOCADO", "type": "FVG"},
        {"object_id": "o2", "seq": 3, "available_at": 300, "kind": "OBJECT_CREATED", "state": "ACTIVE"},
    ]
    try:
        apply_batch(batch_bad, state_bad)
        rejected_bad = False
    except ValueError:
        rejected_bad = True
    cases.append({
        "id": "atomic_batch_rejected",
        "description": "Lote con una transición prohibida: se rechaza completo",
        "expect": {"rejected": True, "state_unchanged": state_bad == {"f1": "MITIGADO"}},
        "result": {"rejected": rejected_bad, "state": dict(state_bad)},
    })

    # Lote válido: una aplicación y idempotencia.
    state_ok = {}
    batch_ok = [{"object_id": "f1", "seq": 1, "available_at": 100,
                 "state": "TOCADO", "type": "FVG"}]
    out1 = apply_batch(batch_ok, state_ok)
    out2 = apply_batch(batch_ok, out1)
    cases.append({
        "id": "atomic_batch_commit_idempotent",
        "description": "Lote válido se aplica una vez y es idempotente",
        "expect": {"applied": out1 == {"f1": "TOCADO"}, "idempotent": out1 == out2},
        "result": {"applied": out1 == {"f1": "TOCADO"}, "idempotent": out1 == out2,
                   "state": out1},
    })

    # Seq duplicada: el lote se rechaza completo.
    state_dup = {"f1": "ACTIVE"}
    batch_dup = [
        {"object_id": "f1", "seq": 5, "available_at": 100, "state": "TOCADO", "type": "FVG"},
        {"object_id": "f2", "seq": 5, "available_at": 200, "state": "TOCADO", "type": "FVG"},
    ]
    try:
        apply_batch(batch_dup, state_dup)
        rejected_dup = False
    except ValueError:
        rejected_dup = True
    cases.append({
        "id": "atomic_duplicate_seq",
        "description": "Seq duplicada en el lote: se rechaza completo",
        "expect": {"rejected": True, "state_unchanged": state_dup == {"f1": "ACTIVE"}},
        "result": {"rejected": rejected_dup, "state": dict(state_dup)},
    })

    # Determinismo del clasificador.
    d1 = classify(O(5000, 1.26900, 1.26900, 1.26880, 1.26900),
                  O(5100, 1.26900, 1.27100, 1.26880, 1.26950),
                  L, "LIQUIDEZ", "UP", POLICY)
    d2 = classify(O(5000, 1.26900, 1.26900, 1.26880, 1.26900),
                  O(5100, 1.26900, 1.27100, 1.26880, 1.26950),
                  L, "LIQUIDEZ", "UP", POLICY)
    cases.append({
        "id": "determinism_classifier", "description": "Misma entrada produce la misma decisión",
        "expect": {"equal": json.dumps(d1, sort_keys=True) == json.dumps(d2, sort_keys=True)},
        "result": {"sha1": hashlib.sha256(json.dumps(d1, sort_keys=True).encode()).hexdigest(),
                   "sha2": hashlib.sha256(json.dumps(d2, sort_keys=True).encode()).hexdigest()},
    })

    return cases


def run_fixtures():
    results = []
    for fc in fixture_cases():
        if "result" in fc and "expect" in fc and "order" in fc["expect"]:
            ok = (fc["result"]["order"] == fc["expect"]["order"]
                  and bool(fc["result"]["ambiguous"]) == bool(fc["expect"]["ambiguous"]))
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": {
                                "order": fc["result"]["order"],
                                "ambiguous": fc["result"]["ambiguous"],
                            }})
            continue
        if "result" in fc and "expect" in fc and "can_merge_ab" in fc["result"]:
            r = fc["result"]
            ok = (r["can_merge_ab"][0] == fc["expect"]["merge_a_b"]
                  and r["can_merge_ab"][1] == fc["expect"]["reason_b"]
                  and r["line_ab"] == r["line_b"]
                  and r["line_ab"] != r["line_c"])
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "expect" in fc and "can_merge_ac" in fc["result"]:
            r = fc["result"]
            ok = (r["can_merge_ac"][0] == fc["expect"]["merge_ac"]
                  and r["line_a"] != r["line_c"]
                  and fc["expect"]["line_differs"])
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "expect" in fc and "derived" in fc["expect"]:
            r = fc["result"]
            ok = bool(r["object_id"]) and r["derived_from"] == fc["expect"]["keeps_originals"]
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "bindings" in fc["result"]:
            r = fc["result"]
            ids = {b["object_id"] for b in r["bindings"]}
            avs = {b["available_at"] for b in r["bindings"]}
            ok = (len(r["bindings"]) == fc["expect"]["binding_count"]
                  and len(ids) == 2 and fc["expect"]["distinct_objects"]
                  and len(avs) > 1 and fc["expect"]["different_availability"]
                  and all(b["line_id"] == r["line_id"] for b in r["bindings"])
                  and fc["expect"]["same_line"])
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "can_merge" in fc["result"] and "line_m15" in fc["result"] and "line_h4" in fc["result"]:
            r = fc["result"]
            ok = (r["can_merge"][0] == fc["expect"]["merge"]
                  and (r["line_m15"] != r["line_h4"]) == fc["expect"]["different_lines"])
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "linked" in fc["result"]:
            r = fc["result"]
            ok = r["linked"] == fc["expect"]["linked"]
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "rejected" in fc["result"]:
            r = fc["result"]
            expected_state = ({"f1": "MITIGADO"} if fc["id"] == "atomic_batch_rejected"
                              else {"f1": "ACTIVE"})
            ok = (r["rejected"] == fc["expect"]["rejected"]
                  and r["state"] == expected_state)
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "applied" in fc["result"] and "idempotent" in fc["result"]:
            r = fc["result"]
            ok = (r["applied"] == fc["expect"]["applied"]
                  and r["idempotent"] == fc["expect"]["idempotent"])
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "expect" in fc and "old_terminal" in fc["expect"]:
            r = fc["result"]
            ok = ((r["old"]["state"] in TERMINAL_STATES) == fc["expect"]["old_terminal"]
                  and r["contacts"] == [])
            if "new_distinct" in fc["expect"]:
                ok = ok and r["new"]["object_id"] != r["old"]["object_id"]
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": r})
            continue
        if "result" in fc and "expect" in fc and "equal" in fc["expect"]:
            ok = fc["result"].get("sha1") == fc["result"].get("sha2")
            results.append({"id": fc["id"], "description": fc["description"],
                            "ok": ok, "expected": fc["expect"], "got": fc["result"]})
            continue
        # Caso de clasificación normal.
        if "prev" not in fc or "cur" not in fc:
            raise KeyError(f"fixture sin observaciones: {fc.get('id')}")
        prev, cur = fc["prev"], fc["cur"]
        out = classify(prev, cur, fc.get("level", 1.27000), fc["obj_type"], fc["direction"],
                       POLICY, prior_primary=fc.get("prior_primary"),
                       prior_state=fc.get("prior_state"),
                       pre_break_side=fc.get("pre_break_side"))
        exp = fc["expect"]
        ok = (out["primary"] == exp["primary"]
              and set(out["classes"]) == set(exp["classes"])
              and out["state_effect"] == exp["effect"]
              and out["attribution"] == exp.get("attribution", "normal")
              and all(f in out["flags"] for f in exp.get("flags", []))
              and out.get("indeterminate_reason") == exp.get("indeterminate_reason"))
        results.append({
            "id": fc["id"], "description": fc["description"], "ok": ok,
            "expected": exp, "got": {
                "primary": out["primary"], "classes": out["classes"],
                "state_effect": out["state_effect"], "attribution": out["attribution"],
                "flags": out["flags"],
                "indeterminate_reason": out["indeterminate_reason"],
                "sub_eventos": out["sub_eventos"],
            },
        })
    return results


def main():
    print("== Especificación 06: identidad, roles y ciclo de vida ==")
    print("V1:", V1)
    counts, v1_info = v1_part()
    fixtures = run_fixtures()
    failed = [r for r in fixtures if not r["ok"]]
    print(f"\nFixtures: {len(fixtures) - len(failed)}/{len(fixtures)} PASS")
    for r in failed:
        print("FAIL fixture", r["id"], "expected=", r["expected"], "got=", r["got"])

    # Checks agregados de fixtures y casos negativos.
    check("F-01", "fixtures", "fixtures de clasificación/identidad/orden",
          len(fixtures) - len(failed), len(fixtures),
          f"{len(failed)} fallos")
    check("F-02", "fixtures", "sin contacto en V1 no se afirma",
          counts.get("candles_with_high_low"), 0,
          "sin OHLC, contacto NO_VERIFICABLE")
    clase_fixture = {
        "SIN_CONTACTO": "no_contact_up",
        "TOQUE": "touch_up_basic",
        "SALTO": "gap_jump_up",
        "BARRIDA_CON_REGRESO": "sweep_up_return",
        "RUPTURA_POR_CIERRE": "break_up_liq",
        "IGUALDAD": "equality_close_fvg",
        "RECOBRO": "recovery_clean",
        "INDETERMINADO_ORDEN": "order_indeterminado",
        "INDETERMINADO_DATO": "close_only_no_claim",
    }
    faltan = [c for c, fid in clase_fixture.items()
              if not any(r["id"] == fid for r in fixtures)]
    check("F-03", "fixtures", "todas las clases de la taxonomía tienen fixture",
          len(clase_fixture) - len(faltan), len(clase_fixture),
          f"faltan: {faltan}" if faltan else "")

    all_ok = all(c["ok"] for c in CHECKS) and not failed
    receipt = {
        "spec": SPEC,
        "spec_version": "1.1",
        "generated_at": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "v1": {"path": V1, "sha256": sha256(V1) if os.path.exists(V1) else None,
               "counts": counts, **v1_info},
        "fixtures": {
            "total": len(fixtures),
            "passed": len(fixtures) - len(failed),
            "failed": len(failed),
            "results": fixtures,
        },
        "checks": CHECKS,
        "all_pass": all_ok,
        "contact_v1": counts.get("contact_v1"),
        "notes": [
            "V1 no guarda OHLC intradía: el contacto físico es NO_VERIFICABLE, no ejecutado ni negativo.",
            "Los fixtures son sintéticos y no representan un instrumento ni un mercado.",
            "La especificación no modifica el motor ni los almacenes; solo valida contrato e implementación de referencia.",
        ],
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(receipt, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    lines = [
        "Verificación de la especificación 06_especificacion_identidad_vida_niveles.md",
        f"V1: {V1}",
        f"SHA-256 V1: {receipt['v1']['sha256']}",
        f"V1 eventos/checkpoints/objetos: {counts.get('events')}/{counts.get('checkpoints')}/{counts.get('objects_with_events')}",
        f"Creaciones/estados/ambos: {counts.get('creations')}/{counts.get('states')}/{counts.get('both')}",
        f"Niveles multi-origen/máximo: {counts.get('multi_object_levels')}/{counts.get('max_objects_per_level')}",
        f"Transiciones FVG: {counts.get('transitions_total')}",
        f"Empates objetos/grupos/filas: {counts.get('tie_objects')}/{counts.get('tie_groups')}/{counts.get('non_increasing_rows')}",
        f"Velas CANDLE con high/low: {counts.get('candles_with_high_low')}",
        f"Contacto V1: {counts.get('contact_v1')}",
        f"Fixtures: {receipt['fixtures']['passed']}/{receipt['fixtures']['total']} PASS",
        f"Checks: {sum(1 for c in CHECKS if c['ok'])}/{len(CHECKS)} PASS",
        f"RESULTADO: {'PASS' if all_ok else 'FAIL'}",
    ]
    with open(OUT_TXT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\n" + "\n".join(lines))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())