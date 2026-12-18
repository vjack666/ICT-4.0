"""One-off read-only EUR/USD evidence trial; 18 Dec 2026, outside future OOS."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import subprocess
import sys
import time

from reloj_propio import ROOT, OUT, terminal_is_open

START=int(datetime(2026,12,18,13,tzinfo=timezone.utc).timestamp())
CLOSE=int(datetime(2026,12,18,21,tzinfo=timezone.utc).timestamp())
DEST=OUT/"Piloto_20261218"


def expected_m15(start, close):
    if start%900 or close%900 or close<=start:
        raise ValueError("Corte M15 inválido.")
    return set(range(start,close,900))


def bar_gaps(start,close,seen):
    wanted=expected_m15(start,close)
    got=list(seen)
    valid=set(got)&wanted
    return {"expected":len(wanted),"available":len(valid),"missing":sorted(wanted-valid),
            "duplicate":len(got)!=len(set(got)),"unordered":got!=sorted(got)}


def immutable(name,raw):
    dest=DEST.resolve()
    if not dest.is_relative_to(ROOT/"10_LABORATORIO/Backtesting/Local"):
        raise ValueError("Destino no privado.")
    dest.mkdir(exist_ok=True,parents=True)
    f=dest/name
    if f.exists():
        if f.read_bytes()!=raw:
            raise ValueError("Existe un recibo distinto; no se sobrescribe.")
    else:
        with f.open("xb") as handle:
            handle.write(raw)
    return f


def frozen(name, packet):
    raw=(json.dumps(packet,sort_keys=True,separators=(",",":"))+"\n").encode()
    immutable(name,raw)
    return sha256(raw).hexdigest()


def clock(target):
    delay=target-time.time()
    if 0<delay<=180:
        time.sleep(delay)
    if not target<=time.time()<=target+180:
        raise ValueError("Fuera de la ventana contemporánea. No se reconstruye la hora.")
    run=subprocess.run([sys.executable,"-B","-X","utf8",str(Path(__file__).with_name("reloj_propio.py")),
                        "--solo-demo-ya-abierta"],capture_output=True,text=True,encoding="utf8",timeout=75)
    if run.returncode:
        raise RuntimeError("No se obtuvo un comprobante UTC contemporáneo de la demo.")
    result=json.loads(run.stdout)
    source=OUT/result["receipt"]
    raw=source.read_bytes()
    digest=sha256(raw).hexdigest()
    if source.name!=f"reloj-propio-{digest[:12]}.json":
        raise ValueError("El comprobante del reloj no coincide.")
    sample=json.loads(raw)
    if (sample["symbol"]!="EURUSD" or sample["entry_authorized"] is not False
        or any(not target*1000<=r["utc_read_before_ms"]<=(target+240)*1000 for r in sample["tick_witnesses"])):
        raise ValueError("Reloj de otro corte.")
    return {"clock_sha256":digest,"clock_file":source.name,"offset_hours":sample["offset_hours"]}


def acquire(hours):
    sys.path.insert(0,str(ROOT/"02_INFRAESTRUCTURA/MT5"))
    import abrir_mt5 as demo
    if not terminal_is_open(demo.EXE) or not demo.mt5.initialize(str(demo.EXE),timeout=7000):
        raise RuntimeError("La demo autorizada no está disponible.")
    mt=demo.mt5
    try:
        demo.validar_demo(mt.terminal_info(),mt.account_info())
        a,b=START+hours*3600,CLOSE+hours*3600
        def grab():
            vals=mt.copy_rates_range("EURUSD",mt.TIMEFRAME_M15,a,b)
            return [] if vals is None else [[int(x["time"]),*(float(x[v]) for v in ("open","high","low","close")),int(x["tick_volume"])]
                                             for x in vals if a<=int(x["time"])<b]
        bars=grab()
        if bar_gaps(a,b,[x[0] for x in bars])["missing"]:
            time.sleep(2)
            second=grab()
            # Preserve the first observation; do not substitute inconsistent duplicates.
            if len({x[0] for x in bars})==len(bars) and len({x[0] for x in second})==len(second):
                prior={x[0]:x for x in bars}
                if all(x[0] not in prior or prior[x[0]]==x for x in second):
                    bars=sorted({**prior,**{x[0]:x for x in second}}.values())
        ticks=[]
        available=True
        for left in range(a,b+60,3600):
            right=min(left+3600,b+60)
            got=mt.copy_ticks_range("EURUSD",left,right,mt.COPY_TICKS_INFO)
            if got is None:
                available=False
                continue
            ticks.extend([int(r["time_msc"]),float(r["bid"]),float(r["ask"]),int(r["flags"])]
                         for r in got if left*1000<=int(r["time_msc"])<right*1000)
        demo.validar_demo(mt.terminal_info(),mt.account_info())
        return bars,ticks,available,bar_gaps(a,b,[x[0] for x in bars])
    finally:
        mt.shutdown()


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["apertura","cierre"])
    args=parser.parse_args()
    common={"schema":"ict4.piloto.sesion.20261218/1","entry_authorized":False,"holdout":False,
            "calendar_certified":False,"fee_certified":False,"symbol":"EURUSD"}
    if args.phase=="apertura":
        rec={**common,"state":"APERTURA_OBSERVADA",**clock(START)}
        print(json.dumps({"phase":args.phase,"offset_hours":rec["offset_hours"],
                          "receipt_sha256":frozen("apertura.json",rec)}))
        return
    closing=clock(CLOSE+65)
    opened=DEST/"apertura.json"
    opening=json.loads(opened.read_bytes()) if opened.exists() else None
    matched=bool(opening and opening.get("state")=="APERTURA_OBSERVADA"
                 and opening.get("offset_hours")==closing["offset_hours"])
    bars,ticks,available,coverage=acquire(closing["offset_hours"])
    by_bar={}
    for ms,bid,ask,_ in ticks:
        if not (math.isfinite(bid) and math.isfinite(ask) and 0<bid<=ask):
            available=False
            continue
        by_bar.setdefault(ms//900000*900,[]).append(bid)
    mismatch=[]
    for o,op,hi,lo,cl,_ in bars:
        xs=by_bar.get(o,[])
        if not xs or any(not math.isclose(x,y,abs_tol=1e-9,rel_tol=0)
                         for x,y in zip((op,hi,lo,cl),(xs[0],max(xs),min(xs),xs[-1]))):
            mismatch.append(o)
    ordered=all(x[0]<=y[0] for x,y in zip(ticks,ticks[1:]))
    closing_quote=any((CLOSE+closing["offset_hours"]*3600)*1000<=ms<(CLOSE+closing["offset_hours"]*3600+60)*1000
                      for ms,*_ in ticks)
    ambiguous=sum(a[0]==b[0] and a[1:3]!=b[1:3] for a,b in zip(ticks,ticks[1:]))
    good=(matched and available and ordered and not mismatch and not coverage["missing"]
          and not coverage["duplicate"] and not coverage["unordered"] and closing_quote and ambiguous==0)
    data=gzip.compress((json.dumps({"bars":bars,"ticks":ticks},allow_nan=False,separators=(",",":"))+"\n").encode(),mtime=0)
    sha=sha256(data).hexdigest()
    immutable(f"cinta-{sha[:12]}.json.gz",data)
    rec={**common,"state":"CINTA_DE_DESARROLLO_CONCILIADA" if good else "PARCIAL",
         "coverage":coverage,"ordered":ordered,"tick_reads_available":available,"m15_mismatch_raw":mismatch,
         "ticks":len(ticks),"tape_sha256":sha,"start_clock":opening,"end_clock":closing,"anchors_agree":matched,
         "close_quote_present":closing_quote,"same_millisecond_conflicts":ambiguous}
    print(json.dumps({"phase":args.phase,"state":rec["state"],"m15":coverage["available"],
                      "missing":len(coverage["missing"]),"mismatches":len(mismatch),"anchors_agree":matched,
                      "close_quote_present":rec["close_quote_present"],"receipt_sha256":frozen("cierre.json",rec)}))


if __name__=="__main__":
    main()
