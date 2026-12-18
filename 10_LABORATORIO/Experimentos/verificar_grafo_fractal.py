"""Independent SQL checks of the persisted graph; no detector imports."""
from contextlib import closing
from pathlib import Path
from hashlib import file_digest
import argparse, json, sqlite3

QUERIES = {
    "future_fractal": """SELECT count(*) FROM nodes WHERE kind='FRACTAL' AND
        NOT (json_extract(data,'$.origin_at')<json_extract(data,'$.extreme_at')
        AND json_extract(data,'$.extreme_at')<t AND json_extract(data,'$.confirmation_at')=t)""",
    "direction_without_accepted_bos": """SELECT count(*) FROM nodes b
        WHERE b.kind='BIAS' AND json_extract(b.data,'$.state') IN ('BULLISH','BEARISH')
        AND NOT EXISTS(SELECT 1 FROM edges e JOIN nodes d ON d.id=e.dst
          WHERE e.src=b.id AND e.relation='active_structure' AND d.kind='BOS' AND d.t<=b.t
          AND json_extract(d.data,'$.accepted')=1 AND
          (json_extract(d.data,'$.direction')='UP')=(json_extract(b.data,'$.state')='BULLISH'))""",
    "bad_cross_frame": """SELECT count(*) FROM edges e JOIN nodes b ON b.id=e.src
        JOIN nodes d ON d.id=e.dst WHERE substr(e.relation,1,14)='context_as_of_'
        AND (b.method<>d.method OR e.relation<>'context_as_of_'||d.frame OR b.frame=d.frame
         OR b.kind<>'BIAS' OR d.kind<>'BIAS' OR d.t>b.t OR EXISTS (
           SELECT 1 FROM nodes later WHERE later.method=d.method AND later.frame=d.frame
           AND later.kind='BIAS' AND later.t>d.t AND later.t<=b.t))""",
    "c2_structural_break_already_beyond_at_reopen": """SELECT count(*) FROM nodes b
       JOIN edges e ON e.src=b.id AND e.relation='current_boundary' JOIN nodes q ON q.id=e.dst
       JOIN edges x ON x.src=b.id AND x.relation='break_close' JOIN nodes c ON c.id=x.dst
       JOIN edges y ON y.src=b.id AND y.relation='broken' JOIN nodes p ON p.id=y.dst
       WHERE b.method='C2' AND b.kind IN ('BOS','CHoCH') AND json_extract(b.data,'$.accepted')=1
       AND json_extract(q.data,'$.label')='EXPECTED_WEEKEND_UNVERIFIED' AND
       CASE WHEN json_extract(b.data,'$.direction')='UP'
            THEN json_extract(c.data,'$.open')>json_extract(p.data,'$.level')
            ELSE json_extract(c.data,'$.open')<json_extract(p.data,'$.level') END""",
    "orders_enabled": """SELECT count(*) FROM nodes WHERE kind='BIAS'
        AND json_extract(data,'$.entry_authorized') IS NOT 0""",
}

def verify(root):
    p=root/"estructura.sqlite3"
    receipt=json.loads((root/"recibo.json").read_bytes())
    with p.open("rb") as fp:
        actual=file_digest(fp,"sha256").hexdigest()
    if actual!=receipt["sqlite_sha256"]:
        raise RuntimeError("Persisted graph does not match receipt.")
    with closing(sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)) as db:
        stats={k:db.execute(q).fetchone()[0] for k,q in QUERIES.items()}
        stats["bad_edges"]=db.execute("""SELECT count(*) FROM edges e
            LEFT JOIN nodes s ON s.id=e.src LEFT JOIN nodes d ON d.id=e.dst
            WHERE s.id IS NULL OR d.id IS NULL OR d.t>s.t OR (d.t=s.t AND d.rowid>=s.rowid)
            """).fetchone()[0]
        stats["node_receipt_difference"]=db.execute("SELECT count(*) FROM nodes").fetchone()[0]-receipt["database_nodes"]
        stats["edge_receipt_difference"]=db.execute("SELECT count(*) FROM edges").fetchone()[0]-receipt["database_edges"]
        if db.execute("PRAGMA quick_check").fetchone()[0]!="ok" or any(stats.values()):
            raise RuntimeError(stats)
        across=db.execute("""SELECT b.method,b.frame,count(*),
             sum(CASE WHEN json_extract(b.data,'$.direction')='UP'
                        THEN json_extract(c.data,'$.open')>json_extract(p.data,'$.level')
                      ELSE json_extract(c.data,'$.open')<json_extract(p.data,'$.level') END)
            FROM nodes b
            JOIN edges e ON e.src=b.id AND e.relation='current_boundary'
            JOIN nodes q ON q.id=e.dst
            JOIN edges x ON x.src=b.id AND x.relation='break_close' JOIN nodes c ON c.id=x.dst
            JOIN edges y ON y.src=b.id AND y.relation='broken' JOIN nodes p ON p.id=y.dst
            WHERE b.kind='BOS' AND json_extract(b.data,'$.accepted')=1
            AND json_extract(q.data,'$.label')='EXPECTED_WEEKEND_UNVERIFIED' AND b.t>=1735689600
            GROUP BY b.method,b.frame ORDER BY b.method,b.frame""").fetchall()
    return {"errors":stats,"provisional_weekend_bos":[
        {"method":m,"frame":f,"count":n,"opened_beyond_level":j} for m,f,n,j in across]}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--cut",type=int,help="Cut on the sealed broker-close epoch axis")
    p.add_argument("--method",choices=("A","B","C","D","C2"),default="C")
    p.add_argument("--frame",choices=("D1","H4","H1","M15"),default="D1")
    a=p.parse_args()
    if a.cut is None:
        print(json.dumps(verify(a.run.resolve()),sort_keys=True))
    else:
        # Query only nodes known as of the requested cut. Optional higher-frame
        # context appears as incoming targets, never as a future candle.
        database=(a.run.resolve()/"estructura.sqlite3").as_uri()+"?mode=ro"
        with closing(sqlite3.connect(database,uri=True)) as db:
            visible=db.execute("""SELECT id,kind,t,data FROM nodes WHERE method=? AND frame=? AND t<=?
                               ORDER BY t,rowid""",(a.method,a.frame,a.cut)).fetchall()
            links=db.execute("""SELECT e.src,e.relation,e.dst FROM edges e
                JOIN nodes s ON s.id=e.src JOIN nodes d ON d.id=e.dst WHERE s.method=? AND s.frame=?
                AND s.t<=? AND d.t<=? ORDER BY s.t,e.rowid""",
                (a.method,a.frame,a.cut,a.cut)).fetchall()
            known={x[0] for x in visible}
            for ref in sorted({rel[2] for rel in links}-known):
                cross=db.execute("SELECT id,kind,t,data FROM nodes WHERE id=? AND t<=?",(ref,a.cut)).fetchone()
                if cross is None:
                    raise RuntimeError("Missing evidence at cut.")
                visible.append(cross)
        print(json.dumps({"axis":"BROKER","cut":a.cut,"nodes":[
            [ref,k,t,json.loads(v)] for ref,k,t,v in visible],"edges":links},sort_keys=True))
