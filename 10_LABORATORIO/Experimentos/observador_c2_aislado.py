"""Read-only laboratory sidecar. It cannot publish, trade or change the detector."""
import argparse
from hashlib import sha256
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from preparar_revision_c2 import START, END, STEP, digest, encode, freeze

ROOT=Path(__file__).resolve().parents[2]
PRIVATE=ROOT/"10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Bias_D1"


def snapshot(db,method,frame,cut):
    row=db.execute("""SELECT n.id,n.t,n.data,p.t,p.data FROM nodes n
        JOIN edges e ON e.src=n.id AND e.relation='cut' JOIN nodes p ON p.id=e.dst
        WHERE n.method=? AND n.frame=? AND n.kind='BIAS' AND n.t<=?
        ORDER BY n.t DESC LIMIT 1""",(method,frame,cut)).fetchone()
    if not row or row[1]!=row[3] or row[1]>cut:
        raise ValueError("No valid frame at this cut.")
    bias,bar=json.loads(row[2]),json.loads(row[4])
    if bias["entry_authorized"] is not False or bar["closed_by_broker_epoch"]!=row[1]:
        raise ValueError("Invalid observation scope or timestamp.")
    return {"frame":frame,"last_close":row[1],"closed_candle_identity":sha256(encode(bar)).hexdigest(),
            "state":bias["state"],"node_id":row[0]}


def observe(run,cut,opt_in=False,private=PRIVATE):
    if not opt_in:
        return {"lane":"OFF","entry_authorized":False}
    run=Path(run).resolve(strict=True)
    if not run.is_relative_to(private.resolve(strict=True)) or not START<=cut<END:
        raise ValueError("Read only the already-inspected ICT4 development laboratory.")
    graph=run/"estructura.sqlite3"
    plan=json.loads((run/"recibo.json").read_bytes())
    if set(plan["variants"])!={"C","C2"} or plan["entry_authorized"] is not False:
        raise ValueError("Unexpected laboratory receipt.")
    graph_hash=digest(graph)
    if graph_hash!=plan["sqlite_sha256"]:
        raise ValueError("Graph changed; do not emit observations.")
    rows={}
    with closing(sqlite3.connect(graph.as_uri()+"?mode=ro",uri=True)) as db:
        for frame in STEP:
            left,right=(snapshot(db,v,frame,cut) for v in ("C","C2"))
            if (left.pop("closed_candle_identity")!=right.pop("closed_candle_identity") or
                left["last_close"]!=right["last_close"]):
                raise ValueError("Not comparing the same candle.")
            rows[frame]={"C":left,"C2":right}
    if digest(graph)!=graph_hash:
        raise ValueError("Graph changed during read.")
    return {"lane":"ISOLATED_REPLAY", "cut_on_broker_axis":cut,
            "graph_sha256":graph_hash,"views":rows,"entry_authorized":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lab",action="store_true")
    p.add_argument("--run",type=Path)
    p.add_argument("--cut",type=int,default=0)
    a=p.parse_args()
    if a.lab and a.run is None:
        p.error("--lab requires --run")
    result=observe(a.run,a.cut,a.lab)
    if a.lab:
        dest=a.run/"Revision_Ciega"/f"observador-lab-{a.cut}.json"
        freeze(dest,encode(result))
    print(json.dumps(result,sort_keys=True))
