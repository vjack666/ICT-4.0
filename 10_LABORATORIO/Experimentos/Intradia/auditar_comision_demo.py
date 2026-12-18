"""Read only pre-existing EUR/USD demo deals, without opening a terminal or dates."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess
import sys

from cadena_piloto import LAB, private_immutable, FROZEN_DEVELOPMENT_CAPTURE
from replay_exploratorio import CHAIN, sealed_bytes

ROOT = Path(__file__).resolve().parents[3]


def summarize(mt, rows, begin, end, currency):
    if rows is None or currency!="USD":
        raise ValueError("No hay historial autorizado en USD.")
    buckets=defaultdict(list)
    for d in rows:
        if d.symbol=="EURUSD" and d.position_id and begin<=d.time<end:
            buckets[d.position_id].append(d)
    days,rates,omissions=Counter(),Counter(),Counter()
    def money(value):
        return Decimal(str(value)).quantize(Decimal("0.01"))
    for key,skeleton in buckets.items():
        if len(skeleton)!=2:
            omissions["NO_SIMPLE_TWO_LEG"]+=1
            continue
        full=mt.history_deals_get(position=int(key))
        if full is None or len(full)!=2 or {d.ticket for d in full}!={d.ticket for d in skeleton}:
            omissions["FULL_POSITION_MISMATCH"]+=1
            continue
        e,s=sorted(full,key=lambda d:d.time_msc)
        if (e.entry!=mt.DEAL_ENTRY_IN or s.entry!=mt.DEAL_ENTRY_OUT or e.volume!=s.volume or e.volume<=0
                or {e.type,s.type}!={mt.DEAL_TYPE_BUY,mt.DEAL_TYPE_SELL} or e.time_msc>=s.time_msc):
            omissions["NOT_MATCHING_ROUND_TRIP"]+=1
            continue
        cost=-(money(e.commission)+money(s.commission)+money(e.fee)+money(s.fee))
        if cost<=0:
            omissions["NO_NONZERO_RATE"]+=1
            continue
        unit=(cost/Decimal(str(e.volume))).quantize(Decimal("0.01"))
        # Render raw day by formatting the integer labels; do not certify UTC.
        days[datetime.fromtimestamp(e.time,timezone.utc).strftime("%Y-%m-%d")]+=1
        rates[str(unit)]+=1
    return {"schema":"ict4.piloto.observed-deal-cost/1","entry_authorized":False,"symbol":"EURUSD",
            "scope":"DEMO_EXISTING_DEALS_NO_CALENDAR_CERTIFICATION","settlement_currency":currency,
            "full_reconciled_round_trips":sum(rates.values()),"rate_usd_per_standard_lot_round_trip":dict(rates),
            "raw_date_min":min(days,default=None),"raw_date_max":max(days,default=None),
            "round_trips_by_raw_date":dict(sorted(days.items())),"omissions":dict(omissions),
            "observed_october_09_2026_tranche_matches":days["2026-10-09"],
            "proves_tariff_for_october_09":False}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-demo-ya-abierta",action="store_true",required=True)
    ap.parse_args()
    sys.path.insert(0,str(ROOT/"02_INFRAESTRUCTURA/MT5"))
    import abrir_mt5 as approved
    windows_dir=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
    proc=subprocess.check_output([str(windows_dir),"-NoProfile","-NonInteractive","-Command",
        """$ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process -Filter "name='terminal64.exe'" |
        ForEach-Object {$_.ExecutablePath}) | ConvertTo-Json -Compress"""],
        creationflags=subprocess.CREATE_NO_WINDOW, text=True)
    values=json.loads(proc) if proc.strip() else []
    if isinstance(values,str):
        values=[values]
    if not any(x and Path(x)==approved.EXE for x in values):
        raise ValueError("La instancia autorizada no está abierta; no se inicia MT5.")
    packet=json.loads(sealed_bytes(LAB/"Cadena"/f"recibo-{CHAIN[:12]}.json",CHAIN))
    dev=packet["stations"][0]["outputs"]
    if dev["development_identity"]["capture_id"]!=FROZEN_DEVELOPMENT_CAPTURE:
        raise ValueError("La muestra histórica debe ser la misma de desarrollo.")
    start,end=dev["broker_interval"]
    m=approved.mt5
    if not m.initialize(str(approved.EXE),timeout=10000):
        raise RuntimeError("Demo no disponible.")
    try:
        terminal,account=m.terminal_info(),m.account_info()
        approved.validar_demo(terminal,account)
        if account.server!=dev["development_identity"]["server"]:
            raise ValueError("No se sustituye el servidor original.")
        rows=m.history_deals_get(start,end-1,group="*EURUSD*")
        result=summarize(m,rows,start,end,account.currency)
        approved.validar_demo(m.terminal_info(),m.account_info())
    finally:
        m.shutdown()
    raw=(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode()
    digest=sha256(raw).hexdigest()
    private_immutable(LAB/"Direccion"/f"tarifa-observada-{digest[:12]}.json",raw)
    print(json.dumps({"file":f"tarifa-observada-{digest[:12]}.json",
                      "count":result["full_reconciled_round_trips"],"rates":result["rate_usd_per_standard_lot_round_trip"],
                      "coverage":[result["raw_date_min"],result["raw_date_max"]],
                      "october9":result["observed_october_09_2026_tranche_matches"]}))


if __name__=="__main__":
    main()
