"""D1-only experiment; C3 changes only when a level is spent."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ensayar_fractal_estructural import START,END,SPLIT,FROZEN_DEVELOPMENT_CAPTURE,sealed,digests
from fractal_estructural import run_frame,O,T,canonical
from preparar_revision_c2 import digest,freeze


def compare(source,bundle,destination):
    receipt=json.loads((bundle/"recibo.json").read_bytes())
    if digest(source)!=receipt["capture_sha256"]:
        raise ValueError("Only the frozen development input is permitted.")
    cap=sealed.validate(json.loads(source.read_bytes()))
    if cap["capture_id"]!=FROZEN_DEVELOPMENT_CAPTURE or cap["symbol"]!="EURUSD":
        raise ValueError("Invalid identity.")
    rows=[r for r in cap["frames"]["D1"]["rows"] if START<=r[O]<r[T]<END]
    scale=receipt["scales"]["D1"]
    frames={}
    for m in ("C2","C3"):
        metrics, states=run_frame(rows,86400,scale,m,"D1",SPLIT)
        h,prefix=digests(rows,86400,scale,m,"D1",SPLIT)
        if m=="C2" and h!=receipt["stream_sha256"]["C2"]["D1"]:
            raise ValueError("Frozen C2 changed.")
        n=0
        for i,row in enumerate(rows):
            if row[T]>=SPLIT:
                actual,_=digests(rows[:i+1],86400,scale,m,"D1",SPLIT)
                if actual!=prefix[row[T]]:
                    raise ValueError("Prefix digest mismatch.")
                n+=1
        frames[m]={"summary":metrics,"prefixes":n,"stream_sha256":h,
                  "states":{t:s for t,s,_ in states if t>=SPLIT}}
    cases=Counter((s,frames["C3"]["states"][t]) for t,s in frames["C2"]["states"].items())
    result={"migrations":{f"{a}/{b}":n for (a,b),n in cases.items()},
            "methods":frames,"scale":scale,"entry_authorized":False,"oos_opened":False}
    freeze(destination/"consumo_d1_C2_vs_C3.json",canonical(result))
    return {"migrations":result["migrations"],"methods":{m:{k:v for k,v in d.items() if k!="states"} for m,d in frames.items()}}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("bundle",type=Path)
    p.add_argument("destination",type=Path)
    a=p.parse_args()
    print(json.dumps(compare(a.source.resolve(),a.bundle.resolve(),a.destination.resolve()),sort_keys=True))
