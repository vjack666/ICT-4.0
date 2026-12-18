"""Prepare a blind local packet and a distinct rule-based control, not a human audit."""
import argparse
from collections import Counter
from contextlib import closing
import csv
from hashlib import file_digest, sha256
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile

START, END = 1735689600, 1767225600
STEP = {"D1":86400,"H4":14400,"H1":3600,"M15":900}
UNKNOWN = "SIN_EVIDENCIA"


def digest(path):
    with path.open("rb") as fp:
        return file_digest(fp,"sha256").hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()


def freeze(path,data):
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError("Frozen artifact differs; do not overwrite.")
    else:
        with path.open("xb") as fp:
            fp.write(data)
    return sha256(data).hexdigest()


def rule(case):
    """A conservative OHLC reading, never an execution/tick-path assertion."""
    side=case["side"]
    l=case["level"]
    now=case["current"]
    before=case["previous"]
    if not before or case["level_known"] is None or case["level_known"]>now["open_at"]:
        return UNKNOWN
    mode=case["continuity"]
    if mode not in {"CONTINUOUS","EXPECTED_WEEKEND_UNVERIFIED"}:
        return UNKNOWN
    sign=1 if side=="UP" else -1
    a,c,prev=(sign*(x-l) for x in (now["open"],now["close"],before["close"]))
    if c<=0 or prev>0:
        return "NO_RUPTURA"
    if mode=="EXPECTED_WEEKEND_UNVERIFIED":
        opposite=now["low"] if side=="UP" else now["high"]
        if a>0 and sign*(opposite-l)>=0:
            return "SALTO_SIN_RECRUCE"
        # A recross may be visible in OHLC, but this does not prove that the
        # calendar classification, resumption time or tick path is correct.
        return UNKNOWN
    if a>0:
        return UNKNOWN
    return "CRUCE_EN_CIERRE"


def parse_day(value):
    from datetime import datetime,timezone
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def original_bundle(run, db):
    with (run/"revision_ciega.csv").open(encoding="utf-8-sig",newline="") as fp:
        listing=list(csv.DictReader(fp))
    items=[]
    for a in listing:
        t, f, l, side = parse_day(a["cierre_eje_brk"]),a["marco"],float(a["nivel"]),a["sentido"]
        if not START<=t<END or f not in STEP or side not in ("UP","DOWN"):
            raise ValueError("Case is outside the frozen development control.")
        rows=db.execute("""SELECT t,data FROM nodes WHERE method='C' AND frame=? AND kind='CANDLE'
            AND t<=? AND t>=? ORDER BY t""",(f,t,t-10*STEP[f])).fetchall()
        if len(rows)<2 or rows[-1][0]!=t:
            raise ValueError("Observed prefix incomplete.")
        candles=[]
        for at,data in rows:
            r=json.loads(data)
            if r["closed_by_broker_epoch"]!=at or at>t:
                raise ValueError("Later or inconsistent candle.")
            candles.append({"open_at":r["open_broker_epoch"],"known_at":at,
                            **{k:r[k] for k in ("open","high","low","close")}})
        now,previous=candles[-1],candles[-2]
        for name,k in (("apertura","open"),("maximo","high"),("minimo","low"),("cierre","close")):
            if float(a[name])!=now[k]:
                raise ValueError("Blind case does not match the stored candle.")
        if float(a["cierre_previo"])!=previous["close"]:
            raise ValueError("Previous close changed.")
        evidence=db.execute("""SELECT DISTINCT p.t, json_extract(p.data,'$.pivot_open_broker_epoch')
            FROM nodes x JOIN edges e ON e.src=x.id AND e.relation='broken' JOIN nodes p ON p.id=e.dst
            WHERE x.method IN ('C','C2') AND x.frame=? AND x.t=? AND p.t<=?
              AND json_extract(p.data,'$.level')=? AND json_extract(p.data,'$.direction')=?""",
            (f,t,now["open_at"],l,side)).fetchall()
        known, origin=evidence[0] if len(evidence)==1 else (None,None)
        boundary=db.execute("""SELECT json_extract(data,'$.label') FROM nodes
            WHERE method='C2' AND frame=? AND t=? AND kind='BOUNDARY'""",(f,t)).fetchone()
        continuous=now["open_at"]-previous["open_at"]==STEP[f]
        items.append({"id":a["caso"],"frame":f,"cut":t,"level":l,"side":side,
              "level_known":known,"level_origin":origin,"prefix":candles[:-2],"previous":previous,
              "current":now,"continuity":boundary[0] if boundary else "CONTINUOUS" if continuous else "UNRESOLVED_GAP"})
    if len(items)!=30 or len({x["id"] for x in items})!=30:
        raise ValueError("Expected exactly the frozen 30 unique cases.")
    return items


def prepare(run):
    receipt=json.loads((run/"recibo.json").read_bytes())
    path=run/"estructura.sqlite3"
    if digest(path)!=receipt["sqlite_sha256"] or receipt["entry_authorized"]:
        raise ValueError("Source does not match sealed observation-only receipt.")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        cases=original_bundle(run,db)
    # Seal packet and labels first; read the sealed answer key only afterward.
    dest=run/"Revision_Ciega"
    dest.mkdir(exist_ok=True)
    packet=freeze(dest/"evidencia_ciega.json",encode({"axis":"BROKER", "cases":cases}))
    labels={case["id"]:rule(case) for case in cases}
    label_hash=freeze(dest/"control_mecanico_sellado.json",encode(labels))
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        copy=Path(tmp)/"restaurada.sqlite3"
        shutil.copyfile(path,copy)
        if digest(copy)!=receipt["sqlite_sha256"]:
            raise ValueError("Copy differs.")
        with closing(sqlite3.connect(copy.as_uri()+"?mode=ro",uri=True)) as db:
            if db.execute("PRAGMA quick_check").fetchone()!=("ok",):
                raise ValueError("Copy failed SQLite integrity.")
            if original_bundle(run,db)!=cases:
                raise ValueError("Same-cut reconstruction changed after restore.")
    answers={a["case"]:a for a in json.loads((run/"clave_revision_LOCAL.json").read_bytes())}
    if set(answers)!=set(labels):
        raise ValueError("Sealed IDs do not match key.")
    paired=Counter()
    for k, truth in labels.items():
        if truth==UNKNOWN:
            paired["indeterminados"]+=1
            continue
        wanted=truth=="CRUCE_EN_CIERRE"
        orig=answers[k]["C"]=="BOS"
        new=answers[k]["C2"]=="BOS"
        paired[("ambos_aciertan" if orig==wanted else "ambos_fallan") if orig==new else
              "C2_corrige" if new==wanted else "C2_elimina_valida_o_admite_invalida"]+=1
    result={"packet_sha256":packet,"labels_sha256":label_hash,"source_sha256":digest(path),
            "assessed_automatically":len(labels),"labels":dict(Counter(labels.values())),
            "matched":dict(paired),"restored_same_cases":True,"human_review_complete":False,
            "opened_oos":False,"entry_authorized":False}
    freeze(dest/"recibo_preparacion.json",encode(result))
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    args=parser.parse_args()
    print(json.dumps(prepare(args.run.resolve()),sort_keys=True))
