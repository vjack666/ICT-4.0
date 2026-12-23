#!/usr/bin/env python3
"""Verificacion independiente del paquete congelado D/E.

Recarga los artefactos desde disco y comprueba:
- SHAs de las entradas y de los artefactos declarados.
- Conteos: 469 D / 419 pasantes / 50 rechazos; 594 E / 594 pasantes; 1013 filas.
- Prefijo: 1065 casos, 1063 identicos, 2 diferencias esperadas, 0 fallos.
- Cada fila pasante tiene prefijo identico y pre_cut ok.
- Huella canonica del manifiesto (sin el campo huella).
- Reuso de la muestra t_273c61a1: 34/40 D y 40/40 E reales.
- Ausencia de terminos de desenlace en el manifiesto (no se puntuaron outcomes).
- Rechazos: 50 D solo por empates, 0 pre-cut E, 2 sinteticos posteriores.

Sale 0 solo si todo pasa.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
BASE = OUT.parent

MANIFEST = OUT / "manifiesto_extremos_D_E_fijado_20261222.json"
VERIF = OUT / "verificacion_prefijo_extremos_20261222.json"
RECH = OUT / "rechazos_y_exclusiones_20261222.json"
RECEIPT = OUT / "RECIBO_MANIFIESTO_EXTREMOS_D_E_20261222.md"

REPLAY = BASE / "d_vista_20261222" / "datos" / "MSG_V2_REPLAY_GBPUSD_H4.json"
MANIF_E = BASE / "ae_d_e_20261222" / "ae_zonas_20261222_corrigido.jsonl"
MUESTRA = BASE / "d_e_prueba_jarvis_20261222" / "manifiesto_muestra_20261222.json"

REPLAY_SHA = "0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f"
MANIF_E_SHA = "52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838"
MUESTRA_SHA = "94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713"

OUTCOME_TERMS = (
    "REACCION",
    "TRAVESIA",
    "TRAVESIA_INMEDIATA",
    "PERMANENCIA",
    "IGUALDAD_BORDE",
    "LADO_INCIERTO",
    "SIN_VISITA_BLOQUE",
    "CENSURADO_HUECO",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha(obj) -> str:
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def main() -> int:
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    # Entradas
    check("SHA proyeccion V2", sha256_file(REPLAY) == REPLAY_SHA)
    check("SHA manifiesto E corregido", sha256_file(MANIF_E) == MANIF_E_SHA)
    check("SHA muestra t_273c61a1", sha256_file(MUESTRA) == MUESTRA_SHA)

    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    v = json.loads(VERIF.read_text(encoding="utf-8"))
    r = json.loads(RECH.read_text(encoding="utf-8"))

    # Conteos del manifiesto
    c = m["conteos"]
    check("D total 469", c["D_total"] == 469, str(c["D_total"]))
    check("D pasantes 419", c["D_pasantes"] == 419, str(c["D_pasantes"]))
    check("D rechazos 50", c["D_rechazos_empate"] == 50, str(c["D_rechazos_empate"]))
    check("E total 594", c["E_total"] == 594, str(c["E_total"]))
    check("E pasantes 594", c["E_pasantes"] == 594, str(c["E_pasantes"]))
    check("Filas fijadas 1013", c["filas_fijadas"] == 1013, str(c["filas_fijadas"]))
    check("Prefijo casos 1065", c["prefijo_verificado_casos"] == 1065, str(c["prefijo_verificado_casos"]))
    check("Prefijo identicos 1063", c["prefijo_identico"] == 1063, str(c["prefijo_identico"]))
    check("Prefijo esperadas 2", c["prefijo_diferencia_esperada"] == 2, str(c["prefijo_diferencia_esperada"]))
    check("Prefijo fallos 0", c["prefijo_fallo"] == 0, str(c["prefijo_fallo"]))

    # Conteos de la verificacion
    vc = v["conteos"]
    check("Verif casos 1065", vc["casos"] == 1065, str(vc["casos"]))
    check("Verif identicos 1063", vc["identicos"] == 1063, str(vc["identicos"]))
    check("Verif esperadas 2", vc["diferencias_esperadas"] == 2, str(vc["diferencias_esperadas"]))
    check("Verif fallos 0", vc["fallos"] == 0, str(vc["fallos"]))
    check("Verif 1065 casos cargados", len(v["casos"]) == 1065, str(len(v["casos"])))

    # Filas pasantes y prefijo
    d_rows = m["casos_pasantes"]["D"]
    e_rows = m["casos_pasantes"]["E"]
    check("D filas 419", len(d_rows) == 419, str(len(d_rows)))
    check("E filas 594", len(e_rows) == 594, str(len(e_rows)))
    check("Todas las filas D prefijo identico", all(x["prefijo_identico"] for x in d_rows))
    check("Todas las filas E prefijo identico", all(x["prefijo_identico"] for x in e_rows))
    check("Todas las filas D pre_cut_core_ok", all(x["pre_cut_core_ok"] for x in d_rows))
    check("Todas las filas E pre_cut_ok", all(x["pre_cut_ok"] for x in e_rows))
    check("Todas las filas D clase 1", all(x["clase_procedencia"] == "1_paquete_fijado_hoy" for x in d_rows))
    check("Todas las filas E clase 1", all(x["clase_procedencia"] == "1_paquete_fijado_hoy" for x in e_rows))

    # Huella canonica
    sin_huella = json.loads(json.dumps(m))
    sin_huella.pop("huella", None)
    check("Huella canonica del manifiesto", m["huella"]["valor"] == canonical_sha(sin_huella))

    # Reuso de la muestra
    muestra = json.loads(MUESTRA.read_text(encoding="utf-8"))
    sample_d = {x["event_id"] for x in muestra["muestra"]["eventos_D"]}
    sample_e = {x["id"] for x in muestra["muestra"]["zonas_E"]}
    pkg_d = {x["evento"] for x in d_rows}
    pkg_e = {x["zona"] for x in e_rows}
    check("Reuso D muestra 34/40", len(sample_d & pkg_d) == 34, str(len(sample_d & pkg_d)))
    check("Reuso E muestra 40/40", len(sample_e & pkg_e) == 40, str(len(sample_e & pkg_e)))

    # Ausencia de terminos de desenlace en el manifiesto
    manifest_text = MANIFEST.read_text(encoding="utf-8")
    found = [t for t in OUTCOME_TERMS if t in manifest_text]
    check("Manifiesto sin terminos de desenlace", not found, ",".join(found) if found else "limpio")

    # Rechazos
    check("50 rechazos D", len(r["D_rechazos"]) == 50, str(len(r["D_rechazos"])))
    reasons = set()
    for x in r["D_rechazos"]:
        reasons.update(x["core_reasons"])
    check("Rechazos D solo empates", reasons <= {"h4_target:tie", "h4_leg:tie"}, str(sorted(reasons)))
    check("0 exclusiones pre-cut E", r["E_exclusiones_pre_cut"] == [])
    check("2 sinteticos posteriores", len(r["sinteticos_negativos"]) == 2, str(len(r["sinteticos_negativos"])))
    check("E2 control 594/547/47/9", (r["E2_control_sellado"]["episodios"], r["E2_control_sellado"]["evaluables"], r["E2_control_sellado"]["excluidos"], r["E2_control_sellado"]["parejas"]) == (594, 547, 47, 9))

    # Separacion 1/2/3
    s = m["separacion"]
    check("Separacion 1 = 1013", s["1_paquete_fijado_hoy"]["filas"] == 1013)
    check("Separacion 2 = 1065/1063/2/0", (s["2_reconstruccion_prefijo_historico"]["casos"], s["2_reconstruccion_prefijo_historico"]["identicos"], s["2_reconstruccion_prefijo_historico"]["diferencias_esperadas"], s["2_reconstruccion_prefijo_historico"]["fallos"]) == (1065, 1063, 2, 0))
    check("Separacion 3 = 0 / no disponible", s["3_registro_independiente_antes_del_cruce_real"]["filas"] == 0 and s["3_registro_independiente_antes_del_cruce_real"]["estado"] == "NO_DISPONIBLE_LOCALMENTE")

    # Recibo contiene la huella final del manifiesto
    receipt = RECEIPT.read_text(encoding="utf-8")
    check("Recibo presente", RECEIPT.exists())
    check("Recibo trae SHA del manifiesto", sha256_file(MANIFEST) in receipt)

    ok = all(ok for _, ok, _ in checks)
    print(f"{'PASS' if ok else 'FAIL'} verificacion independiente del paquete D/E")
    for name, good, detail in checks:
        print(f"  [{'PASS' if good else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    print(f"Resumen: {sum(1 for _, ok, _ in checks if ok)}/{len(checks)} comprobaciones")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())