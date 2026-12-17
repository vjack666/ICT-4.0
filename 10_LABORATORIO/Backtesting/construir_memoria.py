"""Build, audit and export local ICT market memory backed by an immutable event log."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
from datetime import datetime
from hashlib import sha256
from heapq import merge
from pathlib import Path
import argparse
import json
import sqlite3
import subprocess
import sys
from tempfile import NamedTemporaryFile

from exportar_pelicula import ROOT, FRAMES, canonical, lab_frame, validate
from bos_observacion import structure,structure_with_choch
from verificar_secuencia_lab import trace

sys.path.insert(0,str(ROOT/"04_MOTOR_TECNICO/Memoria"))
from estado_mercado import ENGINE, FRAME_ORDER, apply, empty, frame_timeline, slim, stable

LOCAL=(ROOT/"10_LABORATORIO/Backtesting/Local/Memoria").resolve()
SOURCE=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
STORE_SCHEMA="""
CREATE TABLE meta(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL);
CREATE TABLE events(seq INTEGER PRIMARY KEY, available INTEGER NOT NULL, frame TEXT NOT NULL,
                    object_id TEXT, kind TEXT NOT NULL, body TEXT NOT NULL);
CREATE INDEX time_idx ON events(available,seq);
CREATE INDEX object_idx ON events(object_id,seq);
CREATE TABLE checkpoints(seq INTEGER PRIMARY KEY, available INTEGER NOT NULL, body TEXT NOT NULL, hash TEXT NOT NULL);
CREATE INDEX checkpoint_time ON checkpoints(available,seq);
CREATE TRIGGER events_immutable_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'immutable event'); END;
CREATE TRIGGER events_immutable_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'immutable event'); END;
CREATE TRIGGER events_write_closed BEFORE INSERT ON events WHEN EXISTS(SELECT 1 FROM meta) BEGIN SELECT RAISE(ABORT,'sealed log'); END;
CREATE TRIGGER checkpoints_write_closed BEFORE INSERT ON checkpoints WHEN EXISTS(SELECT 1 FROM meta) BEGIN SELECT RAISE(ABORT,'sealed checkpoint'); END;
CREATE TRIGGER checkpoints_immutable_update BEFORE UPDATE ON checkpoints BEGIN SELECT RAISE(ABORT,'immutable checkpoint'); END;
CREATE TRIGGER checkpoints_immutable_delete BEFORE DELETE ON checkpoints BEGIN SELECT RAISE(ABORT,'immutable checkpoint'); END;
CREATE TRIGGER meta_immutable_update BEFORE UPDATE ON meta BEGIN SELECT RAISE(ABORT,'sealed manifest'); END;
CREATE TRIGGER meta_immutable_delete BEFORE DELETE ON meta BEGIN SELECT RAISE(ABORT,'sealed manifest'); END;
"""


def digest(v):
    return sha256(canonical(v)).hexdigest()


def order(e):
    return e["available_at"],FRAME_ORDER[e["frame"]]


def streams(capture,prefix=None):
    results=[]
    for frame,seconds in FRAMES.items():
        rows=capture["frames"][frame]["rows"]
        if prefix is not None:
            rows=[r for r in rows if r["closed_by_broker_epoch"]<=prefix]
        if not rows:
            continue
        view={**capture, "frames":{**capture["frames"],frame:{"rows":rows}}}
        d=lab_frame(rows,seconds)
        pivots=structure(rows,seconds)["pivots"]
        setups=trace(d["bars"],d["events"],seconds)
        results.append(frame_timeline(view,frame,d,pivots,setups))
    return merge(*results,key=order)


def integrate(state,e):
    if e["kind"]=="SCENARIO" and e["payload"]["state"]=="RUPTURA":
        parent_frames=list(FRAME_ORDER)[:FRAME_ORDER[e["frame"]]]
        context={}
        for f in parent_frames:
            p=state[f]
            zones=sorted((x for x in p["objects"].values() if x["type"]=="FVG"),key=lambda x:(x["known"],x["id"]))
            context[f]={"last_close":p["last_time"],"structure":p["structure"],
                        "fvg_id":zones[-1]["id"] if zones else None}
        e["payload"]={**e["payload"],"parent_context_at_birth":context}
    apply(state,e)
    return e


def open_ro(path):
    return closing(sqlite3.connect(path.resolve(strict=True).as_uri()+"?mode=ro",uri=True))


def metadata(db):
    return json.loads(db.execute("SELECT body FROM meta").fetchone()[0])


def build(path, capture, revision):
    path=path.resolve()
    if not path.is_relative_to(LOCAL):
        raise ValueError("El almacén debe estar en el laboratorio local.")
    path.parent.mkdir(parents=True,exist_ok=True)
    state=empty()
    counts=Counter()
    stream_hash=sha256()
    last=seq=saved=0
    with NamedTemporaryFile(dir=path.parent,suffix=".sqlite3",delete=False) as f:
        staged=Path(f.name)
    try:
        db=sqlite3.connect(staged)
        try:
            db.executescript(STORE_SCHEMA)
            with db:
                for seq,event in enumerate(streams(capture),1):
                    stamp=event["available_at"]
                    if last and last!=stamp and seq-saved>=2048:
                        payload=canonical(state)
                        db.execute("INSERT INTO checkpoints VALUES (?,?,?,?)",
                                   (seq-1,last,payload.decode(),sha256(payload).hexdigest()))
                        saved=seq-1
                    event=integrate(state,event)
                    payload=canonical(event)
                    stream_hash.update(payload+b"\n")
                    db.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",(seq,stamp,event["frame"],event["object_id"],
                                                                        event["kind"],payload.decode()))
                    counts[event["kind"]]+=1
                    last=stamp
                payload=canonical(state)
                db.execute("INSERT OR IGNORE INTO checkpoints VALUES (?,?,?,?)",
                           (seq,last,payload.decode(),sha256(payload).hexdigest()))
                manifest={"schema":"ict4.memoria/1","capture_id":capture["capture_id"],"symbol":capture["symbol"],
                          "row_sha256":capture["row_sha256"],"engine":ENGINE,"revision":revision,
                          "event_sha256":stream_hash.hexdigest(),"event_count":seq,"counts":dict(counts),
                          "mode":"OBSERVE_ONLY_NO_ORDER","entry_authorized":False,"last_close":last}
                db.execute("INSERT INTO meta VALUES (1,?)",(canonical(manifest).decode(),))
        finally:
            db.close()
        if path.exists():
            with open_ro(path) as db:
                if metadata(db)!=manifest:
                    raise ValueError("El almacén ya existe y no corresponde a la misma ejecución.")
        else:
            staged.rename(path)
        return manifest
    finally:
        staged.unlink(missing_ok=True)


def restore(db,cut,use_checkpoint=True):
    saved=db.execute("SELECT seq,body,hash FROM checkpoints WHERE available<=? ORDER BY available DESC,seq DESC LIMIT 1",
                     (cut,)).fetchone() if use_checkpoint else None
    state=empty()
    seq=0
    if saved:
        seq,body,expected=saved
        if sha256(body.encode()).hexdigest()!=expected:
            raise RuntimeError("Punto de restauración alterado.")
        state=json.loads(body)
    for body, in db.execute("SELECT body FROM events WHERE seq>? AND available<=? ORDER BY seq",(seq,cut)):
        apply(state,json.loads(body))
    return state


def audit(path,capture):
    with open_ro(path) as db:
        m=metadata(db)
        actual=sha256()
        for body, in db.execute("SELECT body FROM events ORDER BY seq"):
            actual.update(body.encode()+b"\n")
        if actual.hexdigest()!=m["event_sha256"] or m["row_sha256"]!=capture["row_sha256"]:
            raise RuntimeError("No coinciden integridad de eventos y captura.")
        clock=capture["frames"]["M15"]["rows"]
        anchors=tuple(clock[len(clock)*p//5]["closed_by_broker_epoch"] for p in (1,2,4))
        for cut in anchors:
            expected=empty()
            for e in streams(capture,cut):
                integrate(expected,e)
            # Byte-canonical comparison normalizes Dict insertion orders; immutable audit is separate.
            if canonical(restore(db,cut))!=canonical(expected) or canonical(restore(db,cut,False))!=canonical(expected):
                raise RuntimeError("El replay truncado o la restauración discrepan.")
        if canonical(restore(db,m["last_close"]))!=canonical(restore(db,m["last_close"],False)):
            raise RuntimeError("Restauración final divergente.")
        return {**m,"prefix_checks":len(anchors),"restoration_checks":len(anchors)+1,
                "checkpoints":db.execute("SELECT COUNT(*) FROM checkpoints").fetchone()[0]}


def publication(dbpath,capture,date,count=320):
    # Date is expressed in broker labels, not converted to civil UTC.
    from datetime import timezone
    at=int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())
    ticks=[r["closed_by_broker_epoch"] for r in capture["frames"]["M15"]["rows"]
           if r["closed_by_broker_epoch"]>=at][:count]
    if len(ticks)<3:
        raise ValueError("No hay muestra de replay para esa fecha.")
    with open_ro(dbpath) as db:
        state=restore(db,ticks[0]-1)
        snapshots=[]
        cursor=iter(db.execute("SELECT body FROM events WHERE available>=? AND available<=? ORDER BY seq",(ticks[0],ticks[-1])))
        row=next(cursor,None)
        e=json.loads(row[0]) if row else None
        for t in ticks:
            notes=[]
            while e is not None and e["available_at"]<=t:
                apply(state,e)
                if e["kind"]!="CANDLE":
                    notes.append(e)
                row=next(cursor,None)
                e=json.loads(row[0]) if row else None
            snapshots.append({"at":t,"frames":slim(state),"events":notes})
        identities=set()
        for snap in snapshots:
            for state_frame in snap["frames"].values():
                identities.update(x["id"] for x in state_frame["recent_objects"])
                identities.update(state_frame["scenarios"])
                identities.update(state_frame[k]["id"] for k in ("last_bos","last_choch") if state_frame[k])
            identities.update(ev["object_id"] for ev in snap["events"] if ev["object_id"])
        histories={obj:[json.loads(body) for body, in
                        db.execute("SELECT body FROM events WHERE object_id=? ORDER BY seq",(obj,))]
                   for obj in sorted(identities)}
        end=ticks[-1]
        frames={}
        for name,seconds in FRAMES.items():
            all_rows=capture["frames"][name]["rows"]
            recent=[r for r in all_rows if r["closed_by_broker_epoch"]<=end]
            recent=recent[-700:] if name=="M15" else recent[-130:]
            frames[name]={"seconds":seconds,"bars":[{"time":r["open_broker_epoch"],
                   "known":r["closed_by_broker_epoch"],**{k:r[k] for k in ("open","high","low","close")}}
                   for r in recent]}
        return {"schema":"ict4.estacion/1","meta":metadata(db),"snapshots":snapshots,"frames":frames,"histories":histories}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("captures",nargs="+",type=Path)
    p.add_argument("--desde",default="2025-06-05")
    p.add_argument("--ventana",type=int,default=320)
    p.add_argument("--sin-auditoria",action="store_true")
    p.add_argument("--almacen-existente",type=Path,help="Exportar otra ventana sin recalcular el almacén")
    args=p.parse_args()
    if not 10<=args.ventana<=720:
        p.error("Seleccione entre 10 y 720 velas para el navegador.")
    if args.almacen_existente and (len(args.captures)!=1 or not args.almacen_existente.resolve().is_relative_to(LOCAL)):
        p.error("Para exportar usa un solo archivo de captura y un almacén del laboratorio.")
    revision=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
    reports=[]
    for requested in args.captures:
        source=requested.resolve(strict=True)
        if not source.is_relative_to(SOURCE) or source.name!="velas.json":
            p.error("Usa capturas selladas locales.")
        capture=validate(json.loads(source.read_bytes()))
        if source.parent.name!=capture["capture_id"]:
            p.error("La captura no corresponde a su carpeta.")
        key=stable(ENGINE,capture["capture_id"],revision)
        dbpath=args.almacen_existente or LOCAL/(capture["symbol"]+"-"+key[:12]+".sqlite3")
        if args.almacen_existente:
            with open_ro(dbpath) as db:
                manifest=metadata(db)
            if manifest["capture_id"]!=capture["capture_id"] or manifest["row_sha256"]!=capture["row_sha256"]:
                p.error("El almacén y la captura no coinciden.")
            reports.append(manifest)
        else:
            print("Construyendo",capture["symbol"],flush=True)
            manifest=build(dbpath,capture,revision)
            print("Verificando",capture["symbol"],manifest["event_count"],flush=True)
            reports.append(manifest if args.sin_auditoria else audit(dbpath,capture))
        station=publication(dbpath,capture,args.desde,args.ventana)
        payload=canonical(station)+b"\n"
        path=LOCAL/f"{capture['symbol']}-{sha256(payload).hexdigest()[:12]}-estacion.json"
        if not path.exists():
            with path.open("xb") as h:
                h.write(payload)
        elif path.read_bytes()!=payload:
            raise RuntimeError("La estación archivada no coincide.")
        print(path,flush=True)
    print(json.dumps(reports,ensure_ascii=True))


if __name__=="__main__":
    main()
