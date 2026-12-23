#!/usr/bin/env python3
"""Verificacion tecnica de E2 (casilla 13, piloto).

Recalcula desde las entradas: sello del diseno v3, inventario V2, universo M15,
primera visita y desenlace de los 594 episodios, emparejamiento de 9 pares y la
tabla global. No sustituye la verificacion independiente (pendiente: no hay
verificador que no haya construido la regla ni redactado el resultado).

Salida: recibos/verificacion_e2_v2.json y .txt. Codigo de salida 0 si todo pasa.
"""
import bisect
import collections
import csv
import hashlib
import io
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import control_e2_fvg_v2 as e2  # noqa: E402

V2 = e2.V2
OHLCV_ZIP = e2.OHLCV_ZIP
OUT_JSON = os.path.join(BASE, "recibos", "verificacion_e2_v2.json")
OUT_TXT = os.path.join(BASE, "recibos", "verificacion_e2_v2.txt")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_m15_universe():
    """M15 GBPUSD en el universo del diseno (2024-01-02T01:00Z–2025-12-31T23:45Z)."""
    t0, t1 = 1704067200, 1767225600
    candles = []
    with zipfile.ZipFile(OHLCV_ZIP) as z:
        with z.open("CSV/GBPUSD/M15_OHLCV.csv") as f:
            rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
    for r in rows:
        epoch = int(r["open_broker_epoch"])
        if not (t0 <= epoch <= t1):
            continue
        o, hi, lo, c = (float(r[k]) for k in ("open", "high", "low", "close"))
        ok = hi >= max(o, c) - 1e-12 and lo <= min(o, c) + 1e-12 and hi >= lo - 1e-12
        candles.append({"e": epoch, "o": o, "h": hi, "l": lo, "c": c, "ok": ok})
    candles.sort(key=lambda x: x["e"])
    return candles


def rederive(zone, candles, opens):
    """Recalculo independiente: primera vela que intersecta y primer evento."""
    zi = bisect.bisect_right(opens, zone["birth_at"] - 1)
    if zi >= len(candles):
        return "SIN_OBSERVACION", None, None
    touch = None
    for j in range(zi, len(candles)):
        c = candles[j]
        if c["l"] <= zone["high"] and c["h"] >= zone["low"]:
            touch = j
            break
    if touch is None:
        return "SIN_VISITA_BLOQUE", None, None
    c = candles[touch]
    if c["o"] < zone["low"]:
        lado = "below"
    elif c["o"] > zone["high"]:
        lado = "above"
    else:
        return "LADO_INCIERTO", touch, c["e"]
    if lado == "below":
        beyond_arrival = lambda x: x < zone["low"]
        beyond_opposite = lambda x: x > zone["high"]
    else:
        beyond_arrival = lambda x: x > zone["high"]
        beyond_opposite = lambda x: x < zone["low"]
    seq = [c]
    k = touch + 1
    gap = False
    while len(seq) < 4 and k < len(candles):
        if candles[k]["e"] - seq[-1]["e"] > 1200:
            gap = True
            break
        seq.append(candles[k])
        k += 1
    if beyond_opposite(c["c"]):
        return "TRAVESIA_INMEDIATA", touch, c["e"]
    first = None
    for x in seq:
        if x["c"] == zone["low"] or x["c"] == zone["high"]:
            if first is None:
                first = "IGUALDAD_BORDE"
        elif beyond_arrival(x["c"]):
            if first is None:
                first = "REACCION"
        elif beyond_opposite(x["c"]):
            if first is None:
                first = "TRAVESIA"
    if first is not None:
        return first, touch, c["e"]
    if gap:
        return "CENSURADO_HUECO", touch, c["e"]
    if len(seq) < 4:
        return "CENSURADO_FIN", touch, c["e"]
    return "PERMANENCIA", touch, c["e"]


def compatible(a, b):
    """Tolerancias del diseno v3: 1 pip, anchura y amplitud 10% frente al mayor."""
    if abs(b["distance_pips"] - a["distance_pips"]) > 1.0 + 1e-12:
        return False
    wmax = max(b["width"], a["width"])
    amax = max(b["impulse_amplitude"], a["impulse_amplitude"])
    if wmax <= 0 or amax <= 0:
        return False
    if abs(b["width"] - a["width"]) / wmax > 0.10 + 1e-12:
        return False
    if abs(b["impulse_amplitude"] - a["impulse_amplitude"]) / amax > 0.10 + 1e-12:
        return False
    return True


def greedy_pairs(ev):
    """Emparejamiento independiente: grupo por proveedor/par/lado/clase/escala,
    orden cronologico, menor diferencia de distancia y desempates."""
    groups = collections.defaultdict(list)
    for e in ev:
        groups[(e["proveedor"], e["par"], e["lado"], e["clase_contacto"], e["escala"])].append(e)
    pairs = []
    for key, rows in groups.items():
        attrs = sorted((x for x in rows if x["clase"] == "DENTRO"),
                       key=lambda x: (x["contact_time"], x["id"]))
        bases = [x for x in rows if x["clase"] == "FUERA"]
        used = set()
        for a in attrs:
            cands = [b for b in bases if b["id"] not in used and compatible(a, b)]
            if not cands:
                continue
            b = min(cands, key=lambda x: (abs(x["distance_pips"] - a["distance_pips"]),
                                          x["contact_time"], x["id"]))
            used.add(b["id"])
            pairs.append((a["id"], b["id"]))
    return set(pairs)


def main():
    checks = []

    def check(name, ok, detail=""):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})

    # 1. sello del diseno v3
    seal_path = os.path.join(BASE, "recibos", "e2_diseno_sello_v3.json")
    seal = json.load(open(seal_path, encoding="utf-8"))
    design_path = os.path.join(BASE, "recibos", seal["archivo"])
    h_design = sha256(design_path)
    check("sello_sha256", h_design == seal["sha256"], h_design)
    check("sello_bytes", os.path.getsize(design_path) == seal["bytes"],
          f"{os.path.getsize(design_path)} == {seal['bytes']}")
    check("sello_estado", seal["estado"] == "SEALED_ANTES_DE_EJECUCION_DEFINITIVA",
          seal["estado"])

    # 2. inventario V2
    variants, zones, incons = e2.load_v2_zones()
    check("v2_variantes_2376", len(variants) == 2376, str(len(variants)))
    check("v2_zonas_unicas_594", len(zones) == 594, str(len(zones)))
    check("v2_sin_inconsistencias", len(incons) == 0, str(len(incons)))
    clases = collections.Counter(z["clase"] for z in zones)
    check("v2_clases_95_221_278",
          clases.get("DENTRO") == 95 and clases.get("SOLAPADA") == 221 and clases.get("FUERA") == 278,
          json.dumps(dict(clases), ensure_ascii=False))

    # 3. M15
    candles = load_m15_universe()
    opens = [c["e"] for c in candles]
    check("m15_universo_49766", len(candles) == 49766, str(len(candles)))
    check("m15_sin_errores_ohlc", all(c["ok"] for c in candles),
          str(sum(1 for c in candles if not c["ok"])))
    gaps = sum(1 for a, b in zip(candles, candles[1:]) if b["e"] - a["e"] > 1200)
    check("m15_huecos_109", gaps == 109, str(gaps))

    # 4. episodios y recálculo independiente
    episodes = [json.loads(l) for l in
                open(os.path.join(BASE, "recibos", "e2_episodios.jsonl"), encoding="utf-8")]
    check("episodios_594", len(episodes) == 594, str(len(episodes)))
    state_counts = collections.Counter(e["estado"] for e in episodes)
    check("estados_suman_594", sum(state_counts.values()) == 594,
          json.dumps(dict(state_counts), ensure_ascii=False))
    evaluable = [e for e in episodes if e["evaluable"]]
    check("evaluables_547", len(evaluable) == 547, str(len(evaluable)))
    check("excluidos_47", len(episodes) - len(evaluable) == 47,
          str(len(episodes) - len(evaluable)))
    Z = {z["object_id"]: z for z in zones}
    bad = 0
    for e in episodes:
        st, touch, te = rederive(Z[e["id"]], candles, opens)
        if st != e["estado"] or te != e["touch_open_epoch"]:
            bad += 1
    check("recalculo_594_594", bad == 0, f"{len(episodes) - bad}/{len(episodes)} coinciden")

    # 5. pares y tabla global
    pairs = [json.loads(l) for l in
             open(os.path.join(BASE, "recibos", "e2_parejas.jsonl"), encoding="utf-8")]
    check("parejas_9", len(pairs) == 9, str(len(pairs)))
    ids = [p["a"] for p in pairs] + [p["b"] for p in pairs]
    check("parejas_sin_duplicados", len(ids) == len(set(ids)), str(len(ids) - len(set(ids))))
    by_id = {e["id"]: e for e in evaluable}
    bad_pairs = 0
    for p in pairs:
        a, b = by_id.get(p["a"]), by_id.get(p["b"])
        if a is None or b is None or a["clase"] != "DENTRO" or b["clase"] != "FUERA":
            bad_pairs += 1
        elif not compatible(a, b):
            bad_pairs += 1
    check("parejas_sin_violaciones", bad_pairs == 0, str(bad_pairs))
    recon = greedy_pairs(evaluable)
    actual = {(p["a"], p["b"]) for p in pairs}
    check("parejas_9_9", recon == actual, f"reconstruidas={len(recon)} actuales={len(actual)}")
    a_only = sum(1 for p in pairs if by_id[p["a"]]["desenlace"] == "REACCION"
                 and by_id[p["b"]]["desenlace"] != "REACCION")
    b_only = sum(1 for p in pairs if by_id[p["a"]]["desenlace"] != "REACCION"
                 and by_id[p["b"]]["desenlace"] == "REACCION")
    same = len(pairs) - a_only - b_only
    diff = (a_only - b_only) / len(pairs) * 100 if pairs else None
    r = json.load(open(os.path.join(BASE, "recibos", "e2_resultados.json"), encoding="utf-8"))
    g = next(t for t in r["tablas"] if t["grupo"] == "pooled/global")
    check("tabla_global_3_2_4", (a_only, b_only, same) == (3, 2, 4),
          f"{a_only}/{b_only}/{same}")
    check("tabla_global_diff_11_11", diff is not None and abs(diff - 100/9) < 1e-6,
          f"{diff}")
    check("tabla_global_json", (g["a_reacciona_no_b"], g["b_reacciona_no_a"],
                               g["misma"], g["parejas"]) == (3, 2, 4, 9),
          json.dumps({k: g[k] for k in ("a_reacciona_no_b", "b_reacciona_no_a",
                                        "misma", "parejas")}, ensure_ascii=False))
    check("decision_inconclusa",
          r["decision"] == "INCONCLUSA_POR_TAMANO_PILOTO", r["decision"])
    check("entradas_sha_v2",
          r["entradas"]["v2"]["sha256"] == sha256(V2), r["entradas"]["v2"]["sha256"][:16])
    check("entradas_sha_ohlc",
          r["entradas"]["ohlc_zip"]["sha256"] == sha256(OHLCV_ZIP),
          r["entradas"]["ohlc_zip"]["sha256"][:16])

    passed = sum(1 for c in checks if c["pass"])
    failed = len(checks) - passed
    receipt = {
        "verificacion": "E2 — tecnica (no independiente)",
        "diseno": r["diseno"],
        "sello_sha256": seal["sha256"],
        "checks_total": len(checks),
        "checks_pass": passed,
        "checks_fail": failed,
        "checks": checks,
        "independiente": "PENDIENTE",
        "nota": "No hay verificador que no haya construido la regla ni redactado el resultado.",
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(receipt, f, ensure_ascii=False, indent=2, sort_keys=True)
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("Verificacion tecnica E2 (no independiente)\n")
        f.write(f"diseno: {r['diseno']}\n")
        f.write(f"checks: {passed}/{len(checks)} PASS, {failed} fallo(s)\n")
        for c in checks:
            f.write(("PASS " if c["pass"] else "FAIL ") + c["check"] + " — " + c["detail"] + "\n")
        f.write("independiente: PENDIENTE\n")
    print(f"E2 verification: {passed}/{len(checks)} PASS, {failed} FAIL")
    for c in checks:
        if not c["pass"]:
            print("FAIL", c["check"], c["detail"])
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())