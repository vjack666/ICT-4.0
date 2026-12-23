#!/usr/bin/env python3
"""Genera un manifesto de hashes de la entrega (documentos, scripts y recibos).

Uso: python3 scripts/generar_hashes_cierre.py --out recibos/hashes_cierre_20261222_v3.json
No incluye el propio manifesto ni __pycache__/.pyc. Los almacenes de solo lectura
se listan aparte con su SHA-256.
"""
import argparse
import datetime as dt
import hashlib
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ALMACENES = {
    "../../Memoria/GBPUSD-a201dd998537.sqlite3": None,
    "../../Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3": None,
    "entradas_aprobadas/MSG_V2_H4.sqlite3": None,
    "../../Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip": None,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="recibos/hashes_cierre_20261222_v3.json")
    ap.add_argument("--alcance", default="entrega de cierre 22 dic. 2026 (v3: E2 ejecutado como piloto y documentos actualizados)")
    args = ap.parse_args()

    out_abs = os.path.abspath(os.path.join(BASE, args.out))
    archivos = {}
    for root, dirs, files in os.walk(BASE):
        dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".git"))
        for name in sorted(files):
            if not name.endswith((".md", ".py", ".json", ".txt", ".jsonl", ".csv")):
                continue
            full = os.path.join(root, name)
            if os.path.abspath(full) == out_abs:
                continue
            rel = os.path.relpath(full, BASE).replace(os.sep, "/")
            archivos[rel] = {"bytes": os.path.getsize(full), "sha256": sha256(full)}

    almacenes = {}
    for rel, _ in ALMACENES.items():
        full = os.path.normpath(os.path.join(BASE, rel))
        if os.path.exists(full):
            almacenes[rel] = {"bytes": os.path.getsize(full), "sha256": sha256(full)}

    manifest = {
        "alcance": args.alcance,
        "generado": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "almacenes": almacenes,
        "archivos": archivos,
    }
    out = os.path.join(BASE, args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f"{len(archivos)} archivos + {len(almacenes)} almacenes -> {args.out}")
    print(f"sha256 del manifesto: {sha256(out)}")


if __name__ == "__main__":
    main()