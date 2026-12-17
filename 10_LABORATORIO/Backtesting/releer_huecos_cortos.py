"""Read-only, same-provider reread of historical M15 gaps that are not common to the cohort."""
from datetime import datetime,timezone
from pathlib import Path
import argparse
import json
import sys

from certificar_memoria import LOCAL,SOURCE,ROOT,save,read
sys.path.insert(0,str(ROOT/"02_INFRAESTRUCTURA/MT5"))

# The established account approval helper lives in an existing project folder.
for path in ROOT.glob("02_INFRAESTRUCTURA/MT5/**/abrir_mt5.py"):
    sys.path.insert(0,str(path.parent))
    break
import abrir_mt5 as demo


def signature(record):
    return tuple(float(record[k]) for k in ("open","high","low","close"))


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("receipt",type=Path)
    args=a.parse_args()
    path=args.receipt.resolve(strict=True)
    if not path.is_relative_to((LOCAL/"Certificacion").resolve()):
        a.error("El inventario debe ser local.")
    doc=json.loads(path.read_bytes())
    reports=doc["reports"]
    db={s:read(SOURCE/cid/"velas.json") for s,cid in doc["capture_ids"].items()}
    if db.keys()!=reports.keys() or any(c["row_sha256"]["M15"]!=reports[s]["M15"]["input_sha256"] for s,c in db.items()):
        raise ValueError("No están todas las capturas exactas del inventario.")
    mt=demo.mt5
    if not demo.EXE.is_file() or not mt.initialize(str(demo.EXE),timeout=12000):
        raise RuntimeError("No está disponible MT5 ForexClub demo.")
    result=[]
    try:
        demo.validar_demo(mt.terminal_info(),mt.account_info())
        for symbol,frames in reports.items():
            info=mt.symbol_info(symbol)
            if not info or info.name!=symbol:
                raise ValueError("Símbolo incorrecto; no se sustituye.")
            c=db[symbol]
            old={r["open_broker_epoch"]:r for r in c["frames"]["M15"]["rows"]}
            for g in frames["M15"]["gaps"]:
                if g["same_boundary_in_other_pairs"]>=len(reports)-1:continue
                left=g["preceding_open_broker_epoch"];right=g["next_known_boundary_broker_epoch"]
                block=mt.copy_rates_range(symbol,mt.TIMEFRAME_M15,left,right)
                e={"symbol":symbol,"before":left,"after":right,"endpoint_match":False,"recovered_slots":0,
                   "state":"SIN_VERIFICAR"}
                if block is None:
                    e["state"]="LECTURA_NO_DISPONIBLE";e["provider_code"]=mt.last_error()[0]
                else:
                    rows={int(r["time"]):signature(r) for r in block}
                    e["endpoint_match"]=all(t in old and t in rows and signature(old[t])==rows[t] for t in (left,right))
                    if e["endpoint_match"]:
                        extras=sorted(t for t in rows if left<t<right and t not in old and (t-left)%900==0)
                        e["recovered_slots"]=len(extras)
                        e["state"]="VELAS_RECUPERABLES_EN_RELECTURA" if extras else "HUECO_PERSISTE_CAUSA_NO_ACREDITADA"
                        e["new_candles"]=[{"open_broker_epoch":t,**dict(zip(("open","high","low","close"),rows[t]))} for t in extras]
                    else:
                        e["state"]="BORDES_NO_COINCIDEN_NO_MEZCLAR"
                result.append(e)
        demo.validar_demo(mt.terminal_info(),mt.account_info())
    finally:
        mt.shutdown()
    counts={}
    for r in result:
        counts[r["state"]]=counts.get(r["state"],0)+1
    doc={"schema":"ict4.gap-reread/1","account_mode":"DEMO","requested_receipt":path.name,
         "read_at_utc_epoch":int(datetime.now(timezone.utc).timestamp()),"read_only":True,
         "entry_authorized":False,"checks":result}
    out=save(doc,"relectura-m15")
    print(json.dumps({"receipt":str(out),"checks":len(result),"counts":counts,
                      "recovered_slots":sum(e["recovered_slots"] for e in result)}))


if __name__=="__main__":
    main()
