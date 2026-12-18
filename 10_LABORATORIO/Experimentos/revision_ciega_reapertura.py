"""Build a private, outcome-blind review queue from the C/C2 lab graph."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

START = int(datetime(2025,1,1,tzinfo=timezone.utc).timestamp())
SALT = "ICT4-C2-2025-v1"


def key(item):
    return item["frame"],item["epoch"],item["side"],item["level"]


def score(item):
    return sha256(json.dumps([SALT,*key(item)],separators=(",",":")).encode()).hexdigest()


def candidates(db):
    sql = """SELECT b.method,b.frame,b.t,b.kind,
            json_extract(b.data,'$.direction'),json_extract(p.data,'$.level'),
            json_extract(q.data,'$.label'),c.data
        FROM nodes b
        JOIN edges x ON x.src=b.id AND x.relation='break_close' JOIN nodes c ON c.id=x.dst
        JOIN edges y ON y.src=b.id AND y.relation='broken' JOIN nodes p ON p.id=y.dst
        LEFT JOIN edges e ON e.src=b.id AND e.relation='current_boundary' LEFT JOIN nodes q ON q.id=e.dst
        WHERE b.method IN ('C','C2') AND b.t>=?
             AND (b.kind='REOPEN_JUMP' OR (b.kind='BOS' AND json_extract(b.data,'$.accepted')=1))"""
    both = defaultdict(dict)
    for m,f,t,k,s,l,b,r in db.execute(sql,(START,)):
        row=json.loads(r)
        item={"frame":f,"epoch":t,"side":s,"level":l,"kind":k,"boundary":b,
              **{n:row[n] for n in ("open","high","low","close")}}
        both[key(item)][m]=item
    grouped=defaultdict(list)
    for pair in both.values():
        c,c2=pair.get("C"),pair.get("C2")
        x=c2 or c
        if c2 and c2["kind"]=="REOPEN_JUMP":
            label="SALTO_REAPERTURA"
        elif x["boundary"]=="EXPECTED_WEEKEND_UNVERIFIED":
            label="PRIMER_CIERRE_TRAS_PAUSA"
        elif c and c2:
            label="CONTROL_CONTINUO"
        else:
            label="EFECTO_POSTERIOR"
        grouped[(x["frame"],label)].append((x,pair))
    out=[]
    for (_,label),values in grouped.items():
        for item,pair in sorted(values,key=lambda v:score(v[0]))[:3]:
            out.append((item,pair,label))
    return sorted(out,key=lambda v:score(v[0]))


def write_review(path):
    with closing(sqlite3.connect((path/"estructura.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        selected=candidates(db)
        answers=[]
        fields=["caso","marco","cierre_eje_brk","nivel","sentido","cierre_previo","apertura","maximo",
                "minimo","cierre","clasificacion_revisor","motivo"]
        with (path/"revision_ciega.csv").open("w",encoding="utf-8-sig",newline="") as fp:
            writer=csv.DictWriter(fp,fieldnames=fields)
            writer.writeheader()
            for item,pair,group in selected:
                case=score(item)[:12]
                prev=db.execute("""SELECT json_extract(data,'$.close') FROM nodes
                    WHERE method='C2' AND frame=? AND kind='CANDLE' AND t<?
                    ORDER BY t DESC LIMIT 1""",(item["frame"],item["epoch"])).fetchone()
                writer.writerow({"caso":case,"marco":item["frame"],
                    "cierre_eje_brk":datetime.fromtimestamp(item["epoch"],timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "nivel":item["level"],"sentido":item["side"],"cierre_previo":prev[0] if prev else None,
                    "apertura":item["open"],"maximo":item["high"],"minimo":item["low"],"cierre":item["close"]})
                answers.append({"case":case,"stratum":group,"C":pair.get("C",{}).get("kind"),
                                "C2":pair.get("C2",{}).get("kind")})
        (path/"clave_revision_LOCAL.json").write_text(json.dumps(answers,sort_keys=True),encoding="utf8")
        return Counter(a["stratum"] for a in answers)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    print(json.dumps(write_review(parser.parse_args().run.resolve()),sort_keys=True))
