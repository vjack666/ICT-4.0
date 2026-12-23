#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación reproducible de la copia aislada del laboratorio ICT 4.0.

Comprueba, sin escribir en las entradas:
  1. que el clon existe y está en el commit/tree congelados y es limpio;
  2. que frente al recibo A no hay cambios en código (.py/.sql/.html);
  3. las tres huellas SHA-256 y tamaños de las entradas congeladas;
  4. que no hay periodos de replica elegibles ni usados, ni periodos analizados;
  5. que las reservas 2019–2023, 2026 y el snapshot PreReserva siguen cerradas;
  6. que solo D1→H4 figura como autorización persistida y que H4→H1 / H1→M15
     no figuran como transferencias.

Escribe únicamente en recibos/ (dentro de la entrega) y sale 0 solo si todo pasa.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # .../Auditoria_A_20261222/Hermes_AI
MANIFEST = ROOT / "08_manifiesto_entradas_frozen.json"
RECIBOS = ROOT / "recibos"
LOCAL = ROOT.parent.parent                          # .../Backtesting/Local
CLONE = ROOT / "lab_iso_2ad1af2"
RECIBO = RECIBOS / "hashes_copia_aislada_20261222.json"
RECIBO_TXT = RECIBOS / "verificacion_copia_aislada.txt"

CHECKS: list[dict] = []
INPUTS: list[dict] = []


def check(cid: str, descripcion: str, ok: bool, detalle: str) -> bool:
    CHECKS.append({"id": cid, "descripcion": descripcion, "resultado": "PASS" if ok else "FAIL", "detalle": detalle})
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} · {descripcion}")
    if not ok:
        print(f"       {detalle}")
    return ok


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args: str) -> tuple[int, str]:
    p = subprocess.run(["git", "-C", str(CLONE), *args], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def main() -> int:
    if not MANIFEST.is_file():
        print(f"FAIL · no existe el manifiesto: {MANIFEST}")
        return 2
    manifiesto = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rev = manifiesto["revision"]
    copia = manifiesto["copia_aislada"]

    # 1. Clon, commit, tree y limpieza
    ok = CLONE.is_dir()
    check("V1", "El clon aislado existe", ok, str(CLONE) if ok else "no encontrado")
    if not ok:
        return finish(manifiesto)

    rc, head = git("rev-parse", "HEAD")
    check("V2", "El clon está en el commit congelado", rc == 0 and head == rev["commit"], f"HEAD={head} esperado={rev['commit']}")

    rc, tree = git("rev-parse", f"{rev['commit']}^{{tree}}")
    check("V3", "El tree del commit coincide con el manifiesto", rc == 0 and tree == rev["tree"], f"tree={tree} esperado={rev['tree']}")

    rc, ref = git("rev-parse", "--abbrev-ref", "HEAD")
    check("V4", "El clon está detached en el commit congelado", rc == 0 and ref == "HEAD", f"ref={ref}")

    rc, status = git("status", "--porcelain=v1")
    check("V5", "El working tree del clon está limpio", rc == 0 and status == "", status or "sin cambios")

    rc, code_files = git("diff", "--name-only", rev["recibo_a"], rev["commit"], "--", "*.py", "*.sql", "*.html")
    check("V6", "Sin cambios de código frente al recibo A", rc == 0 and code_files == "", code_files or "solo documental")

    # 2. Entradas: tamaño y SHA-256, sin escribir
    for entrada in manifiesto["fuentes_de_datos"]["entradas"]:
        ruta = LOCAL / entrada["ruta"]
        item = {
            "id": entrada["id"],
            "ruta": entrada["ruta"],
            "existe": ruta.is_file(),
        }
        if not ruta.is_file():
            item.update({"tamano_bytes": None, "sha256": None, "tamano_coincide": False, "sha256_coincide": False})
            INPUTS.append(item)
            check("V7", f"Entrada existe: {entrada['id']}", False, str(ruta))
            continue
        tamano = ruta.stat().st_size
        digest = sha256(ruta)
        item.update({
            "tamano_bytes": tamano,
            "sha256": digest,
            "tamano_coincide": tamano == entrada["tamano_bytes"],
            "sha256_coincide": digest == entrada["sha256"],
        })
        INPUTS.append(item)
        check("V7", f"Entrada existe: {entrada['id']}", True, str(ruta))
        check("V8", f"Tamaño correcto: {entrada['id']}", item["tamano_coincide"], f"{tamano} esperado={entrada['tamano_bytes']}")
        check("V9", f"SHA-256 correcto: {entrada['id']}", item["sha256_coincide"], f"{digest} esperado={entrada['sha256']}")

        # No deben estar dentro de la copia ni ser una ruta de reserva.
        check("V10", f"Entrada fuera de la copia: {entrada['id']}", CLONE not in ruta.resolve().parents, str(ruta))
        prohibidas = ("reserva", "prereserva", "2019", "2026")
        check("V11", f"Entrada no es una reserva: {entrada['id']}", not any(p in ruta.name.lower() for p in prohibidas), ruta.name)

    # 3. Reglas de periodos
    periodos = manifiesto["periodos"]
    check("V12", "No hay periodos de replica elegibles", periodos["periodos_replica_elegibles"] == [], str(periodos["periodos_replica_elegibles"]))
    check("V13", "No hay periodos usados como replica", periodos["periodos_usados_como_replica"] == [], str(periodos["periodos_usados_como_replica"]))
    check("V14", "No hay periodos analizados en esta copia", periodos["periodos_analizados_en_esta_copia"] == [], str(periodos["periodos_analizados_en_esta_copia"]))
    check("V15", "Replicas utilizadas = 0", periodos["replicas_utilizadas"] == 0, str(periodos["replicas_utilizadas"]))

    reservas = periodos["reservas"]
    requeridas = {
        "2019-01-01 → 2023-12-31",
        "2026-01-01 → 2026-12-31",
        "snapshot ForexClub_5Pares_PreReserva_20261218",
    }
    encontradas = {r["rango"] for r in reservas if r.get("estado") == "cerrada" and r.get("abierta_en_esta_copia") is False}
    check("V16", "Reservas requeridas cerradas y no abiertas", requeridas <= encontradas, f"cerradas={sorted(encontradas)}")

    # 4. Temporalidad
    temp = manifiesto["temporalidad"]
    check("V17", "Solo D1→H4 figura como persistida", temp["transferencias_permitidas"] == ["D1 → H4 (persistida, dentro de la línea H4)"], str(temp["transferencias_permitidas"]))
    prohibidas_temp = " | ".join(temp["transferencias_prohibidas"])
    check("V18", "H4→H1 no figura como transferencia", "H4 → H1" not in temp["transferencias_permitidas"] and "H4 → H1" in prohibidas_temp, prohibidas_temp)
    check("V19", "H1→M15 figura como ausente", "H1 → M15" in prohibidas_temp, prohibidas_temp)

    # 5. Destinos de escritura declarados
    dest = manifiesto["destinos_escritura"]
    check("V20", "Destinos de escritura declarados", bool(dest.get("permitidos")) and bool(dest.get("prohibidos")), f"{len(dest.get('permitidos', []))} permitidos / {len(dest.get('prohibidos', []))} prohibidos")

    # 6. Recepción
    recepcion = {
        "documento": "Recibo de verificación de la copia aislada",
        "fecha_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "manifiesto_sha256": sha256(MANIFEST),
        "revision": rev["commit"],
        "tree": rev["tree"],
        "checks": CHECKS,
        "entradas": INPUTS,
        "periodos": {
            "replica_elegibles": periodos["periodos_replica_elegibles"],
            "usados_como_replica": periodos["periodos_usados_como_replica"],
            "analizados_en_esta_copia": periodos["periodos_analizados_en_esta_copia"],
            "replicas_utilizadas": periodos["replicas_utilizadas"],
        },
        "resultado": "PASS" if all(c["resultado"] == "PASS" for c in CHECKS) else "FAIL",
    }
    RECIBOS.mkdir(parents=True, exist_ok=True)
    RECIBO.write_text(json.dumps(recepcion, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lineas = [
        "Verificación de la copia aislada del laboratorio ICT 4.0",
        f"Fecha UTC: {recepcion['fecha_utc']}",
        f"Manifiesto SHA-256: {recepcion['manifiesto_sha256']}",
        f"Revisión: {rev['commit']}",
        f"Tree: {rev['tree']}",
        "",
    ]
    for c in CHECKS:
        lineas.append(f"[{c['resultado']}] {c['id']} · {c['descripcion']}")
        lineas.append(f"       {c['detalle']}")
    lineas.append("")
    for i in INPUTS:
        lineas.append(
            f"ENTRAIDA {i['id']}: existe={i['existe']} tamano={i.get('tamano_bytes')} "
            f"tamano_ok={i.get('tamano_coincide')} sha256={i.get('sha256')} sha_ok={i.get('sha256_coincide')}"
        )
    lineas += [
        "",
        f"Periodos: elegibles={periodos['periodos_replica_elegibles']} "
        f"usados={periodos['periodos_usados_como_replica']} "
        f"analizados={periodos['periodos_analizados_en_esta_copia']} "
        f"replicas_utilizadas={periodos['replicas_utilizadas']}",
        f"Resultado: {recepcion['resultado']} "
        f"({sum(1 for c in CHECKS if c['resultado']=='PASS')}/{len(CHECKS)} PASS)",
    ]
    RECIBO_TXT.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"\nRecibo JSON: {RECIBO}")
    print(f"Recibo TXT:  {RECIBO_TXT}")
    print(f"Resultado: {recepcion['resultado']} ({sum(1 for c in CHECKS if c['resultado']=='PASS')}/{len(CHECKS)} PASS)")
    return 0 if recepcion["resultado"] == "PASS" else 1


def finish(manifiesto) -> int:
    recepcion = {
        "documento": "Recibo de verificación de la copia aislada",
        "fecha_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "manifiesto_sha256": sha256(MANIFEST) if MANIFEST.is_file() else None,
        "checks": CHECKS,
        "entradas": INPUTS,
        "resultado": "FAIL",
        "motivo": "el clon o el manifiesto no están disponibles",
    }
    RECIBOS.mkdir(parents=True, exist_ok=True)
    RECIBO.write_text(json.dumps(recepcion, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    RECIBO_TXT.write_text(
        "Verificación de la copia aislada del laboratorio ICT 4.0\n"
        f"Fecha UTC: {recepcion['fecha_utc']}\n"
        f"Resultado: FAIL\n"
        f"Motivo: {recepcion['motivo']}\n",
        encoding="utf-8",
    )
    print(f"Recibo: {RECIBO}\nResultado: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())