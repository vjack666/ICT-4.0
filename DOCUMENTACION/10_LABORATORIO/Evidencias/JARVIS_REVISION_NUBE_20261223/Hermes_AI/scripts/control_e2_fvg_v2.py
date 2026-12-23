#!/usr/bin/env python3
"""E2 — Primera visita de zonas FVG H4 de GBPUSD con OHLC M15.

Lee la proyeccion V2 GBPUSD H4 (modo ro), deduplica las variantes A/B/C/D a
594 zonas unicas, clasifica con E1 (sin Fibonacci para hallar extremos) y, con
el OHLCV M15 autorizado 2024-2025, registra la primera visita y el desenlace en
hasta cuatro cierres M15 consecutivos. Empareja DENTRO frente a FUERA con las
tolerancias del diseno y aplica McNemar exacto por sentido y periodo.

El diseno esta sellado en recibos/e2_diseno_preregistrado.md y su hash en
recibos/e2_diseno_sello.json. Este script no escribe en los almacenes.

Uso:
    python3 scripts/control_e2_fvg_v2.py prereg
    python3 scripts/control_e2_fvg_v2.py run
"""
import collections
import datetime as dt
import hashlib
import io
import json
import os
import sqlite3
import sys
import zipfile
import csv
from bisect import bisect_right

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V2 = os.path.abspath(
    os.path.join(
        BASE,
        "..",
        "..",
        "Piloto_EURUSD",
        "Bias_D1",
        "Autoridad_H4_Cinco_Pares_20261219",
        "GBPUSD",
        "MSG_V2_AUTORIDAD_H4.sqlite3",
    )
)
OHLCV_ZIP = os.path.abspath(
    os.path.join(BASE, "..", "..", "Auditoria_OHLCV",
                 "ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip")
)
DISENO_MD = os.path.join(BASE, "recibos", "e2_diseno_preregistrado_v3.md")
SELLO = os.path.join(BASE, "recibos", "e2_diseno_sello_v3.json")
OUT_JSON = os.path.join(BASE, "recibos", "e2_resultados.json")
OUT_TXT = os.path.join(BASE, "recibos", "e2_resultados.txt")
OUT_JSONL = os.path.join(BASE, "recibos", "e2_episodios.jsonl")
OUT_PAIRS = os.path.join(BASE, "recibos", "e2_parejas.jsonl")

DISENO_ID = "E2-V2-M15-20261222-v3"
PIP = 0.0001
LOW_BAND, HIGH_BAND = 0.61, 1.00
TOL_DIST_PIPS = 1.0
TOL_REL = 0.10
GAP_MAX_S = 1200  # 20 minutos
START_OPEN = 1704067200        # 2024-01-01T00:00:00Z
END_OPEN_EXCL = 1767225600     # 2026-01-01T00:00:00Z (excluido)
T_DESIGN_0 = 1735689600        # 2025-01-01T00:00:00Z
T_DESIGN_1 = 1746758399        # 2025-05-09T23:59:59Z
T_REPLICA_0 = 1746758400       # 2025-05-10T00:00:00Z
T_REPLICA_1 = 1767225599       # 2025-12-31T23:59:59Z
N_MIN_SENSE_PERIOD = 193       # potencia 103 / precision 193


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ts(epoch):
    return dt.datetime.fromtimestamp(int(epoch), dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(text):
    try:
        return json.loads(text)
    except Exception:
        return {}


def coord(p, origin, final):
    if origin == final:
        return None
    return (p - final) / (origin - final)


def classify(c1, c2):
    if c1 is None or c2 is None:
        return "INDEFINIDO"
    vals = sorted([c1, c2])
    if vals[0] == vals[1]:
        return "BORDE_CERO"
    if vals[0] >= LOW_BAND - 1e-12 and vals[1] <= HIGH_BAND + 1e-12:
        return "DENTRO"
    if vals[0] <= HIGH_BAND + 1e-12 and vals[1] >= LOW_BAND - 1e-12:
        return "SOLAPADA"
    return "FUERA"


def load_v2_zones():
    con = sqlite3.connect(f"file:{V2}?mode=ro", uri=True)
    rows = con.execute("SELECT method, cut, payload FROM frames ORDER BY cut").fetchall()
    con.close()
    nodes, edges = [], []
    for method, cut, payload in rows:
        d = load_json(payload)
        delta = d.get("delta") or {}
        for n in delta.get("nodes") or []:
            n = dict(n)
            n["_method"] = method
            n["_cut"] = int(cut)
            nodes.append(n)
        for e in delta.get("edges") or []:
            e = dict(e)
            e["_method"] = method
            e["_cut"] = int(cut)
            edges.append(e)

    from_rel = collections.defaultdict(list)
    for e in edges:
        r = e.get("relation") or e.get("type")
        from_rel[e.get("from")].append(e)

    def targets(nid, relation):
        return [e for e in from_rel.get(nid, [])
                if (e.get("relation") or e.get("type")) == relation]

    def candle_for(nid):
        for n in nodes:
            if n["id"] == nid and n.get("kind") == "CANDLE":
                return n
        return None

    fvg = [n for n in nodes if n.get("kind") == "H4_FVG"]
    by_obj = collections.defaultdict(list)
    for n in fvg:
        by_obj[n.get("object_id")].append(n)

    variants = []
    for oid, xs in by_obj.items():
        n = min(xs, key=lambda x: x["_cut"])
        for cand in sorted(xs, key=lambda x: x["_cut"]):
            if targets(cand["id"], "h4_zone_first") and targets(cand["id"], "h4_zone_middle"):
                n = cand
                break
        fe = targets(n["id"], "h4_zone_first")
        me = targets(n["id"], "h4_zone_middle")
        ze = targets(n["id"], "h4_zone_candle")
        fid = fe[0]["to"] if fe else None
        mid = me[0]["to"] if me else None
        zid = ze[0]["to"] if ze else None
        fc, mc, zc = candle_for(fid), candle_for(mid), candle_for(zid)
        origin = final = None
        if fc and zc:
            if n["payload"]["direction"] == "BEARISH":
                origin = fc["payload"]["high"]
                final = zc["payload"]["low"]
            elif n["payload"]["direction"] == "BULLISH":
                origin = fc["payload"]["low"]
                final = zc["payload"]["high"]
        c1 = coord(n["payload"]["high"], origin, final) if origin is not None and final is not None else None
        c2 = coord(n["payload"]["low"], origin, final) if origin is not None and final is not None else None
        variants.append({
            "object_id": oid,
            "node_id": n["id"],
            "method": n["_method"],
            "cut": n["_cut"],
            "birth_at": int(n["payload"]["birth_at"]),
            "direction": n["payload"]["direction"],
            "high": float(n["payload"]["high"]),
            "low": float(n["payload"]["low"]),
            "first_id": fid,
            "middle_id": mid,
            "zone_id": zid,
            "first_candle": fc,
            "middle_candle": mc,
            "zone_candle": zc,
            "coord_high": c1,
            "coord_low": c2,
            "clase": classify(c1, c2),
            "amplitude": abs(float(n["payload"]["high"]) - float(n["payload"]["low"])),
        })

    # deduplicacion por geometria/hora/direccion; los cuatro metodos deben coincidir
    groups = collections.defaultdict(list)
    for z in variants:
        key = (z["direction"], round(z["high"], 6), round(z["low"], 6), z["birth_at"])
        groups[key].append(z)
    unique = []
    inconsistency = []
    for key, xs in groups.items():
        classes = {x["clase"] for x in xs}
        methods = {x["method"] for x in xs}
        if len(xs) != 4 or len(classes) != 1 or len(methods) != 4:
            inconsistency.append({"key": key, "n": len(xs), "classes": sorted(classes),
                                  "methods": sorted(methods)})
        canonical = min(xs, key=lambda x: (x["method"], x["cut"]))
        canonical["metodos"] = sorted(methods)
        canonical["varios_metodos"] = len(xs)
        unique.append(canonical)
    unique.sort(key=lambda z: (z["birth_at"], z["direction"], z["low"], z["high"]))
    return variants, unique, inconsistency


def load_m15():
    with zipfile.ZipFile(OHLCV_ZIP) as z:
        raw = z.read("CSV/GBPUSD/M15_OHLCV.csv")
    rows = []
    for x in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig")):
        e = int(x["open_broker_epoch"])
        if START_OPEN <= e < END_OPEN_EXCL:
            rows.append({
                "open_epoch": e,
                "high": float(x["high"]),
                "low": float(x["low"]),
                "close": float(x["close"]),
                "open": float(x["open"]),
            })
    rows.sort(key=lambda r: r["open_epoch"])
    return rows


def period_of(t):
    if T_DESIGN_0 <= t <= T_DESIGN_1:
        return "desarrollo"
    if T_REPLICA_0 <= t <= T_REPLICA_1:
        return "replica"
    return "contexto_2024" if t < T_DESIGN_0 else "fuera"


def first_touch_and_outcome(z, candles, opens):
    """v2: el lado de aproximacion lo fija la apertura de la primera vela que
    intersecta la zona. La direccion BULLISH/BEARISH es el impulso, no el lado."""
    formation = z["birth_at"]
    zi = bisect_right(opens, formation - 1)
    if zi >= len(candles):
        return "SIN_OBSERVACION", {"motivo": "sin velas M15 despues de la formacion"}
    # primera vela que intersecta; contar velas que saltan la zona (salto en apertura)
    touch_i = None
    saltos = 0
    prev_close = None
    for j in range(zi, len(candles)):
        c = candles[j]
        touches = c["low"] <= z["high"] and c["high"] >= z["low"]
        if not touches:
            if prev_close is not None:
                if (c["open"] > z["high"] and prev_close < z["low"]) or (
                    c["open"] < z["low"] and prev_close > z["high"]
                ):
                    saltos += 1
            prev_close = c["close"]
            continue
        touch_i = j
        break
    if touch_i is None:
        return "SIN_VISITA_BLOQUE", {"motivo": "ninguna vela toca la zona en el universo",
                                    "saltos_apertura": saltos}
    c = candles[touch_i]
    if c["open"] < z["low"]:
        lado = "below"
    elif c["open"] > z["high"]:
        lado = "above"
    else:
        lado = "inside"

    base = {
        "zone_id": z["object_id"],
        "metodos": z.get("metodos", [z["method"]]),
        "varios_metodos": z.get("varios_metodos", 1),
        "clase": z["clase"],
        "direction": z["direction"],  # impulso, no lado de visita
        "birth_at": z["birth_at"],
        "high": z["high"],
        "low": z["low"],
        "width": z["amplitude"],
        "impulse_amplitude": None,
        "touch_index": touch_i,
        "touch_open_epoch": c["open_epoch"],
        "touch_open": c["open"],
        "touch_high": c["high"],
        "touch_low": c["low"],
        "touch_close": c["close"],
        "lado_apertura": lado,
        "saltos_apertura": saltos,
    }
    highs = [x["payload"]["high"] for x in (z["first_candle"], z["middle_candle"], z["zone_candle"]) if x]
    lows = [x["payload"]["low"] for x in (z["first_candle"], z["middle_candle"], z["zone_candle"]) if x]
    if highs and lows:
        base["impulse_amplitude"] = max(highs) - min(lows)

    if lado == "inside":
        return "LADO_INCIERTO", base
    if lado == "below":
        beyond_arrival = lambda cc: cc < z["low"]
        beyond_opposite = lambda cc: cc > z["high"]
        back_side = lambda cc: cc < z["low"]
    else:
        beyond_arrival = lambda cc: cc > z["high"]
        beyond_opposite = lambda cc: cc < z["low"]
        back_side = lambda cc: cc > z["high"]

    # secuencia disponible de hasta 4 cierres: el del toce + siguientes continuos
    seq = [c]
    k = touch_i + 1
    gap = False
    while len(seq) < 4 and k < len(candles):
        prev = seq[-1]
        nxt = candles[k]
        if nxt["open_epoch"] - prev["open_epoch"] > GAP_MAX_S:
            gap = True
            break
        seq.append(nxt)
        k += 1
    closes = [{"t": x["open_epoch"] + 900, "c": x["close"]} for x in seq]
    base.update({"secuencia": closes, "completa": len(seq) == 4, "hueco": gap})

    # travesia inmediata en el cierre del propio toce
    if beyond_opposite(c["close"]):
        return "TRAVESIA_INMEDIATA", base

    first_event = None
    igualdad = False
    alcance_llegada = False
    alcance_opuesto = False
    for x in seq:
        cc = x["close"]
        if cc == z["low"] or cc == z["high"]:
            igualdad = True
            if first_event is None:
                first_event = "IGUALDAD_BORDE"
            continue
        if beyond_arrival(cc):
            alcance_llegada = True
            if first_event is None:
                first_event = "REACCION"
        elif beyond_opposite(cc):
            alcance_opuesto = True
            if first_event is None:
                first_event = "TRAVESIA"
    base.update({"igualdad": igualdad, "alcance_llegada": alcance_llegada,
                 "alcance_opuesto": alcance_opuesto})
    # recorrido intermedio: se alcanzo el borde de llegada y se volvio al lado
    # de aproximacion antes del cierre de la secuencia (variable separada)
    recobro = False
    if alcance_llegada:
        for i, x in enumerate(seq):
            if beyond_arrival(x["close"]) and i < len(seq) - 1:
                if any(back_side(y["close"]) for y in seq[i + 1:]):
                    recobro = True
                    break
    base["recobro_intermedio"] = recobro
    if first_event is not None:
        return first_event, base
    if gap:
        return "CENSURADO_HUECO", base
    if len(seq) < 4:
        return "CENSURADO_FIN", base
    return "PERMANENCIA", base


def parear(episodios):
    """Empareja DENTRO (atributo) con FUERA (base) por grupo y tolerancias."""
    grupos = collections.defaultdict(list)
    for e in episodios:
        if e["clase"] not in ("DENTRO", "FUERA"):
            continue
        key = (e["proveedor"], e["par"], e["lado"], e["clase_contacto"],
               e["escala"])
        grupos[key].append(e)
    pares, sin_atributo, sin_base = [], [], []
    usados = set()
    for key in sorted(grupos, key=lambda k: str(k)):
        grupo = grupos[key]
        attrs = sorted([e for e in grupo if e["clase"] == "DENTRO"],
                       key=lambda x: (x["contact_time"], x["id"]))
        bases = [e for e in grupo if e["clase"] == "FUERA"]
        base_libres = [e for e in bases if e["id"] not in usados]
        for a in attrs:
            cands = []
            for b in base_libres:
                if b["id"] in usados:
                    continue
                if abs(b["distance_pips"] - a["distance_pips"]) > TOL_DIST_PIPS + 1e-12:
                    continue
                wmax = max(b["width"], a["width"])
                amax = max(b["impulse_amplitude"], a["impulse_amplitude"])
                if wmax <= 0 or amax <= 0:
                    continue
                if abs(b["width"] - a["width"]) / wmax > TOL_REL + 1e-12:
                    continue
                if abs(b["impulse_amplitude"] - a["impulse_amplitude"]) / amax > TOL_REL + 1e-12:
                    continue
                cands.append(b)
            if not cands:
                sin_atributo.append(a)
                continue
            b = min(cands, key=lambda x: (abs(x["distance_pips"] - a["distance_pips"]),
                                         x["contact_time"], x["id"]))
            usados.add(b["id"])
            pares.append({"a": a["id"], "b": b["id"],
                          "diferencia_pips": round(abs(b["distance_pips"] - a["distance_pips"]), 6),
                          "grupo": list(key)})
        for b in bases:
            if b["id"] not in usados:
                sin_base.append(b)
    return pares, sin_atributo, sin_base


def mcnemar_exact(b, c):
    """p bilateral exacto de McNemar con b y c discordantes."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # suma de las colas menos probables: 2 * P(X <= k) con X~Bin(n,0.5), acotado a 1
    from math import comb
    tail = sum(comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "prereg":
        seal = json.load(open(SELLO, encoding="utf-8"))
        h = sha256(DISENO_MD)
        print("diseno:", seal["diseno"])
        print("sha256 diseno:", h)
        print("sello:", seal["sha256"])
        print("estado:", seal["estado"])
        print("coincide:", h == seal["sha256"])
        return 0 if h == seal["sha256"] else 1

    # 1. verificar sello
    seal = json.load(open(SELLO, encoding="utf-8"))
    h_diseno = sha256(DISENO_MD)
    if h_diseno != seal["sha256"]:
        print("FALLO: el diseno ya no coincide con el sello", h_diseno, seal["sha256"])
        return 2

    # 2. entradas
    variants, zones, inconsistency = load_v2_zones()
    candles = load_m15()
    opens = [c["open_epoch"] for c in candles]
    if len(opens) != len(set(opens)):
        print("FALLO: velas M15 duplicadas")
        return 3
    ohlc_errors = 0
    for c in candles:
        if not (c["low"] <= c["open"] <= c["high"] and c["low"] <= c["close"] <= c["high"]):
            ohlc_errors += 1
    gaps = sum(1 for a, b in zip(candles, candles[1:]) if b["open_epoch"] - a["open_epoch"] > GAP_MAX_S)

    # 3. episodios
    episodios = []
    for z in zones:
        estado, det = first_touch_and_outcome(z, candles, opens)
        e = {
            "id": z["object_id"],
            "zone_id": z["object_id"],
            "metodos": z.get("metodos", [z["method"]]),
            "varios_metodos": z.get("varios_metodos", 1),
            "proveedor": "V2",
            "par": "GBPUSD",
            "escala": "H4",
            "clase_contacto": "FVG",
            "clase": z["clase"],
            "direction": z["direction"],
            "lado": det.get("lado_apertura"),
            "birth_at": z["birth_at"],
            "touch_open_epoch": det.get("touch_open_epoch"),
            "contact_time": det.get("touch_open_epoch"),
            "bloque_60min": int(det["touch_open_epoch"]) // 3600 if det.get("touch_open_epoch") else None,
            "distance_pips": None,
            "width": z["amplitude"],
            "impulse_amplitude": det.get("impulse_amplitude"),
            "estado": estado,
            "desenlace": estado,
            "completa": det.get("completa"),
            "igualdad": det.get("igualdad", False),
            "recobro_intermedio": det.get("recobro_intermedio", False),
            "secuencia": det.get("secuencia"),
            "lado_apertura": det.get("lado_apertura"),
            "periodo": period_of(z["birth_at"]),
            "evaluable": estado in ("REACCION", "TRAVESIA", "TRAVESIA_INMEDIATA", "PERMANENCIA"),
        }
        # distancia desde el ultimo cierre estrictamente antes de la apertura del toce
        if e["contact_time"] is not None:
            j = bisect_right(opens, e["contact_time"] - 1)
            if j > 0:
                last_close = candles[j - 1]["close"]
                arrival = z["low"] if z["direction"] == "BULLISH" else z["high"]
                e["distance_pips"] = round(abs(last_close - arrival) / PIP, 6)
        episodios.append(e)

    # 4. emparejamiento
    evaluables = [e for e in episodios if e["evaluable"]]
    pares, sin_atributo, sin_base = parear(evaluables)
    by_id = {e["id"]: e for e in evaluables}
    for p in pares:
        p["a_desenlace"] = by_id[p["a"]]["desenlace"]
        p["b_desenlace"] = by_id[p["b"]]["desenlace"]
        p["a_reaccion"] = int(by_id[p["a"]]["desenlace"] == "REACCION")
        p["b_reaccion"] = int(by_id[p["b"]]["desenlace"] == "REACCION")

    # 5. tabelas por periodo y lado
    def tabla(xs, label):
        # xs: parejas
        n = len(xs)
        b = sum(1 for p in xs if p["a_reaccion"] == 1 and p["b_reaccion"] == 0)
        c = sum(1 for p in xs if p["a_reaccion"] == 0 and p["b_reaccion"] == 1)
        same = n - b - c
        diff = (b - c) / n if n else None
        se = ((b + c) ** 0.5 / n) if n else None
        lo = diff - 1.96 * se if n else None
        hi = diff + 1.96 * se if n else None
        return {"grupo": label, "parejas": n, "a_reacciona_no_b": b,
                "b_reacciona_no_a": c, "misma": same,
                "diferencia_pp": None if diff is None else round(100 * diff, 4),
                "ic95_pp": None if lo is None else [round(100 * lo, 4), round(100 * hi, 4)],
                "mcnemar_exact_p": mcnemar_exact(b, c),
                "tamano_minimo": N_MIN_SENSE_PERIOD,
                "suficiente": n >= N_MIN_SENSE_PERIOD}

    tablas = []
    for periodo in ("desarrollo", "replica"):
        for lado in ("below", "above"):
            xs = [p for p in pares if by_id[p["a"]]["periodo"] == periodo and by_id[p["a"]]["lado"] == lado]
            tablas.append(tabla(xs, f"{periodo}/{lado}"))
    # globales por periodo y pooled por lado (secundarios)
    for periodo in ("desarrollo", "replica"):
        xs = [p for p in pares if by_id[p["a"]]["periodo"] == periodo]
        tablas.append(tabla(xs, f"{periodo}/pooled"))
    for lado in ("below", "above"):
        xs = [p for p in pares if by_id[p["a"]]["lado"] == lado]
        tablas.append(tabla(xs, f"pooled/{lado}"))
    xs = pares
    tablas.append(tabla(xs, "pooled/global"))

    # 6. decicion
    insuficientes = [t for t in tablas if t["grupo"].endswith(("below", "above")) and not t["suficiente"]]
    if insuficientes:
        decision = "INCONCLUSA_POR_TAMANO_PILOTO"
    else:
        decision = "REVISAR_SECCION_8"

    out = {
        "experimento": "E2 — primera visita de zonas FVG H4 de GBPUSD con OHLC M15",
        "diseno": DISENO_ID,
        "estado": "EJECUTADO_CON_PRE_REGISTRO",
        "generado_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sello_diseno": {"archivo": "e2_diseno_preregistrado_v3.md", "sha256": h_diseno,
                        "sellado": seal["sha256"], "estado": seal["estado"]},
        "entradas": {
            "v2": {"ruta": os.path.relpath(V2, BASE), "sha256": sha256(V2), "bytes": os.path.getsize(V2)},
            "ohlc_zip": {"ruta": os.path.relpath(OHLCV_ZIP, BASE), "sha256": sha256(OHLCV_ZIP)},
        },
        "inventario": {
            "nodos_fvg": len(variants),
            "zonas_metodo": len(variants),
            "zonas_unicas": len(zones),
            "metodos": sorted({z["method"] for z in variants}),
            "inconsistencias_metodos": len(inconsistency),
            "clases": dict(collections.Counter(z["clase"] for z in zones)),
            "clase_por_direccion": {f"{k[0]}|{k[1]}": v for k, v in
                                    collections.Counter((z["direction"], z["clase"]) for z in zones).items()},
            "por_periodo_formacion": dict(collections.Counter(period_of(z["birth_at"]) for z in zones)),
        },
        "m15": {
            "filas_universo": len(candles),
            "primera": ts(candles[0]["open_epoch"]),
            "ultima": ts(candles[-1]["open_epoch"]),
            "ohl_c_errores": ohlc_errors,
            "huecos_gt_20min": gaps,
        },
        "episodios": {
            "total": len(episodios),
            "por_estado": dict(collections.Counter(e["estado"] for e in episodios)),
            "evaluables": len(evaluables),
            "excluidos": len(episodios) - len(evaluables),
            "por_estado_y_periodo": {f"{k[0]}|{k[1]}": v for k, v in
                                  collections.Counter((e["estado"], e["periodo"]) for e in episodios).items()},
        },
        "parejas": {
            "total": len(pares),
            "sin_atributo": len(sin_atributo),
            "sin_base": len(sin_base),
            "por_periodo_lado": {f"{k[0]}|{k[1]}": v for k, v in
                                             collections.Counter((by_id[p["a"]]["periodo"],
                                                                 by_id[p["a"]]["lado"]) for p in pares).items()},
        },
        "tablas": tablas,
        "decision": decision,
        "limitaciones": [
            "Piloto por tamano: el inventario tiene 95 zonas DENTRO y 278 FUERA; las parejas no alcanzan 193 por sentido y periodo.",
            "Los metodos A/B/C/D son variantes de la misma proyeccion; no son observaciones independientes.",
            "No se certifica H4 ni se aceptan V01/V02/V08; la utilidad de contexto no implica autoridad.",
            "El reloj del broker no esta verificado como UTC historico; no se nombran sesiones.",
        ],
        "reproduccion": {
            "prereg": "python3 scripts/control_e2_fvg_v2.py prereg",
            "run": "python3 scripts/control_e2_fvg_v2.py run",
            "salidas": {"json": "recibos/e2_resultados.json",
                        "txt": "recibos/e2_resultados.txt",
                        "episodios": "recibos/e2_episodios.jsonl",
                        "parejas": "recibos/e2_parejas.jsonl"},
            "sello_v3_sha256": seal["sha256"],
            "nota": "El sello se verifica antes de leer desenlaces; un cambio del diseno invalida el sello y exige resellar.",
        },
        "comandos": "python3 scripts/control_e2_fvg_v2.py prereg | run",
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("E2 — primera visita de zonas FVG H4 (GBPUSD, OHLC M15)\n")
        f.write(f"diseno: {DISENO_ID}\n")
        f.write(f"sha256 diseno: {h_diseno}\n")
        f.write(f"zonas metodo: {len(variants)} / unicas: {len(zones)}\n")
        f.write(f"clases: {json.dumps(out['inventario']['clases'], ensure_ascii=False)}\n")
        f.write(f"episodios: {out['episodios']['total']} / evaluables: {out['episodios']['evaluables']}\n")
        f.write(f"parejas: {len(pares)} / sin atributo: {len(sin_atributo)} / sin base: {len(sin_base)}\n")
        f.write("\nTablas:\n")
        for t in tablas:
            f.write(json.dumps(t, ensure_ascii=False, sort_keys=True) + "\n")
        f.write(f"\nDECISION: {decision}\n")
    with open(OUT_JSONL, "w", encoding="utf-8") as f:
        for e in episodios:
            f.write(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n")
    with open(OUT_PAIRS, "w", encoding="utf-8") as f:
        for p in pares:
            f.write(json.dumps(p, ensure_ascii=False, sort_keys=True) + "\n")

    print(json.dumps({k: out[k] for k in ("inventario", "episodios", "parejas", "decision")},
                     ensure_ascii=False, indent=2, sort_keys=True, default=str))
    print("\nTablas:")
    for t in tablas:
        print(json.dumps(t, ensure_ascii=False, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())