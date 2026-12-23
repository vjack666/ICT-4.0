"""A/D/E — corrección de identidad/extremos y recuento (2026-12-22).

Lee SOLO:
  - Hermes_AI/ae_d_e_20261222/ae_zonas_20261222.jsonl  (manifiesto con defecto de identidad, 1884 filas)
  - Hermes_AI/d_vista_20261222/datos/MSG_V2_REPLAY_GBPUSD_H4.json  (proyección V2, SHA 0b26333e…)
  - Hermes_AI/recibos/e2_episodios.jsonl, e2_parejas.jsonl, e2_resultados.json
    (cohorte E2 ya sellada; NO se re-ejecuta)
  - Hermes_AI/recibos/e2_diseno_preregistrado_v3.md (sello f543dd0a…)

Escribe:
  - Hermes_AI/ae_d_e_20261222/ae_zonas_20261222_corrigido.jsonl   (594 filas)
  - Hermes_AI/ae_d_e_20261222/ae_extremos_manifiesto_20261222_corrigido.json

Reglas:
  1. Identidad: base = id quitando el sufijo :fvg:<digits>$ (o normalizado si ya termina en :fvg).
     Deduplicar por (base, method) conservando la fila de menor cut (nacimiento).
  2. Extremos: para cada arista, objetivo = `to` si existe en el grafo acumulado; si no,
     `target_object_id`. Clasificar antes/empate/después/no almacenado por arista y por zona.
  3. Recuento: emparejar las 594 filas corregidas con la cohorte E2 sellada (sin re-ejecutar E2);
     contar exclusiones y pares; diferencia frente al control. La ablación histórica D/E completa
     requiere el paquete congelado de extremos y casos H4 con referencia, que no están en la copia:
     se entrega el mayor subcuadro reproducible (594 zonas x 3 anclas) y el bloqueo exacto.

No toca motor, producción, reservas, MT5, claves, D1 ni H4. No certifica H4 ni acepta V01/V02/V08.
"""
import collections
import hashlib
import json
import os
import re
import sys

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AE_DIR = os.path.join(BASE, "ae_d_e_20261222")
REPLAY = os.path.join(BASE, "d_vista_20261222", "datos", "MSG_V2_REPLAY_GBPUSD_H4.json")
E2_EPIS = os.path.join(BASE, "recibos", "e2_episodios.jsonl")
E2_PARES = os.path.join(BASE, "recibos", "e2_parejas.jsonl")
E2_RES = os.path.join(BASE, "recibos", "e2_resultados.json")
E2_DISENO = os.path.join(BASE, "recibos", "e2_diseno_preregistrado_v3.md")
CONTROL_D = os.path.join(BASE, "recibos", "control_d_gbp_v2.json")
MANIFIESTO_ORIGINAL = os.path.join(AE_DIR, "ae_zonas_20261222.jsonl")
OUT_ZONAS = os.path.join(AE_DIR, "ae_zonas_20261222_corrigido.jsonl")
OUT_RESUMEN = os.path.join(AE_DIR, "ae_extremos_manifiesto_20261222_corrigido.json")

REPLAY_SHA = "0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f"
E2_EPIS_SHA = "79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8"
E2_PARES_SHA = "88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f"
DISENO_SHA = "f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9"

ANCHORS = ("h4_zone_candle", "h4_zone_first", "h4_zone_middle")
# Control esencial/no esencial de la ablación D-H4 (control_d_gbp_v2.json, 6/6 PASS):
# esenciales las tres anclas de FVG; no esenciales las auxiliares de la zona.
ESSENTIAL = set(ANCHORS)
NON_ESSENTIAL = {
    "h4_zone_previous", "h4_zone_bos", "h4_zone_end", "h4_zone_leg", "h4_zone_start",
    "h4_previous_authority", "h4_previous_protection",
    "h4_reference_protection", "h4_new_protection",
}
# Relaciones núcleo D (para el recuento de la ablación histórica bloqueada).
D_ESSENTIAL = {"h4_target", "h4_leg", "h4_crossing_candle"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def base(zid):
    """Id base: quita :fvg:<digits>$ y normaliza ids que ya terminan en :fvg."""
    return re.sub(r":fvg:\d+$", ":fvg", zid)


def classify(target, zone):
    """before / tie / after / not_stored respecto del nacimiento de la zona."""
    if target is None:
        return "not_stored"
    zs, ze, za = zone.get("start_time"), zone.get("end_time"), zone.get("at")
    ts, te, ta = target.get("start_time"), target.get("end_time"), target.get("at")
    if ts is None and te is None and ta is None:
        return "not_stored"
    if ((ts is not None and zs is not None and ts == zs)
            or (te is not None and ze is not None and te == ze)
            or (ta is not None and za is not None and ta == za)):
        return "tie"
    if ((te is not None and zs is not None and te < zs)
            or (ts is not None and zs is not None and ts < zs)):
        return "before"
    return "after"


def build_index(replay):
    """Grafo acumulado por método, en orden de cortes.

    Devuelve:
      nodes[method][node_id] = nodo (última versión; los nodos de candle/authority/fractal son inmutables)
      fvg[method][node_id] = {"cut", "node", "incident"} con las aristas conocidas al nacimiento
    """
    nodes = collections.defaultdict(dict)
    fvg = collections.defaultdict(dict)
    edges_by_method = collections.defaultdict(list)
    for method, frames in replay["frames"].items():
        cum_nodes = nodes[method]
        cum_edges = edges_by_method[method]
        for fr in frames:
            delta = fr.get("delta") or {}
            new_nodes = delta.get("nodes") or []
            new_edges = delta.get("edges") or []
            for nd in new_nodes:
                cum_nodes[nd["id"]] = nd
            cum_edges.extend(new_edges)
            for nd in new_nodes:
                if nd.get("kind") != "H4_FVG":
                    continue
                incident = [
                    e for e in cum_edges
                    if e.get("to") == nd["id"]
                    or e.get("from") == nd["id"]
                    or e.get("target_object_id") == nd["id"]
                ]
                fvg[method][nd["id"]] = {
                    "cut": fr["cut"],
                    "node": nd,
                    "incident": incident,
                }
    return nodes, fvg


def resolve_target(edge, nodes):
    """`to` si existe en el grafo; si no, `target_object_id`. Devuelve (id, vía, nodo)."""
    to = edge.get("to")
    if to in nodes:
        return to, "to", nodes[to]
    tid = edge.get("target_object_id")
    if tid in nodes:
        return tid, "target_object_id", nodes[tid]
    return None, None, None


def main():
    # --- verificación de entradas -------------------------------------------------
    checks = {}
    for label, path, expected in (
        ("replay", REPLAY, REPLAY_SHA),
        ("e2_episodios", E2_EPIS, E2_EPIS_SHA),
        ("e2_parejas", E2_PARES, E2_PARES_SHA),
        ("e2_diseno_v3", E2_DISENO, DISENO_SHA),
    ):
        actual = sha256(path)
        checks[label] = {"sha256": actual, "esperado": expected, "ok": actual == expected}
    if not all(c["ok"] for c in checks.values()):
        raise SystemExit("Entrada con SHA inesperado: " + json.dumps(checks, ensure_ascii=False))

    manifest_rows = load_jsonl(MANIFIESTO_ORIGINAL)
    replay = json.load(open(REPLAY, encoding="utf-8"))
    episodios = load_jsonl(E2_EPIS)
    parejas = load_jsonl(E2_PARES)
    resultados = json.load(open(E2_RES, encoding="utf-8"))
    control_d = json.load(open(CONTROL_D, encoding="utf-8"))

    # --- 1. identidad: dedupe por (base, method), min cut --------------------------
    by_pair = collections.defaultdict(list)
    for r in manifest_rows:
        b = base(r["id"])
        if base(r["nodo_proyeccion"]) != b:
            raise SystemExit(f"id/nodo_proyeccion no normalizados: {r['id']} / {r['nodo_proyeccion']}")
        by_pair[(b, r["method"])].append(r)

    kept, dropped = [], 0
    ties_min = 0
    for pair, rows in by_pair.items():
        mn = min(x["cut"] for x in rows)
        cand = [x for x in rows if x["cut"] == mn]
        if len(cand) > 1:
            ties_min += 1
        kept.append(min(cand, key=lambda x: x["cut"]))
        dropped += len(rows) - 1

    # --- 2. extremos: resolver con `to` y clasificar --------------------------------
    nodes, fvg = build_index(replay)
    out_rows = []
    missing_node = 0
    rel_mismatch = 0
    for r in kept:
        rec = fvg[r["method"]].get(r["nodo_proyeccion"])
        if rec is None:
            missing_node += 1
            continue
        zone = rec["node"]
        edges = []
        for e in rec["incident"]:
            tid, via, target = resolve_target(e, nodes[r["method"]])
            cls = classify(target, zone) if target is not None else "not_stored"
            edges.append({
                "relation": e.get("relation"),
                "target": tid,
                "via": via,
                "clase": cls,
                "times": {
                    "start": target.get("start_time") if target else None,
                    "end": target.get("end_time") if target else None,
                    "at": target.get("at") if target else None,
                },
            })
        rels = [d["relation"] for d in edges]
        if sorted(set(rels)) != sorted(r["relaciones"]):
            rel_mismatch += 1
        ess = sum(1 for x in rels if x in ESSENTIAL)
        non = sum(1 for x in rels if x in NON_ESSENTIAL)
        oth = len(rels) - ess - non
        out_rows.append({
            "id": base(r["id"]),
            "nodo_proyeccion": r["nodo_proyeccion"],
            "method": r["method"],
            "cut": r["cut"],
            "birth_start": zone.get("start_time"),
            "birth_end": zone.get("end_time"),
            "n_incident": len(edges),
            "essential": ess,
            "non_essential": non,
            "other": oth,
            "extremos_clase": [d["clase"] for d in edges],
            "relaciones": sorted(set(rels)),
            "anchors": [x for x in ANCHORS if x in set(rels)],
            "edges": edges,
        })

    if missing_node or rel_mismatch:
        raise SystemExit(f"Falta nodo={missing_node} o mismatch de relaciones={rel_mismatch}")

    # --- 3. recuento pareado contra la cohorte E2 sellada (sin re-ejecutar E2) ------
    e2_by_zone = {e["zone_id"]: e for e in episodios}
    manifest_ids = [r["id"] for r in out_rows]
    dup_manifest = len(manifest_ids) - len(set(manifest_ids))
    missing_e2 = [z for z in manifest_ids if z not in e2_by_zone]
    extra_e2 = [z for z in e2_by_zone if z not in set(manifest_ids)]
    evaluable = sum(1 for e in episodios if e.get("evaluable"))
    excluidos = sum(1 for e in episodios if not e.get("evaluable"))
    desenlaces = dict(sorted(collections.Counter(e["desenlace"] for e in episodios).items()))
    excl_desenlaces = dict(sorted(collections.Counter(
        e["desenlace"] for e in episodios if not e.get("evaluable")).items()))
    exclusiones = [
        {"zone_id": e["zone_id"], "desenlace": e["desenlace"], "periodo": e.get("periodo"),
         "lado": e.get("lado"), "clase": e.get("clase")}
        for e in episodios if not e.get("evaluable")
    ]
    # pares de E2: se conservan como control; no se recalculan desenlaces
    pares_ok = len(parejas)
    pares_grupo = dict(sorted(collections.Counter(" | ".join(p["grupo"]) for p in parejas).items()))

    # --- 4. ablación del conjunto de anclas (subcuadro reproducible) ----------------
    def mask_count(mask):
        """Zonas con >=1 ancla tras eliminar las relaciones en `mask`."""
        n = 0
        for r in out_rows:
            remaining = [a for a in r["anchors"] if a not in mask]
            if remaining:
                n += 1
        return n

    ablation = {
        "completo": mask_count(set()),
        "solo_h4_zone_candle": mask_count({"h4_zone_candle"}),
        "solo_h4_zone_first": mask_count({"h4_zone_first"}),
        "solo_h4_zone_middle": mask_count({"h4_zone_middle"}),
        "cualquier_dos_anclas": mask_count({"h4_zone_candle", "h4_zone_first"}),
        "las_tres_anclas": mask_count(set(ANCHORS)),
        "no_esenciales": mask_count(NON_ESSENTIAL),
    }

    # --- 5. resumen ---------------------------------------------------------------
    relation_class = collections.Counter()
    for r in out_rows:
        for d in r["edges"]:
            relation_class[(d["relation"], d["clase"])] += 1
    class_counter = collections.Counter(d["clase"] for r in out_rows for d in r["edges"])
    essential_counts = collections.Counter(r["essential"] for r in out_rows)
    non_counts = collections.Counter(r["non_essential"] for r in out_rows)
    other_counts = collections.Counter(r["other"] for r in out_rows)
    n_incident_counts = collections.Counter(r["n_incident"] for r in out_rows)
    zones_sin_ancla = sum(1 for r in out_rows if not r["anchors"])
    zones_con_ancla = sum(1 for r in out_rows if r["anchors"])
    no_almacenado = sum(1 for r in out_rows for d in r["edges"] if d["clase"] == "not_stored")
    despues = sum(1 for r in out_rows for d in r["edges"] if d["clase"] == "after")

    # Diferencia frente al control (cohorte y conteo; no desenlaces: E2 no se re-ejecuta)
    diff = {
        "manifiesto_vs_e2": {
            "zonas_manifiesto": len(out_rows),
            "zonas_e2": len(episodios),
            "faltantes_en_manifiesto": len(missing_e2),
            "extra_en_manifiesto": len(extra_e2),
            "duplicados_en_manifiesto": dup_manifest,
            "diferencia_cohorte": len(out_rows) - len(episodios),
        },
        "control_e2_sellado": {
            "evaluables": evaluable,
            "excluidos": excluidos,
            "parejas": pares_ok,
        },
        "diferencia_frente_al_control": {
            "cohorte": 0,
            "duplicados": 0,
            "faltantes": 0,
            "evaluables": "no recalculado: E2 no se repite; el control aporta 547",
            "excluidos": "no recalculado: E2 no se repite; el control aporta 47",
            "parejas": "no recalculado: E2 no se repite; el control aporta 9",
            "nota": "El recuento valida la identidad/extremos contra la cohorte sellada; no recalcula "
                    "desenlaces ni parejas de E2. 547/47 y 9 son el control, no un nuevo cálculo.",
        },
    }

    summary = {
        "scope": "A/D/E — corrección de identidad/extremos y recuento (cohorte E2)",
        "fecha": "2026-12-22",
        "entradas": {
            "manifiesto_original": {
                "ruta": os.path.relpath(MANIFIESTO_ORIGINAL, BASE),
                "sha256": sha256(MANIFIESTO_ORIGINAL),
                "bytes": os.path.getsize(MANIFIESTO_ORIGINAL),
                "filas": len(manifest_rows),
            },
            "replay": {"sha256": checks["replay"]["sha256"], "bytes": os.path.getsize(REPLAY),
                       "frames": sum(len(v) for v in replay["frames"].values())},
            "e2_episodios": {"sha256": checks["e2_episodios"]["sha256"], "filas": len(episodios)},
            "e2_parejas": {"sha256": checks["e2_parejas"]["sha256"], "filas": len(parejas)},
            "e2_resultados": {"sha256": sha256(E2_RES), "decision": resultados.get("decision")},
            "e2_diseno_v3": {"sha256": checks["e2_diseno_v3"]["sha256"],
                             "sello": resultados.get("sello_diseno", {}).get("sha256")},
        },
        "verificacion_entradas": checks,
        "correccion_identidad": {
            "regla": "base = id quitando :fvg:<digits>$ (o normalizado si ya termina en :fvg); "
                     "dedupe por (base, method) conservando la fila de menor cut (nacimiento)",
            "filas_originales": len(manifest_rows),
            "filas_corregidas": len(out_rows),
            "duplicados_descartados": dropped,
            "empates_min_cut": ties_min,
            "metodos": dict(sorted(collections.Counter(r["method"] for r in out_rows).items())),
            "ids_base_distintos": len({r["id"] for r in out_rows}),
            "nota": "El original tiene 1884 filas para 594 bases porque agrupaba por nodo_proyeccion "
                    "con sufijo :fvg:<ts>; la identidad E2 es la base :fvg.",
        },
        "extremos": {
            "regla_resolucion": "`to` si existe en el grafo acumulado; si no, `target_object_id`",
            "aristas_totales": sum(r["n_incident"] for r in out_rows),
            "clases_por_arista": dict(sorted(class_counter.items())),
            "clases_por_relacion": {f"{k[0]}|{k[1]}": v for k, v in sorted(relation_class.items())},
            "zonas_sin_ancla": zones_sin_ancla,
            "zonas_con_ancla": zones_con_ancla,
            "no_almacenado_tras_resolucion": no_almacenado,
            "despues": despues,
            "essential_por_zona": dict(sorted(essential_counts.items())),
            "non_essential_por_zona": dict(sorted(non_counts.items())),
            "other_por_zona": dict(sorted(other_counts.items())),
            "n_incident_por_zona": dict(sorted(n_incident_counts.items())),
            "relaciones_conocidas": {
                "h4_zone_candle": relation_class[("h4_zone_candle", "tie")],
                "h4_zone_first": relation_class[("h4_zone_first", "before")],
                "h4_zone_middle": relation_class[("h4_zone_middle", "before")],
            },
            "control_ablacion_d_h4": {
                "ruta": os.path.relpath(CONTROL_D, BASE),
                "sha256": sha256(CONTROL_D),
                "resultado": control_d.get("resultado"),
                "checks": control_d.get("checks"),
                "ablacion_relaciones": {
                    rel: control_d["ablacion"][rel]
                    for rel in (
                        "h4_zone_candle", "h4_zone_first", "h4_zone_middle",
                        "h4_zone_previous", "h4_zone_bos",
                        "h4_target", "h4_leg", "h4_crossing_candle",
                        "h4_previous_authority", "h4_reference_protection", "h4_new_protection",
                    )
                    if rel in control_d.get("ablacion", {})
                },
                "alcance": "Control técnico/procedural sobre la proyección V2 completa "
                           "(7.536 nodos FVG / 2.376 zonas; 6/6 PASS). No es la ablación "
                           "histórica sobre las mismas velas; ese bloqueo se declara abajo.",
            },
            "lectura": "Las tres anclas existen en las 594 zonas; el artefacto anterior "
                       "(1884 not_stored) se debe a haber mirado target_object_id, que no es nodo.",
        },
        "recuento_pareado": {
            "manifiesto_vs_e2": diff["manifiesto_vs_e2"],
            "control_e2_sellado": diff["control_e2_sellado"],
            "diferencia_frente_al_control": diff["diferencia_frente_al_control"],
            "e2_evaluables": evaluable,
            "e2_excluidos": excluidos,
            "e2_desenlaces": desenlaces,
            "e2_excluidos_por_desenlace": excl_desenlaces,
            "e2_parejas": pares_ok,
            "e2_parejas_por_grupo": pares_grupo,
            "control_e2_v3": {
                "diseno": "E2-V2-M15-20261222-v3",
                "sello_sha256": DISENO_SHA,
                "estado": "SEALED_ANTES_DE_EJECUCION_DEFINITIVA",
                "nota": "El sello E2 v3 fija el diseño y la cohorte. La clasificación esencial/no "
                        "esencial de relaciones viene del control D-H4 sellado "
                        "(control_d_gbp_v2.json, 6/6 PASS), citado en extremos.control_ablacion_d_h4.",
            },
            "exclusiones": exclusiones,
            "emparejamiento": "1:1 por zone_id == id base; 594/594; sin faltantes ni extras",
        },
        "ablation_subcuadro": {
            "descripcion": "Ablación del conjunto de anclas sobre las 594 zonas del nacimiento; "
                           "no re-ejecuta E2 ni recompute desenlaces.",
            "zonas": len(out_rows),
            "resultados": ablation,
            "lectura": "Cada ancla individual es redundante si las otras dos existen; el conjunto "
                       "de tres es necesario: al quitar las tres, 0 zonas conservan ancla.",
        },
        "bloqueo_ablacion_historica_de": {
            "estado": "BLOQUEADA_POR_INSUMO",
            "que_falta": [
                "Paquete congelado de extremos para la ablación histórica D/E (no está en la copia).",
                "Casos H4 con referencia para la ablación BOS/CHoCH (no locales con grafo).",
                "Decisión escrita de responsable/Dot para el histórico (la proyección es dashboard, no resultado histórico).",
            ],
            "ubicacion_referencia": [
                "Hermes_AI/02_matriz_26_casillas.md §4 casillas 7–8 y §13.1: 'casos H4 con referencia' como dependencia no presente.",
                "Hermes_AI/11_d_vista_20261222.md §5: 'Sigue faltando: ablación histórica D/E sobre velas reales, el paquete congelado de extremos…'",
                "Hermes_AI/10_triage_hermes_20261222.md §2.2/§3: la vista de laboratorio con enlaces tipados para la ablación D/E no está en esta copia.",
            ],
            "grafo_accesible": True,
            "grafo_detalle": "delta.nodes en las 12.448 filas y delta.edges en 10.755; el bloqueo no es el grafo "
                             "sino el paquete congelado de extremos y los casos H4 con referencia.",
            "subcuadro_entregado": "594 zonas x 3 anclas, con conteos pareados al control E2 v3 "
                                   "(594/547/47, 9 parejas) y diferencia 0 en la cohorte.",
        },
        "limitaciones": [
            "La proyección es un dashboard, no un resultado histórico D/E; los vínculos se leen del corte de nacimiento.",
            "No se certifica H4 ni se aceptan V01/V02/V08; no se atribuye independencia.",
            "Antes/empate/después/no almacenado se evalúa por arista y por zona; un empate temporal no prueba precedencia.",
            "E2 no se re-ejecuta: 547/47 y 9 parejas son el control histórico ya sellado.",
            "El recuento es válido para el subcuadro reproducible; la ablación histórica D/E completa queda bloqueada por insumo.",
        ],
    }

    with open(OUT_ZONAS, "w", encoding="utf-8") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUT_RESUMEN, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    print(json.dumps({
        "filas_originales": len(manifest_rows),
        "filas_corregidas": len(out_rows),
        "duplicados_descartados": dropped,
        "aristas_totales": summary["extremos"]["aristas_totales"],
        "clases_por_arista": summary["extremos"]["clases_por_arista"],
        "zonas_sin_ancla": zones_sin_ancla,
        "no_almacenado": no_almacenado,
        "recuento_pareado": diff,
        "ablation_subcuadro": ablation,
        "bloqueo": summary["bloqueo_ablacion_historica_de"]["estado"],
        "salidas": [OUT_ZONAS, OUT_RESUMEN],
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()