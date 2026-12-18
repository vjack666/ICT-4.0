"""Read receipts and compare the frozen control against C2 on identical cuts."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

STATES=("UNKNOWN","NEUTRAL","TRANSITION","BULLISH","BEARISH")
SPLIT=1735689600


def compare(original,run):
    old=json.loads((original/"recibo.json").read_bytes())
    new=json.loads((run/"recibo.json").read_bytes())
    assert all(old[k]==new[k] for k in ("scales","capture_sha256"))
    assert old["stream_sha256"]["C"]==new["stream_sha256"]["C"]
    assert set(new["variants"])=={"C","C2"}
    out={}
    with closing(sqlite3.connect((run/"estructura.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        for frame,s in new["variants"]["C"].items():
            before,after=map(Counter,(s["counts"],new["variants"]["C2"][frame]["counts"]))
            assert before["extremes"]==after["extremes"] and before["FVG"]==after["FVG"]
            pairs=db.execute("""SELECT json_extract(a.data,'$.state'),json_extract(b.data,'$.state')
                FROM nodes a JOIN nodes b ON b.id='C2'||substr(a.id,2)
                WHERE a.method='C' AND a.frame=? AND a.kind='BIAS' AND a.t>=?""",(frame,SPLIT)).fetchall()
            assert len(pairs)==s["chronological_candles_2025"]
            assert Counter(a for a,b in pairs)==Counter({x:before[x] for x in STATES})
            assert Counter(b for a,b in pairs)==Counter({x:after[x] for x in STATES})
            identities={}
            for method in ("C","C2"):
                identities[method]=set(db.execute("""SELECT b.t,b.kind,json_extract(b.data,'$.direction'),
                        json_extract(p.data,'$.level') FROM nodes b JOIN edges e ON b.id=e.src
                        JOIN nodes p ON p.id=e.dst WHERE e.relation='broken' AND
                        b.method=? AND b.frame=? AND b.t>=? AND json_extract(b.data,'$.accepted')=1
                        AND b.kind IN ('BOS','CHoCH')""",(method,frame,SPLIT)))
            out[frame]={"n":len(pairs), "extremes":before["extremes"],
              "bos":[before["BOS_local"],after["BOS_local"]],
              "choch":[before["CHoCH_local"],after["CHoCH_local"]],
              "directional":[before["BULLISH"]+before["BEARISH"],after["BULLISH"]+after["BEARISH"]],
              "changed_states":sum(a!=b for a,b in pairs),
              "previous_events_not_repeated":len(identities["C"]-identities["C2"]),
              "new_events":len(identities["C2"]-identities["C"]),
              "observed_reopen_jumps":after["REOPEN_JUMP_candidate"],
              "protected_reopen":after["protected_reopen"]}
    return {"same_frozen_control":True,"same_calibration":True,"frames":out,
            "prefixes":sum(v["prefix_checks"] for m in new["variants"].values() for v in m.values()),
            "future_or_missing_edges":new["future_or_missing_edges"],
            "nodes":new["database_nodes"],"edges":new["database_edges"],"entry_authorized":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("run",type=Path)
    a=p.parse_args()
    results=compare(a.original.resolve(),a.run.resolve())
    payload=json.dumps(results,sort_keys=True,indent=2)
    (a.run/"comparacion_C_C2.json").write_text(payload+chr(10),encoding="utf8")
    print(json.dumps(results,sort_keys=True))
