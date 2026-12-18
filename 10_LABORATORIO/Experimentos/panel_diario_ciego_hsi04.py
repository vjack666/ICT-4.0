"""Build 259 private D1 prefix charts without loading frozen decision labels."""
import argparse
from collections import deque
from contextlib import closing
from html import escape
import json
from pathlib import Path
import sqlite3

from preparar_revision_c2 import START,END,digest,encode,freeze
from revision_ciega_hsi04 import T,axis,private_root,svg
from ensayar_fractal_estructural import SPLIT


def run(bundle,folder):
    folder=private_root(folder)
    meta=json.loads((folder/"MANIFIESTO_REVISION.json").read_bytes())
    wanted={int(x) for x in meta["daily_ids"]}
    data=bundle/"estructura.sqlite3"
    source=json.loads((bundle/"recibo.json").read_bytes())
    if len(wanted)!=259 or not all(SPLIT<=t<END for t in wanted) or digest(data)!=source["sqlite_sha256"]:
        raise ValueError("Unexpected review cuts or development source.")
    html=['<!doctype html><meta charset="utf-8"><title>HSI-04 | D1 sin etiquetas</title>',
        "<style>body{background:#101929;color:#e8eef9;font:16px system-ui;margin:2rem}"
        "svg{max-width:960px;width:100%;background:#182539}details{margin:.7rem 0}</style>",
        "<h1>259 cierres D1 | Revisi&oacute;n privada</h1>",
        "<p>Cada l&aacute;mina termina en el cierre indicado. Muestra hasta 60 velas cerradas "
        "como zoom visual, no como regla del motor. Si el contexto no alcanza, "
        "registra UNKNOWN o utiliza hist&oacute;rico autorizado que termine en ese mismo corte. "
        "No abras cierres posteriores hasta registrar tu lectura del actual.</p>",
        "<p>Usa el ID num&eacute;rico del cierre para rellenar la secci&oacute;n daily "
        "de la plantilla. No se muestran estados, protecciones ni resultados de C2.</p>"]
    history=deque(maxlen=60)
    emitted=set()
    with closing(sqlite3.connect(data.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        query="""SELECT t,data FROM nodes WHERE method='C2' AND frame='D1'
                 AND kind='CANDLE' AND t>=? AND t<? ORDER BY t"""
        for cut,blob in db.execute(query,(START,END)):
            row=json.loads(blob)
            if row[T]!=cut:
                raise ValueError("Inconsistent candle timestamp.")
            history.append(row)
            if cut not in wanted:
                continue
            if cut in emitted:
                raise ValueError("Repeated daily cut.")
            html.append(f"<details><summary>{escape(axis(cut))} | ID {cut}</summary>")
            html.append(svg({"candles":list(history),"cut":cut,"focus_level":None}))
            html.append("</details>")
            emitted.add(cut)
    if emitted!=wanted:
        raise ValueError("Daily review incomplete.")
    sha=freeze(folder/"259_CIERRES_D1_PRIVADO.html","".join(html).encode("utf-8"))
    proof={"daily_cards":len(emitted),"read_kind":"CANDLE_D1_only","future_candles":0,
           "labels_exposed":False,"opened_oos":False,"page_sha256":sha}
    freeze(folder/"recibo_panel_diario_privado.json",encode(proof))
    return proof


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("folder",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.bundle,a.folder),indent=2))
