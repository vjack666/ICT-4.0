"""Read-only private clock evidence for prospective EUR/USD development in Eva."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Fase1"
PEERS=("time.windows.com","time.nist.gov")
W32=Path(r"C:\Windows\System32\w32tm.exe")
PS=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
CLOCK_TOLERANCE_MS=3000


def samples(text):
    return [float(x.replace(",",".")) for x in
            re.findall(r"(?m)^\s*\d{1,2}:\d{2}:\d{2}\s*,\s*([+-]\d+[.,]\d+)s\s*$",text)]


def strip(peer):
    try:
        output=subprocess.run([str(W32),"/stripchart",f"/computer:{peer}","/samples:3","/period:1","/dataonly"],
                              capture_output=True,timeout=14,creationflags=subprocess.CREATE_NO_WINDOW)
    except subprocess.TimeoutExpired:
        return []
    return samples(output.stdout.decode("oem",errors="replace")) if output.returncode==0 else []


def check_refs(readers):
    good={}
    for name,seq in readers.items():
        if len(seq)==3 and max(abs(x) for x in seq)<=.75 and max(seq)-min(seq)<=.5:
            good[name]=round(statistics.median(seq)*1000)
    if not good or max(good.values())-min(good.values())>300:
        raise ValueError("Las referencias UTC no están disponibles o no concuerdan.")
    return good


def offset(rows):
    if (len(rows)<2 or any(type(v) is not int for r in rows for v in r)
            or any(a[0]>=b[0] or a[1]>=b[1] for a,b in zip(rows,rows[1:]))):
        raise ValueError("Se requieren dos ticks nuevos y ordenados, no marcas repetidas.")
    choices=set()
    for raw,start,end in rows:
        if not 0<=end-start<=500:
            raise ValueError("La lectura tomó demasiado tiempo.")
        options={h for h in (0,2,3) if start-CLOCK_TOLERANCE_MS<=raw-h*3600000<=end+CLOCK_TOLERANCE_MS}
        if len(options)!=1:
            raise ValueError("La marca no encaja con una hora verificable del momento.")
        choices.update(options)
    if len(choices)!=1:
        raise ValueError("El desfase cambió durante la observación.")
    return choices.pop()


def terminal_is_open(path):
    result=subprocess.check_output([str(PS),"-NoProfile","-NonInteractive","-Command",
        """$ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process -Filter "name='terminal64.exe'" |
            ForEach-Object {$_.ExecutablePath}) | ConvertTo-Json -Compress"""],
        creationflags=subprocess.CREATE_NO_WINDOW,text=True)
    vals=json.loads(result) if result.strip() else []
    return any(v and Path(v)==path for v in ([vals] if isinstance(vals,str) else vals))


def now_ms():
    return time.time_ns()//1_000_000


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-demo-ya-abierta",action="store_true",required=True)
    parser.parse_args()
    sys.path.insert(0,str(ROOT/"02_INFRAESTRUCTURA/MT5"))
    import abrir_mt5 as demo
    if not terminal_is_open(demo.EXE):
        raise ValueError("La demo autorizada no está abierta; no se inicia MT5.")
    begin_mono,begin_wall=time.monotonic_ns(),now_ms()
    before=check_refs({p:strip(p) for p in PEERS})
    # Repeat exactly the usable reference(s) after reading the tick stamps.
    mt=demo.mt5
    if not mt.initialize(str(demo.EXE),timeout=7000):
        raise ValueError("No se pudo leer la demo.")
    try:
        demo.validar_demo(mt.terminal_info(),mt.account_info())
        baseline=mt.symbol_info_tick("EURUSD")
        if not baseline:
            raise ValueError("La demo no devolvió tick EUR/USD.")
        previous=int(baseline.time_msc)
        rows=[]
        deadline=time.monotonic()+15
        while len(rows)<2 and time.monotonic()<deadline:
            t0=now_ms()
            tick=mt.symbol_info_tick("EURUSD")
            t1=now_ms()
            if tick and int(tick.time_msc)>previous:
                previous=int(tick.time_msc)
                rows.append((previous,t0,t1))
            if len(rows)<2:
                time.sleep(.12)
        demo.validar_demo(mt.terminal_info(),mt.account_info())
    finally:
        mt.shutdown()
    after=check_refs({p:strip(p) for p in before})
    common=set(before)&set(after)
    if not common or any(abs(before[p]-after[p])>250 for p in common):
        raise ValueError("La referencia de hora no se mantuvo estable.")
    if abs((now_ms()-begin_wall)-(time.monotonic_ns()-begin_mono)//1_000_000)>250:
        raise ValueError("Detectado salto del reloj del equipo.")
    hours=offset(rows)
    today=datetime.fromtimestamp(rows[0][1]/1000,timezone.utc).date().isoformat()
    packet={"schema":"ict4.reloj.propio/1","scope":"SOLO_DESARROLLO_CONTEMPORANEO_NO_OOS",
            "symbol":"EURUSD","server":demo.SERVIDOR,"utc_day":today,"entry_authorized":False,
            "historical_verified":False,"calendar_verified":False,"cost_verified":False,
            "validation":"DESFASE_OBSERVADO_NO_CALENDARIZADO","offset_hours":hours,
            "reference_delta_ms":{p:[before[p],after[p]] for p in sorted(common)},
            "tick_witnesses":[{"raw_broker_ms":r,"utc_read_before_ms":a,"utc_read_after_ms":b,
                              "maximum_pairing_error_ms":CLOCK_TOLERANCE_MS} for r,a,b in rows]}
    raw=(json.dumps(packet,sort_keys=True,separators=(",",":"))+"\n").encode()
    fingerprint=sha256(raw).hexdigest()
    path=OUT/f"reloj-propio-{fingerprint[:12]}.json"
    if not OUT.resolve().is_relative_to(ROOT/"10_LABORATORIO/Backtesting/Local"):
        raise ValueError("El comprobante solo se guarda en laboratorio.")
    with path.open("xb") as f:
        f.write(raw)
    print(json.dumps({"receipt":path.name,"utc_day":today,"offset_hours":hours,"ticks":len(rows),
                      "references_count":len(common),"historical_verified":False}))


if __name__=="__main__":
    main()
