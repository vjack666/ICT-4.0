"""F — piloto de los 218 casos sellados: lista congelada de fronteras H4 admisibles y contraste.

Lectura-only sobre TRAMOS_H4_PREFIJO_SELLADO. Escribe solo dentro de 12_matriz_b_c_f_20261222/.
Regla de admisibilidad (copiada de MARCAR_ANTES_H4.py): el desarrollo es admisible en una escala
si el major existe y no está breached antes de la apertura (todos los endpoints están antes del open
por construcción: map_at usó rows[:i]). No se acredita desenlace de reacción ni autoridad.
"""
import hashlib, json, datetime as dt, pathlib, collections, sys

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = (BASE.parent.parent / "Piloto_EURUSD" / "Bias_D1" / "Autoridad_H4_Cinco_Pares_20261219"
       / "ORDEN_SALTOS_H4_20261219" / "DICTAMEN_ESPIA_H4_20261219"
       / "TRAMOS_H4_PREFIJO_SELLADO")
OUT = BASE / "12_matriz_b_c_f_20261222" / "fronteras_f_piloto_20261222"
SCALES = ("2", "3", "4")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load(p: pathlib.Path):
    return json.loads(p.read_bytes())


def write(name: str, obj) -> str:
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    b = (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
    p.write_bytes(b)
    return sha(b)


def admissible(v, sc):
    q = v["marks"][sc].get("major")
    return q is not None and not q.get("breached")


def sig3(v):
    q = v["marks"]["3"]["major"]
    mi = v["marks"]["3"].get("minor")
    return (q["direction"], q["breached"],
            None if mi is None else (mi["direction"], mi["breached"]))


def frontier(v, sc):
    m = v["marks"][sc]
    maj, mino = m.get("major"), m.get("minor")
    return {
        "caso": None,  # se rellena por lote
        "par": v["pair"],
        "etiqueta": v["episode"]["label"],
        "lado": v["episode"]["side"],
        "indice_episodio": v["episode"]["i"],
        "escala": int(sc),
        "grueso": {
            "direccion": maj["direction"],
            "breached": maj["breached"],
            "high": maj["high"],
            "low": maj["low"],
            "origen": list(maj["origin"]),
            "objetivo": list(maj["target"]),
        },
        "menor": (None if mino is None else {
            "direccion": mino["direction"],
            "breached": mino["breached"],
            "high": mino["high"],
            "low": mino["low"],
            "origen": list(mino["origin"]),
            "objetivo": list(mino["target"]),
        }),
        "estado_frontier": "persistida_antes_del_open",
        "depende_de": ["tick", "foto"],
        "desenlace_reaccion": "PENDIENTE_TICK_FOTO",
        "autoridad_H4": "NO_ACCREDITA",
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = load(SRC / "MANIFIESTO_MARCAS_ANTES_DE_EVALUAR.json")
    adj_bytes = (SRC / "ADJUDICACION_PRIVADA.json").read_bytes()
    d = json.loads(adj_bytes)
    # 1) verificación de los 5 sellos de marca contra el manifiesto previo a evaluar
    seals = {}
    for pair, expected in manifest.items():
        b = (SRC / f"{pair}_MARCA.json").read_bytes()
        seals[pair] = {"sha256": sha(b), "espera": expected, "ok": sha(b) == expected}
    assert all(s["ok"] for s in seals.values()), "un MARCA no coincide con el manifiesto"
    # 2) recuento por escala
    rec = {
        "version": "RECOCIMIENTO_218_20261222",
        "fuente": "TRAMOS_H4_PREFIJO_SELLADO/ADJUDICACION_PRIVADA.json",
        "sha256_adjudicacion": sha(adj_bytes),
        "sha256_manifiesto_marcas": sha((SRC / "MANIFIESTO_MARCAS_ANTES_DE_EVALUAR.json").read_bytes()),
        "casos_total": len(d),
        "sellos": seals,
        "por_escala": {},
        "acciones_frozen": sum(1 for v in d.values() if (v.get("episode", {}).get("actions") or {}).get("frozen")),
        "subcuadro": {},
    }
    for sc in SCALES:
        rec["por_escala"][sc] = {
            "admisible": sum(1 for v in d.values() if admissible(v, sc)),
            "grueso_no_disponible": sum(1 for v in d.values() if not admissible(v, sc)),
            "etiquetas": dict(collections.Counter(v["labels"][sc] for v in d.values())),
        }
    rec["subcuadro"] = {
        "cualquier_escala_admisible": sum(1 for v in d.values() if any(admissible(v, s) for s in SCALES)),
        "las_tres_admisibles": sum(1 for v in d.values() if all(admissible(v, s) for s in SCALES)),
        "dos_o_mas_admisibles": sum(1 for v in d.values() if sum(admissible(v, s) for s in SCALES) >= 2),
    }
    (OUT / "reconocimiento_218_20261222.json").write_text(
        json.dumps(rec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 3) lista congelada: una fila por (caso, escala) admisible
    filas = []
    for cid, v in d.items():
        for sc in SCALES:
            if not admissible(v, sc):
                continue
            f = frontier(v, sc)
            f["caso"] = cid
            filas.append(f)
    filas.sort(key=lambda r: (r["par"], int(r["escala"]), r["caso"]))
    lista = {
        "version": "F_PILOTO_CONGEALADO_20261222",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "regla_seleccion": "admisible en escala s si major existe y no está breached antes de la apertura "
                          "(MARCAR_ANTES_H4.py); no se usa ningún desenlace para filtrar la lista",
        "alcance": "218 casos sellados (19 dic 2026 16:43); escalas 2/3/4; marcas previas a evaluar",
        "fuente": {
            "adjudicacion_sha256": sha(adj_bytes),
            "manifiesto_marcas_sha256": sha((SRC / "MANIFIESTO_MARCAS_ANTES_DE_EVALUAR.json").read_bytes()),
            "sellos": seals,
        },
        "counts": {
            "filas": len(filas),
            "casos_con_al_una_fila": sum(1 for v in d.values() if any(admissible(v, s) for s in SCALES)),
            "por_escala": {sc: sum(1 for r in filas if r["escala"] == int(sc)) for sc in SCALES},
        },
        "nota": "Cada fila acredita solo la persistencia de la frontera antes del open. La reacción, "
                "el orden intravela y la autoridad H4 no están acreditadas: dependen de tick/foto.",
        "fronteras": filas,
    }
    sha_lista = write("lista_fronteras_congealada_20261222.json", lista)
    # manifiesto propio de la lista (después de escribirla)
    man = {
        "version": "MANIFIESTO_LISTA_F_20261222",
        "archivo": "lista_fronteras_congealada_20261222.json",
        "sha256": sha_lista,
        "bytes": (OUT / "lista_fronteras_congealada_20261222.json").stat().st_size,
        "filas": len(filas),
        "created_utc": lista["created_utc"],
        "regla_seleccion": lista["regla_seleccion"],
        "no_incluye": ["desenlace de reacción", "orden intravela", "autoridad H4", "primer toque real"],
    }
    (OUT / "MANIFIESTO_LISTA_F_20261222.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 4) contraste en dos subcuadros admisibles
    def best_pair(keys):
        best = None
        for a in keys:
            aa = d[a]; e = aa["episode"]
            if e["label"] != "POSITIVO":
                continue
            for b in keys:
                bb = d[b]; f = bb["episode"]
                if f["label"] != "NEGATIVO":
                    continue
                if aa["pair"] != bb["pair"] or e["side"] != f["side"]:
                    continue
                if sig3(aa) != sig3(bb):
                    continue
                w = abs((e["top"] - e["bottom"]) - (f["top"] - f["bottom"]))
                key = (w, a, b)
                if best is None or key < best:
                    best = key
        return best

    A = [k for k in d if admissible(d[k], "3")]
    B = [k for k in d if all(admissible(d[k], s) for s in SCALES)]
    out = {
        "version": "CONTRASTE_ADMISIBLE_F_20261222",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "subcuadros": {
            "A_escala_3_admisible": {"n": len(A), "nota": "casos con major admisible en escala 3"},
            "B_tres_escalas_admisibles": {"n": len(B), "nota": "casos admisibles en 2, 3 y 4"},
        },
        "regla_apareamiento": "POSITIVO vs NEGATIVO; mismo par, mismo lado, misma firma estructural "
                             "(dirección/breached del major y del menor en escala 3); menor ancho de "
                             "rango congelado; desempate por id. Emparejamiento usa los desenlaces "
                             "POS/NEG: es descriptivo, no causal.",
        "sin_tick_foto": True,
        "autoridad_H4": False,
        "pares": [],
    }
    for name, keys in (("A_escala_3_admisible", A), ("B_tres_escalas_admisibles", B)):
        bp = best_pair(keys)
        if not bp:
            continue
        w, a, b = bp
        rec = {"subcuadro": name, "ancho_diferencia": w, "caso_positivo": a, "caso_negativo": b}
        for tag, cid in (("positivo", a), ("negativo", b)):
            v = d[cid]; e = v["episode"]
            rec[tag] = {
                "caso": cid, "par": v["pair"], "etiqueta": e["label"], "lado": e["side"],
                "indice_episodio": e["i"], "top": e["top"], "bottom": e["bottom"],
                "labels_escalas": v["labels"], "marks_escala_3": v["marks"]["3"],
            }
        out["pares"].append(rec)
    (OUT / "contraste_admisible_20261222.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 5) ficha HTML para las dos cartas del contraste
    def card(p):
        t = p["positivo"] if p["subcuadro"].startswith("A") else None
        return t
    rows = []
    for p in out["pares"]:
        for tag in ("positivo", "negativo"):
            x = p[tag]; m = x["marks_escala_3"]; g = m["major"]; mi = m.get("minor")
            rows.append(
                f"<tr><td>{x['par']}</td><td>{x['etiqueta']}</td><td>{x['lado']}</td>"
                f"<td>{x['indice_episodio']}</td><td>{x['caso']}</td>"
                f"<td>{g['direction']} / {g['breached']}</td>"
                f"<td>{mi['direction'] if mi else '—'} / {mi['breached'] if mi else '—'}</td>"
                f"<td>{x['top']:.8f} / {x['bottom']:.8f}</td></tr>")
    html = ("<!doctype html><meta charset='utf-8'><title>F — contraste admisible 20261222</title>"
            "<style>body{font-family:system-ui;margin:24px}table{border-collapse:collapse}"
            "td,th{border:1px solid #888;padding:4px 8px;font-size:13px}"
            ".note{background:#f4f4f4;padding:10px;margin:12px 0}</style>"
            "<h1>F — piloto 218 sellados: contraste del subcuadro admisible</h1>"
            "<p>218 casos sellados 19-dic-2026 16:43. Lista congelada: "
            f"{lista['counts']['filas']} filas (caso, escala) admisibles. "
            "Subcuadro A (escala 3 admisible): "
            f"{len(A)} casos; subcuadro B (2/3/4 admisibles): {len(B)} casos.</p>"
            "<div class='note'><b>Límite:</b> la ficha solo muestra marcas previas a evaluar. "
            "La reacción, el orden intravela y la autoridad H4 no están acreditadas y siguen dependiendo "
            "de tick/foto. El apareamiento usa POS/NEG: descriptivo, no causal.</div>"
            "<table><tr><th>Par</th><th>Etiqueta</th><th>Lado</th><th>i</th><th>Caso</th>"
            "<th>Major 3 dir/breach</th><th>Menor 3 dir/breach</th><th>Top / Bottom</th></tr>"
            + "".join(rows) + "</table>")
    (OUT / "ficha_f_20261222.html").write_text(html, encoding="utf-8")
    print(json.dumps({
        "filas": len(filas),
        "casos_union": lista["counts"]["casos_con_al_una_fila"],
        "tres_escalas": len(B),
        "escala3": len(A),
        "pares": [(p["subcuadro"], p["positivo"]["par"], p["positivo"]["etiqueta"],
                   p["negativo"]["par"], p["negativo"]["etiqueta"], p["ancho_diferencia"]) for p in out["pares"]],
        "sha_lista": sha_lista,
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()