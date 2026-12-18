"""Sensitivity only, not parameter selection. Test three preregistered multipliers."""
import argparse
import json
from pathlib import Path

from ensayar_fractal_estructural import FRAMES,START,SPLIT,END,sealed,FROZEN_DEVELOPMENT_CAPTURE
from fractal_estructural import run_frame,O,T
from preparar_revision_c2 import digest,encode,freeze

FACTORS=(.75,1.0,1.25)


def run(source,source_receipt,out):
    meta=json.loads(source_receipt.read_bytes())
    if digest(source)!=meta["capture_sha256"] or meta["entry_authorized"]:
        raise ValueError("Not the sealed development input.")
    cap=sealed.validate(json.loads(source.read_bytes()))
    if (cap["symbol"],cap["capture_id"])!=("EURUSD",FROZEN_DEVELOPMENT_CAPTURE):
        raise ValueError("Unexpected scope.")
    study={}
    for factor in FACTORS:
        study[str(factor)]={}
        for f,step in FRAMES.items():
            rows=[r for r in cap["frames"][f]["rows"] if START<=r[O]<r[T]<END]
            v=run_frame(rows,step,meta["scales"][f]*factor,"C2",f,SPLIT)[0]
            if factor==1:
                original=meta["variants"]["C2"][f]
                if any(v[k]!=original[k] for k in v):
                    raise ValueError("Control does not reproduce the frozen experiment.")
            study[str(factor)][f]=v
    result={"factors":study,"declared_base":"2024 median log range by frame",
            "no_model_selected":True,"entry_authorized":False,"opened_oos":False}
    out.mkdir(parents=True,exist_ok=True)
    freeze(out/"recibo_sensibilidad_contexto.json",encode(result))
    return {m:{f:{k:v["counts"].get(k,0) for k in ("extremes","BOS_local","CHoCH_local","BULLISH","BEARISH","TRANSITION","UNKNOWN")}
              for f,v in ms.items()} for m,ms in study.items()}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("source_receipt",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.source.resolve(),a.source_receipt.resolve(),a.out.resolve()),sort_keys=True))
