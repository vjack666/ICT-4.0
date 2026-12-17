"""Project one broker-wall-time day from the complete replay; never schedules or sends it."""
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys

from reproducir import LOCAL, SOURCE, MODE, SCHEMA, metadata, open_ro, validate, verify_and_walk, private_immutable
from expectativas import briefing, canonical, digest


def project(store, day):
    if not store.is_relative_to(LOCAL):
        raise ValueError("Expected local sealed laboratory memory.")
    day=date.fromisoformat(day)
    beginning=int(datetime.combine(day,datetime.min.time(),timezone.utc).timestamp())
    end=beginning+86400
    window={"opening":None,"changes":[],"m15_closes":0}

    def collect(state, step, recent):
        t=step["cut"]
        if not beginning<=t<end:
            return
        if step["m15"]:
            window["m15_closes"]+=1
        if window["opening"] is not None:
            window["changes"].extend(recent)
        elif step["m15"]:
            window["opening"]=briefing(state)
            window["changes_on_initial_close"]=recent

    with open_ro(store) as db:
        manifest=metadata(db)
        source=(SOURCE/manifest["capture_id"]/"velas.json").resolve(strict=True)
        if not source.is_relative_to(SOURCE):
            raise ValueError("Source escaped private directory.")
        capture=validate(json.loads(source.read_bytes()))
        verify_and_walk(db,manifest,capture,cut=end-1,projection=collect)
    return {"schema":SCHEMA,"symbol":manifest["symbol"],"day_broker_label":day.isoformat(),
            "status":"LECTURA_DISPONIBLE" if window["opening"] else "SIN_CIERRE_M15",
            "mode":MODE,"entry_authorized":False,"memory_source_sha256":manifest["event_sha256"],**window}


if __name__=="__main__":
    packet=project(Path(sys.argv[1]).resolve(strict=True),sys.argv[2])
    local=(LOCAL/"Fase8").resolve()
    if not local.is_relative_to(LOCAL):
        raise ValueError("Output escaped lab.")
    local.mkdir(exist_ok=True)
    name=f"{packet['symbol']}-{packet['day_broker_label']}-{digest(packet)[:12]}-ficha-diaria.json"
    data=canonical(packet)+bytes([10])
    private_immutable(local/name,data)
    print(json.dumps({"path":name,"status":packet["status"],"bytes":len(data),
                      "m15_closes":packet["m15_closes"],"changes":len(packet["changes"]),
                      "opening":packet["opening"]["cut"] if packet["opening"] else None}))
