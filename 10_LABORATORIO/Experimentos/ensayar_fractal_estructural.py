"""Run on Eva from the repo root; no network, no OOS, no orders."""
from bisect import bisect_right
from collections import Counter
from contextlib import closing
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from statistics import median
from math import log
from time import perf_counter
import argparse, json, sqlite3, sys, tempfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Experimentos/Intradia"))
from cadena_piloto import sealed,FROZEN_DEVELOPMENT_CAPTURE
import pivote_por_movimiento  # registers existing module locations
from fractal_estructural import canonical,run_frame,T,O,VARIANTS

FRAMES={"D1":86400,"H4":14400,"H1":3600,"M15":900}
START,SPLIT,END=(int(datetime(y,1,1,tzinfo=timezone.utc).timestamp()) for y in (2024,2025,2026))
BASE=ROOT/"10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Bias_D1"
COLORS={"BULLISH":"#59cc94","BEARISH":"#ec7b81","NEUTRAL":"#699ae4","TRANSITION":"#e4b355","UNKNOWN":"#909aaa"}


def digests(rows, step, scale, method, frame, start):
    h=sha256()
    readings={}
    def record(ref,m,f,k,t,data,links):
        if t not in readings: readings[t]=h.copy()
        h.update(canonical([ref,k,t,data,links])+b"\n")
    run_frame(rows,step,scale,method,frame,start,record)
    return h.hexdigest(),{t:(readings[next_t].hexdigest() if next_t is not None else h.hexdigest())
                           for t,next_t in zip(readings,list(readings)[1:]+[None])}


def read_at(con, method, frame, cut):
    mode=con.execute("""SELECT id, t, data FROM nodes WHERE method=? AND frame=? AND kind='BIAS'
                            AND t<=? ORDER BY t DESC LIMIT 1""",(method,frame,cut)).fetchone()
    if not mode:
        return None
    parents=con.execute("""SELECT e.relation,n.id,n.t,n.kind,n.data FROM edges e JOIN nodes n ON e.dst=n.id
                                WHERE e.src=? AND n.t<=? ORDER BY e.relation,n.id""",(mode[0],cut)).fetchall()
    return {"id":mode[0],"known_at":mode[1],"bias":json.loads(mode[2]),"evidence":[
        {"relation":p[0],"id":p[1],"known_at":p[2],"kind":p[3]} for p in parents]}


def render(summary, d1):
    html=['<!doctype html><meta charset=utf-8><title>ICT4 · Comparación de fractales</title>',
          '<style>body{background:#151c29;color:#eef4ff;font:16px system-ui;margin:5vw} svg{max-width:100%;height:auto} th,td{padding:.45rem;text-align:right} small{color:#bcc8de}</style>',
          '<h1>ICT 4.0 · Comparación de fractales</h1><p>EUR/USD, enero–diciembre de 2025. Eje horario del archivo. Solo laboratorio.</p>',
          '<p>'+ ' &nbsp; '.join(f'<span style="color:{v}">{k}</span>' for k,v in COLORS.items())+'</p>']
    for m in summary:
        pixels=[]
        for t,state,_ in d1[m]:
            if t<SPLIT: continue
            x=(t-SPLIT)//86400
            pixels.append(f'<rect x="{x}" y="1" width="1" height="15" fill="{COLORS[state]}"><title>{datetime.fromtimestamp(t,timezone.utc):%Y-%m-%d}: {state}</title></rect>')
        html.append(f'<h3>{m}</h3><svg viewBox="0 0 365 17" width="900" role="img" aria-label="Estado D1 variante {m}">'+''.join(pixels)+'</svg>')
    html.append('<p><small>Espacio negro: día sin cierre D1 observado, no imputado.</small></p>')
    html.append('<table><tr><th>Var.</th><th>Escala</th><th>Extremos</th><th>Mediana de latencia (velas)</th><th>BOS local</th><th>Sesgo direccional / cortes</th></tr>')
    for m in summary:
        for f in FRAMES:
            s=summary[m][f]; c=Counter(s["counts"])
            html.append(f'<tr><td>{m}</td><td>{f}</td><td>{c["extremes"]}</td><td>{s["latency_bars_median"]}</td><td>{c["BOS_local"]}</td><td>{c["BULLISH"]+c["BEARISH"]}/{sum(c[state] for state in COLORS)}</td></tr>')
    return ''.join(html)+"</table>"


def main(methods=VARIANTS):
    p=ROOT/"03_DATOS_MERCADO/Snapshots/Local"/FROZEN_DEVELOPMENT_CAPTURE/"velas.json"
    raw=p.read_bytes()
    cap=sealed.validate(json.loads(raw))
    assert cap["symbol"]=="EURUSD" and cap["capture_id"]==FROZEN_DEVELOPMENT_CAPTURE
    rows={f:[r for r in cap["frames"][f]["rows"] if START<=r[O]<r[T]<END] for f in FRAMES}
    scales={f:median(log(r["high"]/r["low"]) for r in vv if r[T]<SPLIT) for f,vv in rows.items()}
    assert all(0<x<1 for x in scales.values())
    hashes,summary,series,cost={},{},{},{}
    BASE.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        db=Path(tmp)/"estructura.sqlite3"
        with closing(sqlite3.connect(db)) as con, con:
            con.executescript("""
                CREATE TABLE nodes(id TEXT PRIMARY KEY, method TEXT, frame TEXT, kind TEXT, t INTEGER, data TEXT);
                CREATE TABLE edges(src TEXT, relation TEXT, dst TEXT);
                CREATE TABLE meta(name TEXT PRIMARY KEY, data TEXT);
                """)
            def emit(ref,m,f,k,t,data,links):
                con.execute("INSERT INTO nodes VALUES (?,?,?,?,?,?)",(ref,m,f,k,t,canonical(data).decode()))
                con.executemany("INSERT INTO edges VALUES (?,?,?)",((ref,rel,dst) for rel,dst in links))
            for m in methods:
                summary[m],series[m],hashes[m],cost[m]={},{},{},{}
                for f,step in FRAMES.items():
                    stamp=perf_counter()
                    s, states=run_frame(rows[f],step,scales[f],m,f,SPLIT,emit)
                    cost[m][f]=round(perf_counter()-stamp,3)
                    digest, prefix=digests(rows[f],step,scales[f],m,f,SPLIT)
                    n0=sum(r[T]<SPLIT for r in rows[f])
                    n=len(rows[f])
                    assert 0<n0<n
                    cuts=list(range(n0,n+1)) if f=="D1" else sorted({n0,n,*(
                        n0+(n-n0)*i//8 for i in range(1,8))})
                    for j in cuts:
                        pd,_=digests(rows[f][:j],step,scales[f],m,f,SPLIT)
                        assert pd==prefix[rows[f][j-1][T]], (m,f,j)
                    s.update({"prefix_checks":len(cuts),"chronological_candles_2025":n-n0,
                              "calibration_candles":n0})
                    summary[m][f], series[m][f], hashes[m][f]=s,states,digest
                    print(m,f,s["counts"].get("extremes",0),"prefixes",len(cuts),flush=True)
            for m,ss in series.items():
                refs={f:[r[0] for r in st] for f,st in ss.items()}
                for pos,f in enumerate(FRAMES):
                    higher=list(FRAMES)[:pos]
                    links=[]
                    for t,_,ref in ss[f]:
                        for h in higher:
                            k=bisect_right(refs[h],t)-1
                            if k>=0:
                                links.append((ref,"context_as_of_"+h,ss[h][k][2]))
                    con.executemany("INSERT INTO edges VALUES (?,?,?)",links)
            con.execute("CREATE INDEX nodes_cut ON nodes(method,frame,kind,t)")
            con.execute("CREATE INDEX edges_src ON edges(src)")
            totals=con.execute("""SELECT count(*),sum(s.id IS NULL OR d.id IS NULL OR d.t>s.t
                OR (s.t=d.t AND d.rowid>=s.rowid)) FROM edges e
                LEFT JOIN nodes s ON e.src=s.id LEFT JOIN nodes d ON e.dst=d.id""").fetchone()
            assert totals[1]==0,totals
            nodes=con.execute("SELECT count(*) FROM nodes").fetchone()[0]
            con.execute("INSERT INTO meta VALUES (?,?)",("configuration",canonical(
                {"scales":scales,"capture_sha256":sha256(raw).hexdigest(),"stream_sha256":hashes,
                 "axis":"UNCERTIFIED_BROKER_EPOCH","entry_authorized":False}).decode()))
        # Reopen on disk, query by timestamp, compare with materialized state; no future edges.
        con=sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)
        costs={}
        for m,ss in series.items():
            costs[m]={}
            for f,states in ss.items():
                for i in (0,len(states)//2,len(states)-1):
                    t,state,ref=states[i]
                    snap=read_at(con,m,f,t)
                    assert snap["id"]==ref and snap["bias"]["state"]==state
                    assert all(e["known_at"]<=t for e in snap["evidence"])
                    if i:
                        assert read_at(con,m,f,t-1)["id"]==states[i-1][2]
                costs[m][f]=len(canonical(snap))
        con.close()
        result={"variants":summary,"scales":scales,"database_nodes":nodes,"database_edges":totals[0],
                "future_or_missing_edges":totals[1],"capture_sha256":sha256(raw).hexdigest(),
                "stream_sha256":hashes,"asof_summary_bytes_last_cut":costs,"entry_authorized":False}
        code=sha256(canonical(result)).hexdigest()[:12]
        dest=BASE/(("fractal-C-reapertura-" if "C2" in methods else "fractal-A-D-")+code)
        dest.mkdir(exist_ok=True)
        target=dest/"estructura.sqlite3"
        if target.exists():
            assert sha256(target.read_bytes()).hexdigest()==sha256(db.read_bytes()).hexdigest()
        else:
            db.replace(target)
        result["sqlite_sha256"]=sha256(target.read_bytes()).hexdigest()
        (dest/"recibo.json").write_bytes(canonical(result))
        (dest/"rendimiento.json").write_bytes(canonical({"seconds_graph_build":cost,"sqlite_bytes":target.stat().st_size}))
        (dest/"comparacion.html").write_text(render(summary,{m:s["D1"] for m,s in series.items()}),encoding="utf-8")
        print(dest.name, nodes, totals[0], flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--methods",nargs="+",choices=(*VARIANTS,"C2"),default=tuple(VARIANTS))
    args=parser.parse_args()
    if len(set(args.methods))!=len(args.methods):
        parser.error("Choose each method only once.")
    main(args.methods)
