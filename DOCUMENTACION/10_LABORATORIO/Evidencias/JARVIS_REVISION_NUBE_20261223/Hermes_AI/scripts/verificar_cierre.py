#!/usr/bin/env python3
"""Verificación independiente de cierre (sin construir regla nueva).
Recalcula los recuentos de la entrega desde los almacenes en modo lectura
y falla si alguno no coincide con lo declarado en 01/02."""
import hashlib, json, os, sqlite3, sys

LOCAL = r"C:\Users\USUARIO\Desktop\ICT 4.0\10_LABORATORIO\Backtesting\Local"
V1 = os.path.join(LOCAL, "Memoria", "GBPUSD-a201dd998537.sqlite3")
V2 = os.path.join(LOCAL, "Piloto_EURUSD", "Bias_D1", "Autoridad_H4_Cinco_Pares_20261219",
                  "GBPUSD", "MSG_V2_AUTORIDAD_H4.sqlite3")
RECEIPT = r"C:\Users\USUARIO\Desktop\ICT 4.0\10_LABORATORIO\Backtesting\Local\Auditoria_A_20261222\contraste_local_testigo_v1.json"

checks = []
def check(name, got, want):
    ok = got == want
    checks.append((name, got, want, ok))
    print(("PASS " if ok else "FAIL ") + f"{name}: got={got!r} want={want!r}")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

# --- hashes / recepción ---
check("sha256 V1 == recibo", sha256(V1), json.load(open(RECEIPT))["sha256"])

con = sqlite3.connect(f"file:{V1}?mode=ro", uri=True)
cur = con.cursor()
check("V1 eventos", cur.execute("select count(*) from events").fetchone()[0], 296315)
check("V1 checkpoints", cur.execute("select count(*) from checkpoints").fetchone()[0], 145)
check("V1 eventos con padre", cur.execute(
    "select count(*) from events where json_extract(body,'$.parent_id') is not null "
    "and json_extract(body,'$.parent_id')<>''").fetchone()[0], 36411)

# resolución y marco del padre
obj = {}
for oid, fr in cur.execute("select object_id, frame from events where object_id is not null and object_id<>'' group by object_id"):
    obj.setdefault(oid, fr)
total = unresolved = cross = 0
for fr, pid in cur.execute("select frame, json_extract(body,'$.parent_id') from events "
                          "where json_extract(body,'$.parent_id') is not null "
                          "and json_extract(body,'$.parent_id')<>''"):
    total += 1
    if pid not in obj:
        unresolved += 1
    elif obj[pid] != fr:
        cross += 1
check("parented total", total, 36411)
check("parentes no resueltos", unresolved, 0)
check("enlaces entre marcos", cross, 0)

check("SUSTITUIDA", cur.execute("select count(*) from events where kind='OBJECT_STATE' "
      "and json_extract(body,'$.payload.state')='SUSTITUIDA'").fetchone()[0], 11945)
check("objetos con >1 evento", cur.execute("select count(*) from (select object_id,count(*) c from events "
      "where object_id is not null group by object_id having c>1)").fetchone()[0], 51385)
check("LIQUIDEZ creados", cur.execute("select count(*) from events where kind='OBJECT_CREATED' "
      "and json_extract(body,'$.payload.type')='LIQUIDEZ'").fetchone()[0], 24770)
check("FVG creados", cur.execute("select count(*) from events where kind='OBJECT_CREATED' "
      "and json_extract(body,'$.payload.type')='FVG'").fetchone()[0], 20374)
check("OB creados", cur.execute("select count(*) from events where kind='OBJECT_CREATED' "
      "and json_extract(body,'$.payload.type')='OB'").fetchone()[0], 2675)

# testigo
OID = "ec3cdaacfddaeb8e48ab1d6c36669cbc"
seqs = [r[0] for r in cur.execute("select seq from events where body like ? order by seq", ("%" + OID + "%",))]
check("eventos del testigo", seqs, [3610, 3972])
check("sin eventos posteriores a la sustitución",
      cur.execute("select count(*) from events where body like ? and seq>3972", ("%" + OID + "%",)).fetchone()[0], 0)
check("creación en seq 3610", tuple(round(x, 6) if isinstance(x, float) else x for x in cur.execute(
    "select frame,kind,json_extract(body,'$.payload.level'),json_extract(body,'$.payload.side') "
    "from events where seq=3610").fetchone()),
    ("H1", "OBJECT_CREATED", 1.27598, "BSL"))
check("sustitución en seq 3972", cur.execute(
    "select json_extract(body,'$.payload.state') from events where seq=3972").fetchone()[0], "SUSTITUIDA")
candles = cur.execute("select count(*) from events where frame='M15' and kind='CANDLE' "
      "and available between 1704473400 and 1704478200").fetchone()[0]
check("velas M15 del barrido", candles, 5)
h1 = cur.execute("select json_extract(body,'$.payload.close') from events where seq=4790").fetchone()[0]
check("vela H1 seq 4790 cierre", round(h1, 5), 1.27519)

# niveles multi-origen (precio redondeado 6 decimales)
levels = {}
for oid, lvl in cur.execute("select object_id, json_extract(body,'$.payload.level') from events "
                           "where kind='OBJECT_CREATED' and json_extract(body,'$.payload.level') is not null "
                           "group by object_id"):
    levels.setdefault(round(float(lvl), 6), set()).add(oid)
check("precios con >1 objeto", sum(1 for v in levels.values() if len(v) > 1), 6199)

# --- controles de datos B3 (disponibilidad), B4 (estados) y B5 (orden) ---
# No ejecutan el motor: recuentos y orden sobre eventos existentes.
check("B3 creaciones totales", cur.execute(
    "select count(*) from events where kind='OBJECT_CREATED'").fetchone()[0], 47819)
check("B3 creaciones sin retraso", cur.execute("""
    select count(*) from events
    where kind='OBJECT_CREATED'
      and available <= json_extract(body,'$.origin_time')""").fetchone()[0], 0)
for frame, role, want in [
    ("M15", "LIQUIDEZ", 18759), ("H4", "LIQUIDEZ", 1112),
    ("H1", "LIQUIDEZ", 4852), ("D1", "LIQUIDEZ", 47),
]:
    check(f"B3 creaciones {frame} {role}", cur.execute("""
        select count(*) from events
        where kind='OBJECT_CREATED' and frame=?
          and json_extract(body,'$.payload.type')=?
    """, (frame, role)).fetchone()[0], want)
check("B4 estados totales", cur.execute(
    "select count(*) from events where kind='OBJECT_STATE'").fetchone()[0], 107985)
check("B4 objetos con estado", cur.execute(
    "select count(distinct object_id) from events where kind='OBJECT_STATE' and object_id is not null"
).fetchone()[0], 47675)
check("B4 estados sin creación", cur.execute("""
    select count(distinct s.object_id) from events s
    left join events c on c.object_id=s.object_id and c.kind='OBJECT_CREATED'
    where s.kind='OBJECT_STATE' and s.object_id is not null and c.object_id is null
""").fetchone()[0], 0)
check("B4 objetos multi-estado", cur.execute("""
    select count(*) from (
      select object_id from events where kind='OBJECT_STATE' and object_id is not null
      group by object_id having count(*)>1
    )""").fetchone()[0], 20172)
check("B4 estado INVALIDADO", cur.execute("""
    select count(*) from events where kind='OBJECT_STATE'
      and json_extract(body,'$.payload.state')='INVALIDADO'
""").fetchone()[0], 22758)
check("B4 estado SUSTITUIDA", cur.execute("""
    select count(*) from events where kind='OBJECT_STATE'
      and json_extract(body,'$.payload.state')='SUSTITUIDA'
""").fetchone()[0], 11945)
check("B5 objetos con empates de disponibilidad", cur.execute("""
    select count(distinct object_id) from (
      select object_id, available from events
      where kind='OBJECT_STATE' and object_id is not null
      group by object_id, available having count(*)>1
    )""").fetchone()[0], 18619)
check("B5 grupos de empate", cur.execute("""
    select count(*) from (
      select object_id, available, count(*) c from events
      where kind='OBJECT_STATE' and object_id is not null
      group by object_id, available having c>1
    )""").fetchone()[0], 20179)
check("B5 filas no estrictamente crecientes", cur.execute("""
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
""").fetchone()[0], 37499)
con.close()

# --- V2 ---
con2 = sqlite3.connect(f"file:{V2}?mode=ro", uri=True)
cur2 = con2.cursor()
check("V2 frames", cur2.execute("select count(*) from frames").fetchone()[0], 12448)
nodos = enlaces = prot = auth = 0
for (payload,) in cur2.execute("select payload from frames"):
    d = json.loads(payload)
    if "nodos" in d: nodos += 1
    if "enlaces" in d: enlaces += 1
    db = d.get("dashboard") or {}
    if db.get("Protector interno H4") or db.get("Protector externo H4"): prot += 1
    if db.get("Autoridad interna") not in (None, "Indeterminada"): auth += 1
check("V2 filas con nodos", nodos, 0)
check("V2 filas con enlaces", enlaces, 0)
check("V2 con protector", prot, 12448)
check("V2 con autoridad", auth, 12380)
con2.close()

failed = [c for c in checks if not c[3]]
print(f"\n{len(checks)-len(failed)}/{len(checks)} verificaciones PASS")
sys.exit(1 if failed else 0)