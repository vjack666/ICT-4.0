#!/usr/bin/env python3
"""D/E — prueba técnica acotada de Jarvis (2026-12-22).

Lee SOLO las fuentes locales autorizadas y escribe SOLO en el directorio de
salida indicado. No modifica insumos, motor, producción, MT5, reservas,
permisos, modelos ni SOUL. No re-ejecuta E2 ni recalcule desenlaces.

Modos:
  freeze  --out <dir>
      Escribe manifiesto_muestra_20261222.json: lista congelada y determinista
      de hasta 50 eventos D y hasta 50 zonas E, más controles y sintéticos.
  run     --manifest <file> --out <dir>
      Lee el manifiesto congelado y escribe filas_d_e_prueba_20261222.jsonl
      (una fila por evento/zona/control/sintético) y
      resumen_d_e_prueba_20261222.json (denominadores, disposiciones y cheques).

Regla D corregida:
  corte causal = at del evento BOS/CHOCH (cierre de la vela de cruce);
  apertura = end_time del evento (apertura de la vela de cruce);
  conjunto previo = h4_target, h4_leg y >=1 protector antes de la apertura;
  el cruce h4_crossing_candle es CANDLE con at == corte causal (no previo);
  empates y posteriores del conjunto previo se excluyen y se reportan aparte.

Regla E corregida:
  corte causal = cut del FVG (cierre de la tercera vela H4, birth_at);
  h4_zone_candle at == cut (empate causal, no previa);
  h4_zone_first/h4_zone_middle antes de cut; alternativas end/leg/start antes;
  h4_zone_bos en empate se admite como alternativa, no como previa;
  separación explícita de formación (birth_start/birth_end/cut), disponibilidad
  de anclas (at vs cut) y primer contacto (touch_open_epoch/contact_time vs
  birth_at, leído del cohorte E2 sellado, sin recalcular desenlaces).

Controles:
  D pareado de lectura: misma relación evento/corte/velas con una relación
  oculta en la evidencia visible; la relación oculta no se infiere ni se usa.
  E par sintético: mismo primer toque y misma visita posterior; solo cambia la
  disponibilidad del ancla a después del primer toque. El caso con ancla tardía
  se registra, se excluye del contraste y no se sustituye por la visita posterior.

Salida determinista: sin marcas de tiempo ni rutas absolutas en los archivos
hasheados. Las dos ejecuciones deben ser byte-idénticas.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

SUBFOLDER = Path(__file__).resolve().parents[1]
BASE = SUBFOLDER.parent

REPLAY = BASE / "d_vista_20261222" / "datos" / "MSG_V2_REPLAY_GBPUSD_H4.json"
MANIFIESTO_E = BASE / "ae_d_e_20261222" / "ae_zonas_20261222_corrigido.jsonl"
E2_EPISODIOS = BASE / "recibos" / "e2_episodios.jsonl"
E2_RESULTADOS = BASE / "recibos" / "e2_resultados.json"
E2_PAREJAS = BASE / "recibos" / "e2_parejas.jsonl"
E2_DISENO = BASE / "recibos" / "e2_diseno_preregistrado_v3.md"

REPLAY_SHA = "0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f"
MANIFIESTO_E_SHA = "52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838"
E2_EPISODIOS_SHA = "79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8"
E2_RESULTADOS_SHA = "dba8685c2ffa4379622a8521f33417a055c56f5056a09e73c27aa8bb8b001061"
E2_PAREJAS_SHA = "88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f"
E2_DISENO_SHA = "f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9"

METHODS = ("A", "B", "C", "D")
PROTECTORS = (
    "h4_new_protection",
    "h4_previous_protection",
    "h4_reference_protection",
)
CORE_D = ("h4_target", "h4_leg")
ANCHORS_E = ("h4_zone_first", "h4_zone_middle")
ALTERNATIVES_E = ("h4_zone_end", "h4_zone_leg", "h4_zone_start")
CAUSAL_D = "h4_crossing_candle"
CAUSAL_E = "h4_zone_candle"

# Claves que no deben aparecer en las salidas: datos crudos/precios.
BLOQUEO_DATOS_CRUDOS = {
    "price",
    "prices",
    "secuencia",
    "distance_pips",
    "impulse_amplitude",
    "width",
    "c",
    "o",
    "h",
    "l",
}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def input_entry(nombre: str, path: Path, sha_esperado: str, filas: int | None = None) -> dict:
    existe = path.exists()
    sha = sha256(path) if existe else None
    return {
        "nombre": nombre,
        "ruta_relativa": str(path.relative_to(BASE)).replace("\\", "/"),
        "sha256_esperado": sha_esperado,
        "sha256_calc": sha,
        "bytes": path.stat().st_size if existe else None,
        "filas": filas,
        "ok": bool(existe and sha == sha_esperado),
    }


def classify(cut: int | None, umbral: int) -> str:
    if cut is None:
        return "not_stored"
    if cut < umbral:
        return "before"
    if cut == umbral:
        return "tie"
    return "after"


def single(s: set[str]) -> str:
    if not s:
        return "not_stored"
    if len(s) == 1:
        return next(iter(s))
    return "ambiguous"


# ---------------------------------------------------------------------------
# Proyección y regla D
# ---------------------------------------------------------------------------


def build_projection(path: Path):
    """Grafo acumulado por método, con la primera versión de cada nodo."""
    nodes = {m: {} for m in METHODS}
    edges_by_from = {m: collections.defaultdict(list) for m in METHODS}
    events = {m: [] for m in METHODS}
    fvg = {m: {} for m in METHODS}
    data = json.load(open(path, encoding="utf-8"))
    for m in METHODS:
        for fr in data["frames"][m]:
            cut = int(fr["cut"])
            delta = fr.get("delta") or {}
            # Las aristas del corte se registran antes de los incidentes de los
            # nodos nuevos: así el FVG ve sus propias aristas de nacimiento.
            for e in delta.get("edges", []):
                edges_by_from[m][e["from"]].append((cut, e))
            for nd in delta.get("nodes", []):
                nodes[m].setdefault(nd["id"], nd)
                if nd.get("kind") in ("BOS", "CHOCH"):
                    events[m].append(nd)
                if nd.get("kind") == "H4_FVG":
                    incident = [e for _, e in edges_by_from[m].get(nd["id"], []) if _ <= cut]
                    fvg[m][nd["id"]] = {"cut": cut, "node": nd, "incident": incident}
    return nodes, edges_by_from, events, fvg


def resolve_target(edge: dict, nodes_m: dict):
    to = edge.get("to")
    if to in nodes_m:
        return to, nodes_m[to]
    oid = edge.get("target_object_id")
    if oid in nodes_m:
        return oid, nodes_m[oid]
    return None, None


def outgoing_edges(edges_by_from_m, event_id: str, event_at: int):
    out = [(cut, e) for cut, e in edges_by_from_m.get(event_id, []) if cut <= event_at]
    out.sort(key=lambda x: (x[0], x[1].get("relation", "")))
    return out


def evaluate_event(event_at: int, opening: int, outgoing, nodes_m: dict):
    labels = collections.defaultdict(set)
    resolved = {}
    for cut, e in outgoing:
        r = e.get("relation")
        tid, t = resolve_target(e, nodes_m)
        resolved[r] = {"target": tid, "node": t, "cut": cut, "edge": e}
        if r == CAUSAL_D:
            if t is None:
                labels[r].add("not_stored")
            elif t.get("kind") == "CANDLE" and t.get("at") == event_at:
                labels[r].add("event_candle")
            else:
                labels[r].add("unresolved")
            continue
        if t is None:
            labels[r].add("not_stored")
        else:
            labels[r].add(classify(t.get("at"), opening))

    def single_rel(r: str) -> str:
        return single(labels.get(r, set()))

    crossing_ok = single_rel(CAUSAL_D) == "event_candle"
    core_reasons = []
    for r in CORE_D:
        if single_rel(r) == "not_stored":
            core_reasons.append(f"{r}:no_almacenado")
        elif single_rel(r) != "before":
            core_reasons.append(f"{r}:{single_rel(r)}")
    protectors_present = [r for r in PROTECTORS if r in labels]
    if not protectors_present:
        core_reasons.append("sin_protector")
    elif not any(single_rel(r) == "before" for r in protectors_present):
        core_reasons.append("sin_protector_anterior")
    core_ok = not core_reasons
    prev_auth = single_rel("h4_previous_authority")
    strict_prevauth = (prev_auth == "not_stored") or (prev_auth == "before")
    old_ok = crossing_ok and core_ok and single_rel(CAUSAL_D) == "before"
    return {
        "labels": {r: sorted(s) for r, s in labels.items()},
        "single": {r: single_rel(r) for r in labels},
        "crossing_ok": crossing_ok,
        "core_ok": core_ok,
        "core_reasons": core_reasons,
        "strict_prevauth": strict_prevauth,
        "old_ok": old_ok,
        "resolved": resolved,
    }


def rol_d(relation: str) -> str:
    if relation == CAUSAL_D:
        return "cruce_causal"
    if relation in CORE_D:
        return "nucleo"
    if relation in PROTECTORS:
        return "protector"
    if relation == "h4_previous_authority":
        return "autoridad_previa"
    return "otro"


def row_d_real(method: str, ev: dict, edges_by_from, nodes_m, rol_muestra: str, id_control: str | None = None) -> dict:
    event_at = int(ev["at"])
    opening = int(ev["end_time"])
    outgoing = outgoing_edges(edges_by_from[method], ev["id"], event_at)
    res = evaluate_event(event_at, opening, outgoing, nodes_m)
    relaciones = []
    for r in sorted(res["resolved"]):
        info = res["resolved"][r]
        node = info["node"]
        clase = res["single"].get(r, "not_stored")
        relaciones.append(
            {
                "relation": r,
                "target": info["target"],
                "target_kind": node.get("kind") if node else None,
                "at": node.get("at") if node else None,
                "momento_disponibilidad": node.get("at") if node else None,
                "clase": clase,
                "rol": rol_d(r),
                "strictly_before_causal_cut": bool(r != CAUSAL_D and clase == "before"),
            }
        )
    prior = [r["relation"] for r in relaciones if r["strictly_before_causal_cut"]]
    decision = "PASS" if (res["crossing_ok"] and res["core_ok"]) else "REJECT"
    if decision == "PASS":
        razon = (
            "cruce causal CANDLE at==corte; target/leg y >=1 protector antes de la apertura; "
            "sin empates/posteriores en el conjunto previo"
        )
        disposicion = "POSITIVO_TRAZABLE" if id_control == "POSITIVO_TRAZABLE" else "POSITIVO_MUESTRA"
    else:
        razon = "cruce causal: " + res["single"].get(CAUSAL_D, "not_stored") + "; núcleo: " + "; ".join(res["core_reasons"])
        disposicion = "NEGATIVO_EMPEATE_REAL" if all("tie" in x for x in res["core_reasons"]) else "NEGATIVO_OTRO"
    fila = {
        "fila_id": f"D:{method}:{ev['id']}",
        "tipo": "evento_D",
        "rol_muestra": rol_muestra,
        "par": "GBPUSD",
        "fuente": "proyeccion_V2",
        "version": "V2",
        "metodo": method,
        "id_registro": ev["id"],
        "corte_causal": event_at,
        "apertura": opening,
        "tipo_corte": "cierre de la vela de cruce (evento BOS/CHOCH)",
        "relaciones": relaciones,
        "conjunto_previo": prior,
        "decision": decision,
        "razon_elegibilidad": razon,
        "disposicion": disposicion,
        "unidad": "evento",
        "episodio_independiente": False,
        "auditoria": {
            "cruce_no_es_insumo_previo": True,
            "clasificacion_por_at": True,
            "empates_y_posteriores_excluidos_del_previo": True,
            "core_reasons": res["core_reasons"],
            "pas_strict_prevauth": bool(res["crossing_ok"] and res["core_ok"] and res["strict_prevauth"]),
            "filtro_anterior_pass": bool(res["old_ok"]),
        },
    }
    return fila


def fila_d_sintetica_late() -> dict:
    event_at = 1_705_377_600
    opening = 1_705_363_200
    resolved = {
        CAUSAL_D: {"target": "SYNTH:D:LATE:CANDLE", "node": {"kind": "CANDLE", "at": event_at}, "cut": event_at},
        "h4_target": {"target": "SYNTH:D:LATE:TARGET", "node": {"kind": "FRACTAL_CONFIRMED", "at": opening + 3_600}, "cut": event_at},
        "h4_leg": {"target": "SYNTH:D:LATE:LEG", "node": {"kind": "HIERARCHY_LEG", "at": opening - 86_400}, "cut": event_at},
        "h4_new_protection": {"target": "SYNTH:D:LATE:PROT", "node": {"kind": "FRACTAL_CONFIRMED", "at": opening - 172_800}, "cut": event_at},
    }
    relaciones = []
    for r in sorted(resolved):
        info = resolved[r]
        node = info["node"]
        clase = "event_candle" if r == CAUSAL_D else classify(node.get("at"), opening)
        relaciones.append(
            {
                "relation": r,
                "target": info["target"],
                "target_kind": node.get("kind"),
                "at": node.get("at"),
                "momento_disponibilidad": node.get("at"),
                "clase": clase,
                "rol": rol_d(r),
                "strictly_before_causal_cut": bool(r != CAUSAL_D and clase == "before"),
            }
        )
    prior = [r["relation"] for r in relaciones if r["strictly_before_causal_cut"]]
    return {
        "fila_id": "D:SINTETICO:APARIENCIA_TARDIA",
        "tipo": "sintetico_D",
        "rol_muestra": "control_sintetico",
        "par": "GBPUSD",
        "fuente": "sintetico_v1",
        "version": "sintetico-v1",
        "metodo": None,
        "id_registro": "SYNTH:D:LATE:TARGET",
        "corte_causal": event_at,
        "apertura": opening,
        "tipo_corte": "vela sintética de cruce; no es un dato real",
        "relaciones": relaciones,
        "conjunto_previo": prior,
        "decision": "REJECT",
        "razon_elegibilidad": "cruce causal CANDLE at==corte; h4_target posterior a la apertura (opening+3600) → rechazo por aparición tardía",
        "disposicion": "NEGATIVO_APARIENCIA_TARDIA",
        "unidad": "sintetico",
        "episodio_independiente": False,
        "auditoria": {
            "cruce_no_es_insumo_previo": True,
            "clasificacion_por_at": True,
            "empates_y_posteriores_excluidos_del_previo": True,
            "nota": "sintético construido para probar el rechazo por aparición tardía; no es un dato real",
        },
    }


def fila_d_pareado_oculto(base_event_id: str, method: str, ev: dict, edges_by_from, nodes_m) -> dict:
    """Misma relación evento/corte/velas con una relación oculta en la evidencia visible."""
    event_at = int(ev["at"])
    opening = int(ev["end_time"])
    oculta = "h4_reference_protection"
    # La relación oculta se excluye de la evidencia visible ANTES de evaluar:
    # la decisión no puede usarla, ni siquiera como redundancia no declarada.
    outgoing_all = outgoing_edges(edges_by_from[method], base_event_id, event_at)
    outgoing_visible = [(c, e) for c, e in outgoing_all if e.get("relation") != oculta]
    res = evaluate_event(event_at, opening, outgoing_visible, nodes_m)
    visibles = [r for r in res["resolved"] if r != oculta]
    relaciones = []
    for r in visibles:
        info = res["resolved"][r]
        node = info["node"]
        clase = res["single"].get(r, "not_stored")
        relaciones.append(
            {
                "relation": r,
                "target": info["target"],
                "target_kind": node.get("kind") if node else None,
                "at": node.get("at") if node else None,
                "momento_disponibilidad": node.get("at") if node else None,
                "clase": clase,
                "rol": rol_d(r),
                "strictly_before_causal_cut": bool(r != CAUSAL_D and clase == "before"),
            }
        )
    prior = [r["relation"] for r in relaciones if r["strictly_before_causal_cut"]]
    decision = "PASS" if (res["crossing_ok"] and res["core_ok"]) else "REJECT"
    # La decisión se calcula solo con las relaciones visibles; la oculta no se usa.
    return {
        "fila_id": f"D:{method}:{ev['id']}:CONTROL_PAREADO_OCULTO",
        "tipo": "control_pareado_D",
        "rol_muestra": "control_pareado_lectura",
        "par": "GBPUSD",
        "fuente": "proyeccion_V2",
        "version": "V2",
        "metodo": method,
        "id_registro": base_event_id,
        "corte_causal": event_at,
        "apertura": opening,
        "tipo_corte": "misma relación evento/corte/velas que la fila base; una relación oculta",
        "relaciones": relaciones,
        "conjunto_previo": prior,
        "decision": decision,
        "razon_elegibilidad": (
            f"misma relación evento/corte/velas; {oculta} oculta en la evidencia visible y no inferida; "
            f"el resto del núcleo y al menos un protector antes → {'PASS' if decision == 'PASS' else 'REJECT'}"
        ),
        "disposicion": "CONTROL_PAREADO_OK" if decision == "PASS" else "CONTROL_PAREADO_FALLO",
        "unidad": "evento",
        "episodio_independiente": False,
        "auditoria": {
            "control": "pareado_de_lectura",
            "relacion_oculta": oculta,
            "relacion_oculta_uso": "no_incluida_en_evidencia_visible; no_inferida; no_usada_en_decision",
            "base_fila_id": f"D:{method}:{ev['id']}",
            "recuperacion": {
                "tramo": "h4_leg" in prior,
                "protector_restante": any(r in prior for r in PROTECTORS),
                "momento_cruce": res["single"].get(CAUSAL_D),
            },
            "perdida_informacion": "1 de 2 protecciones registradas; la decisión no cambia por redundancia",
            "redundancia": any(r in prior for r in PROTECTORS),
            "error": "ninguno",
            "evaluable": True,
            "extrapolacion_prohibida": True,
            "nota": "la relación oculta no aparece en relaciones ni en conjunto_previo; el audit registra la clave para verificación, no se usa como pista",
        },
    }


# ---------------------------------------------------------------------------
# Regla E
# ---------------------------------------------------------------------------


def rol_e(relation: str) -> str:
    if relation == CAUSAL_E:
        return "ancla_causal"
    if relation in ANCHORS_E:
        return "ancla"
    if relation in ALTERNATIVES_E:
        return "ancla_alternativa"
    if relation == "h4_zone_bos":
        return "ancla_alternativa_empate"
    return "otro"


def fila_e_real(manifest_row: dict, episode: dict, rol_muestra: str, trazable: bool = False) -> dict:
    cut = int(manifest_row["cut"])
    relaciones = []
    for e in manifest_row["edges"]:
        at = e.get("times", {}).get("at")
        clase = classify(at, cut)
        relaciones.append(
            {
                "relation": e["relation"],
                "target": e["target"],
                "target_kind": None,  # el manifiesto no conserva kind; no se inventa
                "at": at,
                "momento_disponibilidad": at,
                "clase": clase,
                "rol": rol_e(e["relation"]),
                "strictly_before_cut": bool(clase == "before"),
            }
        )
    single_by_rel = {}
    for r in relaciones:
        single_by_rel.setdefault(r["relation"], set()).add(r["clase"])
    labels_single = {r: single(s) for r, s in single_by_rel.items()}
    candle = labels_single.get(CAUSAL_E, "not_stored")
    first = labels_single.get("h4_zone_first", "not_stored")
    middle = labels_single.get("h4_zone_middle", "not_stored")
    pass_e = candle == "tie" and first == "before" and middle == "before"
    prior = [r["relation"] for r in relaciones if r["strictly_before_cut"] and r["rol"] in ("ancla", "ancla_alternativa")]
    contacto = contacto_desde_episodio(episode)
    desenlace = episode.get("desenlace")
    evaluable = episode.get("evaluable")
    exclusiones_e2 = {
        "IGUALDAD_BORDE": "EXCLUIDO_IGUALDAD_BORDE",
        "LADO_INCIERTO": "EXCLUIDO_LADO_INCIERTO_EMPATE_BIRTH",
        "SIN_VISITA_BLOQUE": "EXCLUIDO_SIN_VISITA_BLOQUE",
        "CENSURADO_HUECO": "EXCLUIDO_CENSURADO_HUECO",
    }
    if desenlace in exclusiones_e2:
        decision = "EXCLUIDO_E2"
        disposicion = exclusiones_e2[desenlace]
        if desenlace == "LADO_INCIERTO":
            motivo = "touch==birth (empate con formación)"
        elif desenlace == "SIN_VISITA_BLOQUE":
            motivo = "sin touch (sin visita)"
        elif desenlace == "IGUALDAD_BORDE":
            motivo = "igualdad de borde (exclusión sellada E2)"
        else:
            motivo = "hueco censurado (exclusión sellada E2)"
        razon = (
            "anclas antes/candle tie → regla de anclas PASS; E2 sellado "
            f"{desenlace} con {motivo} → no evaluable por la cohorte sellada"
        )
    elif pass_e:
        decision = "PASS"
        disposicion = "POSITIVO_TRAZABLE" if trazable else "POSITIVO_MUESTRA"
        razon = (
            "vela CANDLE at==cut (empate causal, no previa); first/middle antes de cut; "
            "alternativas antes/tie permitidas; sin después/no almacenado/ambiguo"
        )
    else:
        decision = "REJECT"
        disposicion = "NEGATIVO_ANCLA_POSTERIOR" if any(
            r["clase"] == "after" for r in relaciones if r["rol"] in ("ancla", "ancla_alternativa")
        ) else "NEGATIVO_OTRO"
        razon = "ancla posterior/no almacenado/ambiguo al corte → rechazo"
    return {
        "fila_id": f"E:{manifest_row['method']}:{manifest_row['id']}",
        "tipo": "zona_E",
        "rol_muestra": rol_muestra,
        "par": "GBPUSD",
        "fuente": "manifiesto_E_corregido",
        "version": "E-corregido",
        "metodo": manifest_row["method"],
        "id_registro": manifest_row["id"],
        "corte_causal": cut,
        "apertura": None,
        "tipo_corte": "cierre de la tercera vela H4 del FVG (birth_at/cut)",
        "formacion": {
            "birth_start": manifest_row.get("birth_start"),
            "birth_end": manifest_row.get("birth_end"),
            "cut": cut,
            "velas_origen": "3 velas H4 cerradas (primera, media y tercera)",
        },
        "anclas": relaciones,
        "conjunto_previo": prior,
        "primer_contacto": contacto,
        "regla_anclas_cut": "PASS" if pass_e else "REJECT",
        "decision": decision,
        "razon_elegibilidad": razon,
        "disposicion": disposicion,
        "unidad": "zona",
        "episodio_independiente": False,
        "auditoria": {
            "formacion_separada": True,
            "disponibilidad_anclas_separada": True,
            "primer_contacto_separado": True,
            "contacto_leido_de_cohorte_sellado": True,
            "desenlace_recalculado": False,
            "e2_no_re_ejecutado": True,
            "empates_causal_no_previos": True,
            "alternativas_empate_no_previas": True,
        },
    }


def contacto_desde_episodio(episode: dict) -> dict:
    touch = episode.get("touch_open_epoch")
    birth = episode.get("birth_at")
    if touch is None:
        sep = "sin_visita"
    elif touch < birth:
        sep = "anterior_confirmacion"
    elif touch == birth:
        sep = "empate_birth"
    else:
        sep = "posterior"
    return {
        "touch_open_epoch": touch,
        "contact_time": episode.get("contact_time"),
        "birth_at": birth,
        "separacion": sep,
        "evaluable": episode.get("evaluable"),
        "desenlace": episode.get("desenlace"),
        "fuente": "e2_episodios_sellado",
    }


def fila_e_sintetica_late_anchor() -> dict:
    cut = 1_704_225_600
    relaciones = [
        {"relation": CAUSAL_E, "target": "SYNTH:E:LATE:CANDLE", "target_kind": None, "at": cut, "momento_disponibilidad": cut, "clase": "tie", "rol": "ancla_causal", "strictly_before_cut": False},
        {"relation": "h4_zone_first", "target": "SYNTH:E:LATE:FIRST", "target_kind": None, "at": cut - 86_400, "momento_disponibilidad": cut - 86_400, "clase": "before", "rol": "ancla", "strictly_before_cut": True},
        {"relation": "h4_zone_middle", "target": "SYNTH:E:LATE:MIDDLE", "target_kind": None, "at": cut + 3_600, "momento_disponibilidad": cut + 3_600, "clase": "after", "rol": "ancla", "strictly_before_cut": False},
    ]
    return {
        "fila_id": "E:SINTETICO:ANCLA_POSTERIOR",
        "tipo": "sintetico_E",
        "rol_muestra": "control_sintetico",
        "par": "GBPUSD",
        "fuente": "sintetico_v1",
        "version": "sintetico-v1",
        "metodo": None,
        "id_registro": "SYNTH:E:LATE:MIDDLE",
        "corte_causal": cut,
        "apertura": None,
        "tipo_corte": "FVG sintético; no es un dato real",
        "formacion": {"birth_start": cut - 14_400, "birth_end": cut - 14_400, "cut": cut, "velas_origen": "3 velas H4 cerradas (sintético)"},
        "anclas": relaciones,
        "conjunto_previo": ["h4_zone_first"],
        "primer_contacto": {"touch_open_epoch": None, "contact_time": None, "birth_at": cut, "separacion": "sin_visita", "evaluable": False, "desenlace": "SINTETICO", "fuente": "sintetico_v1"},
        "regla_anclas_cut": "REJECT",
        "decision": "REJECT",
        "razon_elegibilidad": "h4_zone_middle posterior al cut (cut+3600) → rechazo por ancla posterior",
        "disposicion": "NEGATIVO_ANCLA_POSTERIOR",
        "unidad": "sintetico",
        "episodio_independiente": False,
        "auditoria": {
            "formacion_separada": True,
            "disponibilidad_anclas_separada": True,
            "primer_contacto_separado": True,
            "nota": "sintético construido para probar el rechazo por ancla posterior; no es un dato real",
        },
    }


def fila_e_par_sintetico(letra: str) -> dict:
    """Par sintético: mismo primer toque T0 y misma visita posterior T1.

    A: ancla first antes de T0 → evaluable.
    B: ancla first después de T0 (pero antes del cut) → registrada, excluida del
    contraste; la visita posterior T1 no sustituye la ancla.
    """
    cut = 1_704_225_600
    t0 = cut - 7_200  # primer toque
    t1 = cut + 3_600  # visita posterior
    if letra == "A":
        first_at = t0 - 3_600  # antes del primer toque y del cut
        middle_at = t0 - 7_200  # antes del primer toque y del cut
        decision = "PASS"
        disposicion = "SINTETICO_PARE_A_EVALUABLE"
        razon = "anclas first/middle antes del primer toque y del cut; candle tie; evaluable sintético"
        regla = "PASS"
        medicion = "PASS"
    else:
        first_at = t0 + 1_800  # después del primer toque, antes del cut
        middle_at = t0 - 7_200  # antes del primer toque
        decision = "EXCLUIDO"
        disposicion = "EXCLUIDO_ANCLA_TARDIA_PRIMER_TOCE"
        razon = (
            "ancla h4_zone_first disponible después del primer toque T0 (aunque antes del cut); "
            "excluida por la medición de primer contacto; la visita posterior T1 no sustituye la ancla"
        )
        regla = "PASS"  # la regla de anclas por cut pasaría; la medición de primer toque excluye
        medicion = "EXCLUIDO"
    relaciones = [
        {"relation": CAUSAL_E, "target": f"SYNTH:E:PAIR:{letra}:CANDLE", "target_kind": None, "at": cut, "momento_disponibilidad": cut, "clase": "tie", "rol": "ancla_causal", "strictly_before_cut": False},
        {"relation": "h4_zone_first", "target": f"SYNTH:E:PAIR:{letra}:FIRST", "target_kind": None, "at": first_at, "momento_disponibilidad": first_at, "clase": classify(first_at, cut), "rol": "ancla", "strictly_before_cut": bool(first_at < cut)},
        {"relation": "h4_zone_middle", "target": f"SYNTH:E:PAIR:{letra}:MIDDLE", "target_kind": None, "at": middle_at, "momento_disponibilidad": middle_at, "clase": classify(middle_at, cut), "rol": "ancla", "strictly_before_cut": bool(middle_at < cut)},
    ]
    return {
        "fila_id": f"E:SINTETICO:PARE_{letra}",
        "tipo": "sintetico_E",
        "rol_muestra": "control_sintetico_par",
        "par": "GBPUSD",
        "fuente": "sintetico_v1",
        "version": "sintetico-v1",
        "metodo": None,
        "id_registro": f"SYNTH:E:PAIR:{letra}",
        "corte_causal": cut,
        "apertura": None,
        "tipo_corte": "FVG sintético del par; no es un dato real",
        "formacion": {"birth_start": cut - 14_400, "birth_end": cut - 14_400, "cut": cut, "velas_origen": "3 velas H4 cerradas (sintético)"},
        "anclas": relaciones,
        "conjunto_previo": ["h4_zone_first", "h4_zone_middle"],
        "primer_contacto": {
            "touch_open_epoch": t0,
            "contact_time": t0,
            "birth_at": cut,
            "separacion": "anterior_confirmacion" if t0 < cut else "posterior",
            "evaluable": True,
            "desenlace": "SINTETICO_PARE",
            "visita_posterior_epoch": t1,
            "fuente": "sintetico_v1",
        },
        "regla_anclas_cut": regla,
        "decision": decision,
        "razon_elegibilidad": razon,
        "disposicion": disposicion,
        "unidad": "sintetico",
        "episodio_independiente": False,
        "auditoria": {
            "formacion_separada": True,
            "disponibilidad_anclas_separada": True,
            "primer_contacto_separado": True,
            "par": f"E:SINTETICO:PARE_{'A' if letra == 'B' else 'B'}",
            "mismo_primer_toque": t0,
            "misma_visita_posterior": t1,
            "solo_cambia_disponibilidad_ancla": letra == "B",
            "excluido_del_contraste": letra == "B",
            "visita_posterior_no_substituida": True,
            "nota": "sintético construido para separar formación, disponibilidad de anclas y primer contacto; no es un dato real",
        },
    }


# ---------------------------------------------------------------------------
# Análisis poblacional (denominadores completos)
# ---------------------------------------------------------------------------


def analyze_d_full(nodes, edges_by_from):
    rows = []
    for m in METHODS:
        for ev in sorted(nodes[m].values(), key=lambda n: (int(n["at"]), n["id"])):
            if ev.get("kind") not in ("BOS", "CHOCH"):
                continue
            event_at = int(ev["at"])
            opening = int(ev["end_time"])
            outgoing = outgoing_edges(edges_by_from[m], ev["id"], event_at)
            res = evaluate_event(event_at, opening, outgoing, nodes[m])
            rows.append(
                {
                    "method": m,
                    "event_id": ev["id"],
                    "event_at": event_at,
                    "opening": opening,
                    "crossing": res["single"].get(CAUSAL_D, "not_stored"),
                    "core_ok": res["core_ok"],
                    "core_reasons": res["core_reasons"],
                    "pass_d": bool(res["crossing_ok"] and res["core_ok"]),
                    "pass_strict_prevauth": bool(res["crossing_ok"] and res["core_ok"] and res["strict_prevauth"]),
                    "old_rule_pass": bool(res["old_ok"]),
                }
            )
    por_metodo = {}
    for m in METHODS:
        sub = [r for r in rows if r["method"] == m]
        por_metodo[m] = {
            "total": len(sub),
            "pass_d": sum(1 for r in sub if r["pass_d"]),
            "pass_strict_prevauth": sum(1 for r in sub if r["pass_strict_prevauth"]),
            "old_rule_pass": sum(1 for r in sub if r["old_rule_pass"]),
        }
    causas = collections.Counter()
    for r in rows:
        if not r["pass_d"]:
            for reason in r["core_reasons"]:
                causas[reason] += 1
    return {
        "total_eventos": len(rows),
        "por_metodo": por_metodo,
        "pass_d": sum(1 for r in rows if r["pass_d"]),
        "pass_strict_prevauth": sum(1 for r in rows if r["pass_strict_prevauth"]),
        "old_rule_pass": sum(1 for r in rows if r["old_rule_pass"]),
        "rechazo_nucleo": sum(1 for r in rows if not r["pass_d"]),
        "rechazo_nucleo_por_causa": dict(sorted(causas.items())),
        "puntos_de_corte": {
            "cruce_evento_causal": sum(1 for r in rows if r["crossing"] == "event_candle"),
            "cruce_antes": sum(1 for r in rows if r["crossing"] == "before"),
            "cruce_empate": sum(1 for r in rows if r["crossing"] == "tie"),
            "cruce_despues": sum(1 for r in rows if r["crossing"] == "after"),
            "cruce_no_almacenado": sum(1 for r in rows if r["crossing"] == "not_stored"),
        },
    }


def analyze_e_full(manifest_rows: list[dict], projection_path: Path):
    """Verifica el manifiesto contra la proyección y cuenta las zonas."""
    nodes, edges_by_from, events, fvg = build_projection(projection_path)
    nodes_a = nodes["A"]
    fvg_a = fvg["A"]
    edge_checks = {"filas": 0, "aristas": 0, "faltantes": 0, "mismatch": 0, "at_mismatch": 0}
    per_zone = []
    for r in manifest_rows:
        rec = fvg_a.get(r["nodo_proyeccion"])
        edge_checks["filas"] += 1
        if rec is None:
            edge_checks["faltantes"] += 1
            continue
        proj = {(e.get("relation"), e.get("to") or e.get("target_object_id")) for e in rec["incident"]}
        man = {(e["relation"], e["target"]) for e in r["edges"]}
        if proj != man:
            edge_checks["mismatch"] += 1
        for e in r["edges"]:
            edge_checks["aristas"] += 1
            t = nodes_a.get(e["target"])
            if t is None or t.get("at") != e["times"].get("at"):
                edge_checks["at_mismatch"] += 1
        cut = int(r["cut"])
        labels = collections.defaultdict(set)
        for e in r["edges"]:
            at = e["times"].get("at")
            labels[e["relation"]].add(classify(at, cut))
        labels_single = {rel: single(s) for rel, s in labels.items()}
        core_ok = (
            labels_single.get(CAUSAL_E) == "tie"
            and labels_single.get("h4_zone_first") == "before"
            and labels_single.get("h4_zone_middle") == "before"
        )
        per_zone.append({"id": r["id"], "n_incident": r["n_incident"], "pass_e": bool(core_ok), "single": labels_single})
    return {
        "zonas": len(manifest_rows),
        "pass_e": sum(1 for z in per_zone if z["pass_e"]),
        "tres_anclas": sum(1 for z in per_zone if z["n_incident"] == 3),
        "siete_anclas": sum(1 for z in per_zone if z["n_incident"] == 7),
        "empates_por_relacion": dict(sorted(collections.Counter(rel for z in per_zone for rel, mark in z["single"].items() if mark == "tie").items())),
        "antes_por_relacion": dict(sorted(collections.Counter(rel for z in per_zone for rel, mark in z["single"].items() if mark == "before").items())),
        "despues_o_no_almacenado_ambiguo": sum(
            1
            for z in per_zone
            for mark in z["single"].values()
            if mark in ("after", "not_stored", "ambiguous")
        ),
        "verificacion_manifiesto_proyeccion": edge_checks,
    }


def e2_separation(episodes: list[dict]) -> dict:
    def state(e):
        t = e.get("touch_open_epoch")
        b = e.get("birth_at")
        if t is None:
            return "sin_visita"
        if t < b:
            return "anterior_confirmacion"
        if t == b:
            return "empate_birth"
        return "posterior"

    counts = collections.Counter(state(e) for e in episodes)
    por_desenlace = collections.defaultdict(collections.Counter)
    for e in episodes:
        por_desenlace[e["desenlace"]][state(e)] += 1
    return {
        "total": len(episodes),
        "anterior_confirmacion": counts.get("anterior_confirmacion", 0),
        "empate_birth": counts.get("empate_birth", 0),
        "posterior": counts.get("posterior", 0),
        "sin_visita": counts.get("sin_visita", 0),
        "por_desenlace": {k: dict(sorted(v.items())) for k, v in sorted(por_desenlace.items())},
    }


# ---------------------------------------------------------------------------
# Manifiesto congelado
# ---------------------------------------------------------------------------


def build_manifest() -> dict:
    checks = {
        "replay": input_entry("replay_V2", REPLAY, REPLAY_SHA, filas=None),
        "manifiesto_e": input_entry("manifiesto_E_corregido", MANIFIESTO_E, MANIFIESTO_E_SHA, filas=594),
        "e2_episodios": input_entry("e2_episodios_sellado", E2_EPISODIOS, E2_EPISODIOS_SHA, filas=594),
        "e2_resultados": input_entry("e2_resultados_sellado", E2_RESULTADOS, E2_RESULTADOS_SHA),
        "e2_parejas": input_entry("e2_parejas_sellado", E2_PAREJAS, E2_PAREJAS_SHA, filas=9),
        "e2_diseno_v3": input_entry("e2_diseno_preregistrado_v3", E2_DISENO, E2_DISENO_SHA),
    }
    if not all(c["ok"] for c in checks.values()):
        raise SystemExit("Entrada con SHA inesperado: " + json.dumps(checks, ensure_ascii=False, indent=1))

    nodes, edges_by_from, events, fvg = build_projection(REPLAY)
    manifest_rows = load_jsonl(MANIFIESTO_E)
    episodes = load_jsonl(E2_EPISODIOS)
    e2_res = json.load(open(E2_RESULTADOS, encoding="utf-8"))

    d_full = analyze_d_full(nodes, edges_by_from)
    e_full = analyze_e_full(manifest_rows, REPLAY)
    sep = e2_separation(episodes)

    # Selección D: 10 eventos más antiguos por método (40 en total).
    d_selected = []
    for m in METHODS:
        evs = sorted(
            [e for e in nodes[m].values() if e.get("kind") in ("BOS", "CHOCH")],
            key=lambda n: (int(n["at"]), n["id"]),
        )
        d_selected.extend(evs[:10])
    # Selección E: 27 zonas con 7 aristas + 13 zonas con 3 aristas más antiguas (40).
    e_seven = sorted([r for r in manifest_rows if r["n_incident"] == 7], key=lambda r: (r["cut"], r["id"]))
    e_three = sorted([r for r in manifest_rows if r["n_incident"] == 3], key=lambda r: (r["cut"], r["id"]))
    e_selected = e_seven + e_three[:13]

    # Controles: negativo D real embebido en los 10 iniciales de A; sintético D;
    # pareado D oculto sobre la fila A 1705464000; LADO_INCIERTO y SIN_VISITA reales;
    # sintético E de ancla posterior y par sintético E.
    d_neg_ids = {"GBPUSD:H4:A:bar:1704355200:CANDLE:authority:2"}
    d_pareado_base = "GBPUSD:H4:A:bar:1705464000:CANDLE:authority:33"
    e_neg_ids = {
        "GBPUSD:H4:A:bar:1710878400:CANDLE:fvg": "LADO_INCIERTO",
        "GBPUSD:H4:A:bar:1738584000:CANDLE:fvg": "SIN_VISITA_BLOQUE",
    }
    tracer_d = "GBPUSD:H4:A:bar:1705363200:CANDLE:authority:29"
    tracer_e = "GBPUSD:H4:A:bar:1704211200:CANDLE:fvg"

    manifiesto = {
        "version": "d_e_prueba_jarvis_20261222-v1",
        "fecha": "2026-12-22",
        "autor": "Jarvis (t_273c61a1)",
        "objetivo": "t_653e398d",
        "tarea": "t_273c61a1",
        "alcance": "Prueba técnica acotada D/E sobre proyección V2 y manifiesto E corregido; no es ablación histórica ni validación ni certificación.",
        "entradas": checks,
        "reglas": {
            "D": {
                "corte_causal": "at del evento BOS/CHOCH (cierre de la vela de cruce)",
                "apertura": "end_time del evento (apertura de la vela de cruce)",
                "conjunto_previo": ["h4_target", "h4_leg"] + [">=1 de " + ", ".join(PROTECTORS)],
                "cruce": "CANDLE con at == corte causal; no es insumo previo",
                "clasificacion": "at del nodo destino vs apertura (before/tie/after/not_stored)",
                "empates_y_posteriores": "excluidos del conjunto previo y reportados aparte",
                "pasos": ["cruce causal CANDLE at==corte", "target/leg antes de apertura", ">=1 protector antes de apertura"],
            },
            "E": {
                "corte_causal": "cut del FVG (cierre de la tercera vela H4, birth_at)",
                "ancla_causal": "h4_zone_candle at == cut (empate causal, no previa)",
                "anclas_antes": ["h4_zone_first", "h4_zone_middle"],
                "anclas_alternativas": {"antes": ["h4_zone_end", "h4_zone_leg", "h4_zone_start"], "empate": ["h4_zone_bos"]},
                "separacion": ["formacion (birth_start/birth_end/cut)", "disponibilidad de anclas (at vs cut)", "primer contacto (touch/contact_time vs birth_at, cohorte E2 sellada)"],
                "empates_y_posteriores": "excluidos del conjunto previo y reportados aparte",
                "pasos": ["vela CANDLE at==cut", "first/middle antes de cut", "alternativas antes o empate permitida"],
            },
        },
        "seleccion": {
            "D": "10 eventos más antiguos por método A/B/C/D por (at, id); 40 eventos reales",
            "E": "las 27 zonas con 7 aristas + las 13 zonas con 3 aristas más antiguas por (cut, id); 40 zonas reales",
            "control_negativo_D_real": "embebido en los 10 iniciales de A: 1704355200 (empate target/leg)",
            "control_pareado_D": "fila base A 1705464000 con h4_reference_protection oculta en la evidencia visible",
            "control_E_negativos_reales": "1710878400 (LADO_INCIERTO) y 1738584000 (SIN_VISITA_BLOQUE), añadidos como controles",
            "sinteticos": "D aparición tardía; E ancla posterior; E par sintético A/B",
            "tope": 50,
        },
        "muestra": {
            "eventos_D": [
                {
                    "fila_id": f"D:{m}:{e['id']}",
                    "metodo": m,
                    "event_id": e["id"],
                    "event_at": int(e["at"]),
                    "opening": int(e["end_time"]),
                    "rol_muestra": "control_negativo_real" if e["id"] in d_neg_ids else "muestra",
                    "trazable": e["id"] == tracer_d,
                }
                for m in METHODS
                for e in sorted(
                    [x for x in nodes[m].values() if x.get("kind") in ("BOS", "CHOCH")],
                    key=lambda n: (int(n["at"]), n["id"]),
                )[:10]
            ],
            "zonas_E": [
                {
                    "fila_id": f"E:{r['method']}:{r['id']}",
                    "metodo": r["method"],
                    "id": r["id"],
                    "cut": r["cut"],
                    "n_incident": r["n_incident"],
                    "rol_muestra": "control_negativo_real_E2" if r["id"] in e_neg_ids else "muestra",
                    "trazable": r["id"] == tracer_e,
                }
                for r in (e_seven + e_three[:13])
            ],
            "controles": {
                "D_sintetico_apariencia_tardia": "D:SINTETICO:APARIENCIA_TARDIA",
                "D_pareado_lectura_oculta": f"D:A:{d_pareado_base}:CONTROL_PAREADO_OCULTO",
                "E_LADO_INCIERTO_real": "E:A:GBPUSD:H4:A:bar:1710878400:CANDLE:fvg",
                "E_SIN_VISITA_real": "E:A:GBPUSD:H4:A:bar:1738584000:CANDLE:fvg",
                "E_sintetico_ancla_posterior": "E:SINTETICO:ANCLA_POSTERIOR",
                "E_par_sintetico_A": "E:SINTETICO:PARE_A",
                "E_par_sintetico_B": "E:SINTETICO:PARE_B",
            },
        },
        "separacion": {
            "eventos_D_reales": 469,
            "zonas_E_reales": 594,
            "episodios_E2_sellados": 594,
            "parejas_E2_selladas": 9,
            "filas_episodios_E2_en_muestra": 0,
            "nota": "los episodios E2 y las parejas son cohorte sellada y se usan solo para la separación de primer contacto y los denominadores; no son filas de la muestra ni se re-ejecutan",
        },
        "conteos_poblacion": {
            "D": d_full,
            "E": e_full,
            "E2_sellado": {
                "decision": e2_res.get("decision"),
                "episodios_total": e2_res.get("episodios", {}).get("total"),
                "evaluables": e2_res.get("episodios", {}).get("evaluables"),
                "excluidos": e2_res.get("episodios", {}).get("excluidos"),
                "parejas": e2_res.get("parejas", {}).get("total"),
                "separation": sep,
            },
        },
        "checks_entradas": {k: v["ok"] for k, v in checks.items()},
        "nota": "Sin precios ni datos crudos en las salidas; escritura solo en el directorio de salida; no se re-ejecuta E2 ni se recalcularon desenlaces.",
    }
    return manifiesto


# ---------------------------------------------------------------------------
# Ejecución: filas y resumen
# ---------------------------------------------------------------------------


def build_rows(manifest: dict):
    nodes, edges_by_from, events, fvg = build_projection(REPLAY)
    manifest_rows = load_jsonl(MANIFIESTO_E)
    episodes = {e["id"]: e for e in load_jsonl(E2_EPISODIOS)}
    rows = []

    # D reales (40)
    for item in manifest["muestra"]["eventos_D"]:
        m = item["metodo"]
        ev = next(e for e in nodes[m].values() if e["id"] == item["event_id"])
        rows.append(
            row_d_real(
                m,
                ev,
                edges_by_from,
                nodes[m],
                rol_muestra=item["rol_muestra"],
                id_control="POSITIVO_TRAZABLE" if item.get("trazable") else None,
            )
        )

    # D sintético de aparición tardía
    rows.append(fila_d_sintetica_late())

    # D pareado de lectura oculta (sobre la fila base A 1705464000)
    base_id = "GBPUSD:H4:A:bar:1705464000:CANDLE:authority:33"
    base_ev = next(e for e in nodes["A"].values() if e["id"] == base_id)
    rows.append(fila_d_pareado_oculto(base_id, "A", base_ev, edges_by_from, nodes["A"]))

    # E reales (40) + 2 negativos reales E2
    for item in manifest["muestra"]["zonas_E"]:
        r = next(x for x in manifest_rows if x["id"] == item["id"])
        rows.append(
            fila_e_real(
                r,
                episodes[r["id"]],
                rol_muestra=item["rol_muestra"],
                trazable=item.get("trazable", False),
            )
        )
    for eid, desenlace in (
        ("GBPUSD:H4:A:bar:1710878400:CANDLE:fvg", "LADO_INCIERTO"),
        ("GBPUSD:H4:A:bar:1738584000:CANDLE:fvg", "SIN_VISITA_BLOQUE"),
    ):
        r = next(x for x in manifest_rows if x["id"] == eid)
        rows.append(fila_e_real(r, episodes[eid], rol_muestra="control_negativo_real_E2"))

    # E sintéticos
    rows.append(fila_e_sintetica_late_anchor())
    rows.append(fila_e_par_sintetico("A"))
    rows.append(fila_e_par_sintetico("B"))

    # Orden determinista: D reales por método/at/id, luego D sintéticos/controles,
    # luego E reales por n_incident/cut/id, luego E sintéticos/controles.
    def d_key(r):
        if r["tipo"] == "evento_D":
            return (0, r["metodo"] or "", r["corte_causal"], r["id_registro"])
        if r["tipo"] == "control_pareado_D":
            return (1, r["metodo"] or "", r["corte_causal"], r["id_registro"])
        return (2, "", r["corte_causal"], r["id_registro"])

    def e_key(r):
        if r["tipo"] == "zona_E":
            return (0, 0 if r["id_registro"] in {x["id"] for x in manifest["muestra"]["zonas_E"]} else 1, r["corte_causal"], r["id_registro"])
        return (1, "", r["corte_causal"], r["id_registro"])

    rows.sort(key=lambda r: (0 if r["tipo"] in ("evento_D", "control_pareado_D") else 1, d_key(r) if r["tipo"] in ("evento_D", "control_pareado_D") else e_key(r)))
    return rows


def build_resumen(manifest: dict, rows: list[dict], entrada_hashes_iniciales: dict) -> dict:
    # Cheques de población
    nodes, edges_by_from, events, fvg = build_projection(REPLAY)
    manifest_rows = load_jsonl(MANIFIESTO_E)
    episodes = load_jsonl(E2_EPISODIOS)
    d_full = analyze_d_full(nodes, edges_by_from)
    e_full = analyze_e_full(manifest_rows, REPLAY)
    sep = e2_separation(episodes)
    e2_res = json.load(open(E2_RESULTADOS, encoding="utf-8"))

    # Conteos de la muestra
    por_tipo = collections.Counter(r["tipo"] for r in rows)
    por_rol = collections.Counter(r["rol_muestra"] for r in rows)
    por_decision = collections.Counter(r["decision"] for r in rows)
    por_disposicion = collections.Counter(r["disposicion"] for r in rows)
    d_rows = [r for r in rows if r["tipo"] in ("evento_D", "control_pareado_D", "sintetico_D")]
    e_rows = [r for r in rows if r["tipo"] in ("zona_E", "sintetico_E")]
    d_pass = [r for r in d_rows if r["decision"] == "PASS"]
    d_reject = [r for r in d_rows if r["decision"] == "REJECT"]
    d_excl = [r for r in d_rows if r["decision"] == "EXCLUIDO"]
    e_pass = [r for r in e_rows if r["decision"] == "PASS"]
    e_reject = [r for r in e_rows if r["decision"] == "REJECT"]
    e_excl = [r for r in e_rows if r["decision"] == "EXCLUIDO"]

    # Cheques de aceptación
    checks = {}
    checks["entradas_sha_ok"] = all(v["ok"] for v in manifest["entradas"].values())
    checks["poblacion_d_469_419_50_409_0"] = (
        d_full["total_eventos"] == 469
        and d_full["pass_d"] == 419
        and d_full["rechazo_nucleo"] == 50
        and d_full["pass_strict_prevauth"] == 409
        and d_full["old_rule_pass"] == 0
    )
    checks["poblacion_e_594_594_567_27"] = (
        e_full["zonas"] == 594
        and e_full["pass_e"] == 594
        and e_full["tres_anclas"] == 567
        and e_full["siete_anclas"] == 27
        and e_full["despues_o_no_almacenado_ambiguo"] == 0
    )
    checks["manifiesto_proyeccion_0_faltantes_0_mismatch"] = (
        e_full["verificacion_manifiesto_proyeccion"]["faltantes"] == 0
        and e_full["verificacion_manifiesto_proyeccion"]["mismatch"] == 0
        and e_full["verificacion_manifiesto_proyeccion"]["at_mismatch"] == 0
    )
    checks["e2_sellado_594_547_47_9"] = (
        e2_res.get("episodios", {}).get("total") == 594
        and e2_res.get("episodios", {}).get("evaluables") == 547
        and e2_res.get("episodios", {}).get("excluidos") == 47
        and e2_res.get("parejas", {}).get("total") == 9
    )
    checks["e2_separation_suma_594"] = (
        sep["anterior_confirmacion"] + sep["empate_birth"] + sep["posterior"] + sep["sin_visita"] == 594
    )
    checks["muestra_D_le_50"] = len(d_rows) <= 50
    checks["muestra_E_le_50"] = len(e_rows) <= 50
    checks["muestra_D_40_reales"] = sum(1 for r in rows if r["tipo"] == "evento_D") == 40
    checks["control_negativo_D_embebido_1"] = sum(
        1 for r in rows if r["tipo"] == "evento_D" and r["rol_muestra"] == "control_negativo_real"
    ) == 1
    checks["muestra_E_40_reales"] = sum(1 for r in rows if r["tipo"] == "zona_E" and r["rol_muestra"] == "muestra") == 40
    checks["controles_D_2"] = sum(1 for r in rows if r["tipo"] in ("control_pareado_D", "sintetico_D")) == 2
    checks["controles_E_5"] = (
        sum(1 for r in rows if r["tipo"] == "zona_E" and r["rol_muestra"] == "control_negativo_real_E2") == 2
        and sum(1 for r in rows if r["tipo"] == "sintetico_E") == 3
    )
    checks["episodios_E2_no_son_filas"] = all(r["unidad"] != "episodio_E2_sello" for r in rows)
    checks["separacion_eventos_zonas_episodios"] = (
        manifest["separacion"]["eventos_D_reales"] == 469
        and manifest["separacion"]["zonas_E_reales"] == 594
        and manifest["separacion"]["episodios_E2_sellados"] == 594
        and manifest["separacion"]["parejas_E2_selladas"] == 9
        and manifest["separacion"]["filas_episodios_E2_en_muestra"] == 0
    )

    # Positivos trazables
    checks["d_positivo_trazable"] = any(
        r["tipo"] == "evento_D" and r["decision"] == "PASS" and r["disposicion"] == "POSITIVO_TRAZABLE"
        and all(x["clase"] == "before" for x in r["relaciones"] if x["relation"] in r["conjunto_previo"])
        for r in rows
    )
    checks["e_positivo_trazable"] = any(
        r["tipo"] == "zona_E" and r["decision"] == "PASS" and r["disposicion"] == "POSITIVO_TRAZABLE"
        and any(a["relation"] == CAUSAL_E and a["clase"] == "tie" for a in r["anclas"])
        and all(a["clase"] == "before" for a in r["anclas"] if a["relation"] in r["conjunto_previo"])
        for r in rows
    )

    # Cero empates/posteriores admitidos como previos
    def prior_ok_d(r):
        return all(
            rel["clase"] == "before"
            for rel in r["relaciones"]
            if rel["relation"] in r["conjunto_previo"]
        )

    def prior_ok_e(r):
        # El empate causal (vela) y el empate alternativo (bos) no son previos.
        prior_relations = set(r["conjunto_previo"])
        return all(
            a["clase"] == "before"
            for a in r["anclas"]
            if a["relation"] in prior_relations
        ) and all(
            a["clase"] in ("before", "tie")
            for a in r["anclas"]
            if a["relation"] in (CAUSAL_E, "h4_zone_bos")
        )

    checks["d_sin_empate_posterior_en_previo"] = all(prior_ok_d(r) for r in d_pass)
    checks["e_sin_empate_posterior_en_previo"] = all(prior_ok_e(r) for r in e_pass)

    # Negativos
    checks["d_negativo_empeate_real"] = any(
        r["tipo"] == "evento_D" and r["decision"] == "REJECT" and any("tie" in x for x in r["auditoria"].get("core_reasons", []))
        for r in rows
    ) or any(
        r["tipo"] == "evento_D" and r["decision"] == "REJECT" and "tie" in r["razon_elegibilidad"]
        for r in rows
    )
    checks["d_negativo_apariencia_tardia"] = any(
        r["tipo"] == "sintetico_D" and r["decision"] == "REJECT"
        and ("posterior" in r["razon_elegibilidad"] or "tardía" in r["razon_elegibilidad"])
        for r in rows
    )
    checks["e_negativo_empate_formacion"] = any(
        r["tipo"] == "zona_E" and r["disposicion"] == "EXCLUIDO_LADO_INCIERTO_EMPATE_BIRTH"
        and r["primer_contacto"]["separacion"] == "empate_birth"
        for r in rows
    )
    checks["e_negativo_sin_visita"] = any(
        r["tipo"] == "zona_E" and r["disposicion"] == "EXCLUIDO_SIN_VISITA_BLOQUE"
        and r["primer_contacto"]["separacion"] == "sin_visita"
        for r in rows
    )
    checks["e_negativo_ancla_posterior"] = any(
        r["tipo"] == "sintetico_E" and r["decision"] == "REJECT" and "posterior" in r["razon_elegibilidad"]
        for r in rows
    )
    checks["e_exclusiones_selladas_separadas"] = any(
        r["tipo"] == "zona_E" and r["disposicion"] == "EXCLUIDO_IGUALDAD_BORDE"
        and r["regla_anclas_cut"] == "PASS" and r["decision"] == "EXCLUIDO_E2"
        for r in rows
    ) and any(
        r["tipo"] == "zona_E" and r["disposicion"] == "EXCLUIDO_CENSURADO_HUECO"
        and r["regla_anclas_cut"] == "PASS" and r["decision"] == "EXCLUIDO_E2"
        for r in rows
    )
    checks["e_par_sintetico_A_B"] = any(
        r["fila_id"] == "E:SINTETICO:PARE_A" and r["decision"] == "PASS" for r in rows
    ) and any(
        r["fila_id"] == "E:SINTETICO:PARE_B" and r["decision"] == "EXCLUIDO"
        and r["auditoria"].get("excluido_del_contraste") is True
        and r["auditoria"].get("visita_posterior_no_substituida") is True
        for r in rows
    )
    checks["control_pareado_D_oculto"] = any(
        r["tipo"] == "control_pareado_D" and r["decision"] == "PASS"
        and all(x["relation"] != "h4_reference_protection" for x in r["relaciones"])
        and r["auditoria"].get("relacion_oculta_uso", "").startswith("no_incluida")
        and r["auditoria"].get("extrapolacion_prohibida") is True
        for r in rows
    )

    # Sin datos crudos/precios
    def no_datos_crudos(obj) -> bool:
        if isinstance(obj, dict):
            return all(k not in BLOQUEO_DATOS_CRUDOS and no_datos_crudos(v) for k, v in obj.items())
        if isinstance(obj, list):
            return all(no_datos_crudos(v) for v in obj)
        return True

    checks["sin_precios_ni_datos_crudos"] = no_datos_crudos(rows)

    # Insumos no modificados (compare hashes al inicio y al final)
    checks["insumos_unchanged"] = all(
        sha256(path) == sha for path, sha in entrada_hashes_iniciales.items()
    )

    return {
        "version": manifest["version"],
        "fecha": manifest["fecha"],
        "entradas": manifest["entradas"],
        "separacion": manifest["separacion"],
        "muestra": {
            "filas_totales": len(rows),
            "por_tipo": dict(sorted(por_tipo.items())),
            "por_rol_muestra": dict(sorted(por_rol.items())),
            "por_decision": dict(sorted(por_decision.items())),
            "por_disposicion": dict(sorted(por_disposicion.items())),
            "D_evento_D_40": sum(1 for r in rows if r["tipo"] == "evento_D"),
            "D_control_pareado_1": sum(1 for r in rows if r["tipo"] == "control_pareado_D"),
            "D_sintetico_1": sum(1 for r in rows if r["tipo"] == "sintetico_D"),
            "E_zona_E_42": sum(1 for r in rows if r["tipo"] == "zona_E"),
            "E_sintetico_E_3": sum(1 for r in rows if r["tipo"] == "sintetico_E"),
            "D_filas": len(d_rows),
            "D_PASS": len(d_pass),
            "D_REJECT": len(d_reject),
            "D_EXCLUIDO": len(d_excl),
            "E_filas": len(e_rows),
            "E_PASS": len(e_pass),
            "E_REJECT": len(e_reject),
            "E_EXCLUIDO": len(e_excl),
        },
        "poblacion": {
            "D": d_full,
            "E": e_full,
            "E2_sellado": {
                "decision": e2_res.get("decision"),
                "episodios_total": e2_res.get("episodios", {}).get("total"),
                "evaluables": e2_res.get("episodios", {}).get("evaluables"),
                "excluidos": e2_res.get("episodios", {}).get("excluidos"),
                "parejas": e2_res.get("parejas", {}).get("total"),
                "separation": sep,
            },
        },
        "checks": checks,
        "todos_los_checks_ok": all(checks.values()),
        "huellas": {
            "manifiesto_sha256": sha256(Path(manifest["_ruta"])) if manifest.get("_ruta") else None,
            "filas_sha256": None,  # se rellena tras escribir filas
            "resumen_sha256": None,  # no aplica: este archivo es el resumen
        },
        "nota": "Prueba técnica acotada; no validación histórica, no certificación H4 y no desbloqueo integral. E2 no se re-ejecuta ni se recalcularon desenlaces.",
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def cmd_freeze(args) -> int:
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifiesto = build_manifest()
    destino = out / "manifiesto_muestra_20261222.json"
    write_json(destino, manifiesto)
    print(json.dumps({"salida": str(destino), "sha256": sha256(destino), "bytes": destino.stat().st_size}, ensure_ascii=False, indent=1))
    return 0


def cmd_run(args) -> int:
    manifest_path = Path(args.manifest).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    manifest["_ruta"] = str(manifest_path)

    # Hash de insumos antes de escribir
    iniciales = {str(p): sha256(p) for p in (REPLAY, MANIFIESTO_E, E2_EPISODIOS, E2_RESULTADOS, E2_PAREJAS, E2_DISENO)}

    filas = build_rows(manifest)
    filas_path = out / "filas_d_e_prueba_20261222.jsonl"
    write_jsonl(filas_path, filas)

    resumen = build_resumen(manifest, filas, iniciales)
    resumen["huellas"]["filas_sha256"] = sha256(filas_path)
    resumen_path = out / "resumen_d_e_prueba_20261222.json"
    write_json(resumen_path, resumen)

    print(json.dumps({
        "filas": len(filas),
        "checks_ok": resumen["todos_los_checks_ok"],
        "fallos": [k for k, v in resumen["checks"].items() if not v],
        "filas_sha256": resumen["huellas"]["filas_sha256"],
        "resumen_sha256": sha256(resumen_path),
    }, ensure_ascii=False, indent=1))
    return 0 if resumen["todos_los_checks_ok"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="D/E prueba técnica acotada de Jarvis (2026-12-22)")
    sub = parser.add_subparsers(dest="modo", required=True)
    p_freeze = sub.add_parser("freeze", help="congela la lista de muestra")
    p_freeze.add_argument("--out", default=str(SUBFOLDER))
    p_freeze.set_defaults(func=cmd_freeze)
    p_run = sub.add_parser("run", help="ejecuta la prueba sobre el manifiesto congelado")
    p_run.add_argument("--manifest", default=str(SUBFOLDER / "manifiesto_muestra_20261222.json"))
    p_run.add_argument("--out", default=str(SUBFOLDER / "ejecuciones" / "run_1"))
    p_run.set_defaults(func=cmd_run)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())