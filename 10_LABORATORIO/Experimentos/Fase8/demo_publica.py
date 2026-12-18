"""Generate and audit a wholly artificial phase-8 market; no MT5, network or private inputs."""
from collections import defaultdict
import argparse
import json
from pathlib import Path
import sys

import auditar as audit_mod
import construir_memoria as memory
import reproducir as replay
import visor as viewer
import replay as deterministic
from visor_determinista import report as deterministic_report
from expectativas import MODE, digest
from contrato_velas import PROVIDER, SERVER, FRAMES, canonical, same_rows, seal

SEEDS={"EURUSD":1701,"GBPUSD":6007,"USDJPY":8101}
DATASET="SYNTHETIC_ICT4_F8_V1"
START=946684800
DAYS=220


def samples(symbol):
    """Fixed integer LCG and explicit injected holes. Symbols are test labels, not quotes."""
    seed=SEEDS[symbol]
    units=100000 if symbol=="USDJPY" else 10000
    def draw(n):
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return (seed>>9)%n
    buckets={f:{} for f in FRAMES}
    close=units
    for i in range(DAYS*96):
        t=START+i*900; day,minute=divmod(i,96)
        drift=(3 if (day//5)%2==0 else -3)
        opened=close
        body=draw(25)-12+drift
        close=opened+body
        high=max(opened,close)+draw(5)
        low=min(opened,close)-draw(5)
        # The omitted rows were never made available to the engine.
        if day%9 in (4,5) and 48<=minute<64:
            continue
        for f,seconds in FRAMES.items():
            key=t-t%seconds
            a=buckets[f]
            if key not in a:
                a[key]=[opened,high,low,close]
            else:
                v=a[key];v[1]=max(v[1],high);v[2]=min(v[2],low);v[3]=close
    head=START+DAYS*86400
    frames={}
    for frame,seq in buckets.items():
        marks=list(seq)
        rows=[{"open_broker_epoch":t,"closed_by_broker_epoch":e,
               **dict(zip(("open","high","low","close"),(v/units for v in seq[t])))}
              for t,e in zip(marks,marks[1:]+[head])]
        frames[frame]={"rows":rows,"excluded_head_broker_epoch":head,"latest_closed_by_utc_epoch":head}
    # These strings satisfy the existing wire validator only; the source is explicitly fictitious.
    item={"schema":"ict4.ohlc/1","dataset_kind":DATASET,"server":SERVER,"provider":PROVIDER,
          "broker":"ForexClub","account_mode":"DEMO","symbol":symbol,"mode":MODE,"entry_authorized":False,
          "cutoff_utc_epoch":head,"clock":{"offset_seconds_observed":0},"source_revision":digest(DATASET),
          "frames":frames}
    item["row_sha256"]=same_rows(item)
    return seal(item)


def provision_demo():
    # Use an independent private subtree. Synthetic candles must never be found by active snapshot globbing.
    parent=(replay.ROOT/"10_LABORATORIO/Backtesting/Local").resolve()
    store=(parent/"Auditoria_Sintetica_Fase8").resolve()
    if not store.is_relative_to(parent):
        raise ValueError("Unexpected demo location.")
    source=(store/"Insumos").resolve()
    if not source.is_relative_to(store):
        raise ValueError("Demo capture folder escaped.")
    for module in (memory,replay,audit_mod,viewer,deterministic):
        module.LOCAL=store
    for module in (replay,audit_mod,viewer,deterministic):
        module.SOURCE=source
    return store,source


def demo(symbol, *, checks, browser=None):
    store,source=provision_demo()
    c=samples(symbol)
    prefix=source/c["capture_id"]
    prefix.mkdir(parents=True,exist_ok=True)
    replay.private_immutable(prefix/"velas.json",canonical(c)+bytes([10]))
    dbpath=store/f"{symbol}-{c['capture_id'][4:16]}.sqlite3"
    manifest=memory.build(dbpath,c,digest(DATASET))
    with memory.open_ro(dbpath) as db:
        _,changes,report=replay.verify_and_walk(db,manifest,c)
    report["dataset_kind"]=DATASET
    report["scope"]="SYNTHETIC_OBSERVATION_NOT_MARKET_NOT_OOS"
    dest=store/"Fase8"
    dest.mkdir(exist_ok=True)
    path=dest/f"{symbol}-{report['replay_sha256'][:12]}-informe-sintetico.json"
    replay.private_immutable(path,canonical(report)+bytes([10]))
    visual_report, cursor=deterministic_report(dbpath)
    h=viewer.document(visual_report, cursor_store=dbpath)
    if browser is not None:
        from probar_visor import check
        check(visual_report,browser,cursor_store=dbpath)
    audit=audit_mod.audit(dbpath, synthetic=True) if checks else None
    return {"dataset":DATASET,"symbol":symbol,"closed_m15":report["ticks"]["m15"],"outcomes":report["summary"],
            "changes":len(changes),"row_sha256":c["row_sha256"],"replay_sha256":report["replay_sha256"],
            "state_sha256":report["state_sha256"],"report":str(path.relative_to(replay.ROOT)),
            "viewer":str(h.relative_to(replay.ROOT)),"technical_audit":audit,
            "deterministic_viewer":{"state_sha256":cursor["state_sha256"],
                                    "outcomes":cursor["summary"],"closed_m15":cursor["closed_m15"]}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--par",action="append",choices=tuple(SEEDS),help="Repeat to select symbols; default all three.")
    p.add_argument("--auditar",action="store_true",help="Check three independent prefixes and persisted restart.")
    p.add_argument("--browser",type=Path,help="Optional local Edge/Chromium binary for offline headless UI tests.")
    args=p.parse_args()
    manifest=json.loads(Path(__file__).with_name("manifiesto_demo_publica.json").read_bytes())
    if manifest["dataset"]!=DATASET:
        raise ValueError("Fixture manifest version mismatch.")
    for symbol in args.par or SEEDS:
        actual=demo(symbol,checks=args.auditar,browser=args.browser)
        expected=manifest["expected"][symbol]
        if any(actual[key]!=value for key,value in expected.items()):
            raise ValueError(f"Synthetic benchmark mismatch for {symbol}.")
        print(json.dumps({**actual,"manifest_verified":True},sort_keys=True),flush=True)


if __name__=="__main__":
    main()
