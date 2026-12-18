"""Exercise FVG, BOS and CHoCH candle by candle on one sealed ForexClub capture."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
import gzip
from io import StringIO
import math
from hashlib import sha256
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "06_PRODUCCION/01_Escanear"))

from flujo_forexclub import graph, verify_rendered, write_once
from grafica_local import graph_bos
from contrato_velas import FRAMES, canonical, validate
from lectura_fvg import analyze, fvg_events
from estructura_activa import PROFILE, active_frame, analyze_structure
from progreso_local import Progress


def audit(capture, root, progress=None):
    validate(capture)
    summary = {}
    for index, (frame, seconds) in enumerate(FRAMES.items()):
        rows = capture["frames"][frame]["rows"]
        if progress:
            progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=index,candles=len(rows))
        def events(part):
            structure = active_frame(part, seconds)
            return {
                "FVG": (fvg_events(part, seconds), "confirmed_closed_by_broker_epoch"),
                "BOS": ([e for e in structure["breaks"] if e["kind"] == "BOS_OBSERVED"], "break_closed_by_broker_epoch"),
                "CHOCH": (structure["choch"], "break_closed_by_broker_epoch"),
            }
        complete = events(rows)
        gaps = sum(b["open_broker_epoch"] - a["open_broker_epoch"] != seconds for a, b in zip(rows, rows[1:]))
        # Exhaust on small windows; spread up to 32 additional prefix checks over longer ones.
        cuts = range(3,len(rows)+1) if len(rows)<=100 else sorted({3,len(rows),*(3+(len(rows)-3)*i//32 for i in range(1,32))})
        for count in cuts:
            end = rows[count-1]["closed_by_broker_epoch"]
            for name, (seen, field) in events(rows[:count]).items():
                expected = [event for event in complete[name][0] if event[field] <= end]
                if seen != expected:
                    raise ValueError(f"{frame}/{name}: resultados cambiaron al agregar velas, corte {count}.")
        ordinal = {row["closed_by_broker_epoch"]: index for index, row in enumerate(rows, start=1)}
        summary[frame] = {
            "candles": len(rows), "prefixes_checked": len(cuts),
            "first_broker_epoch": rows[0]["open_broker_epoch"],
            "last_closed_broker_epoch": rows[-1]["closed_by_broker_epoch"], "gaps_not_filled": gaps,
            **{name:len(entries) for name,(entries,_) in complete.items()},
            "events_at_candle": {name: [ordinal[event[field]] for event in entries]
                                 for name, (entries, field) in complete.items()},
        }
    if sum(x["candles"] for x in summary.values())<=400:
        reading = analyze(capture)
        reading["structure"] = analyze_structure(capture, root)
        for html, hashes in (graph(capture, reading, root), graph_bos(capture, root)):
            counts = verify_rendered(capture, html, hashes, reading["structure"])
            if counts != {f: summary[f]["candles"] for f in FRAMES}:
                raise ValueError("El visor no coincide con el histórico sellado.")
    return {"scope": "HISTORICAL_REPLAY_NOT_PROFITABILITY", "capture_id": capture["capture_id"],
            "symbol": capture["symbol"], "structure_profile": PROFILE, "row_sha256": capture["row_sha256"], "frames": summary,
            "entry_authorized": False, "certification_credit": False,
            "history_limits": capture.get("history_limits"),
            "full_chart_tested": sum(x["candles"] for x in summary.values())<=400}


FIVE_PAIRS=("EURUSD","GBPUSD","USDJPY","AUDUSD","EURGBP")
RESERVE_START=int(datetime(2026,1,1,tzinfo=timezone.utc).timestamp())
ARCHIVE_FIELDS=("open_broker_epoch","closed_by_broker_epoch","open","high","low","close",
                "tick_volume","spread","real_volume")


def history_before(mt,symbol,tf,upper,limit):
    """Page by fixed historical cutoff, never using position zero or the held-out year."""
    if type(upper) is not int or upper>=RESERVE_START or type(limit) is not int or limit<4:
        raise ValueError("Unsafe historical boundary or cap.")
    size=min(limit-1,50000)
    pages=[]; checked=upper
    while True:
        probe=mt.copy_rates_from(symbol,tf,checked,1)
        if probe is None or not len(probe):
            code=mt.last_error()[0] if probe is None else 1
            if pages and code in (-1,-2,-4,1):
                end_state=("OLDER_REQUEST_EMPTY_OR_NO_HISTORY" if code in (-4,1) else
                           f"OLDER_BOUNDARY_UNRESOLVED_MT5_{code}")
                break
            if not pages and code in (-1,-2,-4,1):
                fallback=mt.copy_rates_range(symbol,tf,max(1,checked-14*86400),checked)
                if fallback is not None and len(fallback):
                    times=[int(b["time"]) for b in fallback]
                    if times!=sorted(set(times)) or not 0<times[0]<=times[-1]<=checked:
                        raise ValueError("Dated recovery violated the historical cutoff.")
                    pages.append(list(fallback))
                    checked=times[0]-1
                    continue
            raise RuntimeError(f"No demonstrable older boundary: MT5 {code}; successful pages={len(pages)}.")
        head=int(probe[-1]["time"])
        if pages and head==checked+1:
            # Some servers clamp a single-bar query to the oldest visible
            # opening. Recheck with a different, earlier cursor. This is
            # evidence of the terminal boundary, not of the vendor's archive.
            witness_at=max(0,checked-30*86400)
            earlier=mt.copy_rates_from(symbol,tf,witness_at,1)
            if earlier is not None and len(earlier) and int(earlier[-1]["time"])!=head:
                raise ValueError("Earlier cursor does not agree with the clamped oldest opening.")
            code=mt.last_error()[0] if earlier is None else 1
            end_state=("OLDER_CURSOR_CLAMPED_TO_FIRST_OBSERVED" if code in (1,-4) else
                       f"OLDER_BOUNDARY_UNRESOLVED_MT5_{code}")
            break
        if not 0<head<=checked:
            raise ValueError(f"A historical request crossed its cutoff: {head} > {checked} or nonpositive.")
        page=mt.copy_rates_from(symbol,tf,checked,size)
        while page is None and size>1 and mt.last_error()[0]==-2:
            size=max(1,size//2)
            page=mt.copy_rates_from(symbol,tf,checked,size)
        if page is None or not len(page):
            raise RuntimeError(f"MT5 could see the boundary but not return the page: {mt.last_error()[0]}.")
        times=[int(b["time"]) for b in page]
        if (times[-1]!=head or times!=sorted(set(times)) or not 0<times[0]<=times[-1]<=checked):
            raise ValueError("Unexpected ordering, duplicate, or missing page edge.")
        pages.append(list(page))
        checked=times[0]-1
    return [b for page in reversed(pages) for b in page],end_state,len(pages)


def historical_rows(records):
    if len(records)<2:
        raise ValueError("Insufficient history.")
    opens=[int(r["time"]) for r in records]
    if opens!=sorted(set(opens)) or opens[-1]>=RESERVE_START:
        raise ValueError("Unordered, duplicate, or reserved observations.")
    out=[]
    for i,b in enumerate(records):
        o,h,l,c=[float(b[k]) for k in ("open","high","low","close")]
        v=[int(b[k]) for k in ("tick_volume","spread","real_volume")]
        if not all(math.isfinite(x) and x>0 for x in (o,h,l,c)) or not l<=min(o,c)<=max(o,c)<=h or min(v)<0:
            raise ValueError("Invalid OHLC or volume observation.")
        # Keep the final historical bar but do not invent an observed successor across the reserve edge.
        out.append((opens[i],opens[i+1] if i+1<len(opens) else None,o,h,l,c,*v))
    return out


def compare_aggregations(coarse,fine,step,fine_step):
    opens=[b[0] for b in fine]
    complete=0; mismatch=0; incomplete=0
    for a in coarse:
        start=a[0]; end=start+step
        i=bisect_left(opens,start); j=bisect_left(opens,end)
        if i==j:
            continue
        part=fine[i:j]
        if a[1]!=end or len(part)!=step//fine_step or any(b[0]!=start+k*fine_step for k,b in enumerate(part)):
            incomplete+=1
            continue
        complete+=1
        projected=(part[0][2],max(b[3] for b in part),min(b[4] for b in part),part[-1][5])
        mismatch+=projected!=tuple(a[2:6])
    return {"exactly_covered":complete,"ohlc_disagreements":mismatch,"incomplete_intersections":incomplete}


def archive_pre_reserve(symbol, demo, output, revision, *, already_connected=False, lower_bound_only=False):
    """Laboratory-only materialization; no selection, account changes, trade calls or 2026 reads."""
    if symbol not in FIVE_PAIRS:
        raise ValueError("Symbol not authorized for the five-pair expansion.")
    output=output.resolve()
    root=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    if not output.is_relative_to(root):
        raise ValueError("Destination is not the existing private snapshot archive.")
    mt=demo.mt5
    if not already_connected and not mt.initialize(str(demo.EXE),timeout=12000):
        raise RuntimeError("Cannot connect to the already-running authorized demo.")
    try:
        t=mt.terminal_info(); account=mt.account_info()
        demo.validar_demo(t,account)
        x=mt.symbol_info(symbol)
        if not x or x.name!=symbol:
            raise ValueError("Exact broker symbol not found; no aliases substituted.")
        result={"mode":"OBSERVE_ONLY_NO_ORDER","entry_authorized":False,"symbol":symbol,
                "provider":"ForexClub","server":account.server,"account_mode":"DEMO","head_exclusive":RESERVE_START,
                "terminal_maxbars":t.maxbars,"digits":x.digits,"frames":{},"source_revision":revision,
                "extracted_utc":datetime.now(timezone.utc).isoformat(),
                "historical_utc_conversion":"NOT_CERTIFIED","historical_calendar":"NOT_CERTIFIED"}
        archive={}
        for frame, step in FRAMES.items():
            print(json.dumps({"reading":symbol,"frame":frame}),flush=True)
            tf=getattr(mt,"TIMEFRAME_"+frame)
            if lower_bound_only:
                ask=min(t.maxbars-1,50000)
                raw=mt.copy_rates_from(symbol,tf,RESERVE_START-1,ask)
                while raw is None and ask>1000 and mt.last_error()[0] in (-1,-2,-4):
                    ask=max(1000,ask//2)
                    raw=mt.copy_rates_from(symbol,tf,RESERVE_START-1,ask)
                if raw is None or not len(raw):
                    raise RuntimeError(f"MT5 refused the initial bounded page: {mt.last_error()[0]}.")
                stop,pages="LOWER_BOUND_ONLY_OLDER_LIMIT_NOT_VERIFIED",1
            else:
                raw,stop,pages=history_before(mt,symbol,tf,RESERVE_START-1,t.maxbars)
            rows=historical_rows(raw)
            del raw
            csvbuf=StringIO(newline="")
            writer=csv.writer(csvbuf,lineterminator="\n")
            writer.writerow(ARCHIVE_FIELDS); writer.writerows(rows)
            data=gzip.compress(csvbuf.getvalue().encode(),mtime=0)
            name=f"{symbol}_{frame}.csv.gz"
            path=output/name
            if path.exists():
                if path.read_bytes()!=data:
                    raise ValueError("A completed historical series changed; use another version directory.")
            else:
                output.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as fp:
                    fp.write(data)
            if sha256(path.read_bytes()).hexdigest()!=sha256(data).hexdigest():
                raise RuntimeError("Private archive verification failed.")
            info={"first_broker_epoch":rows[0][0],"last_broker_epoch":rows[-1][0],"rows":len(rows),
                  "usable_causal_closed":len(rows)-1,"pages":pages,"older_probe":stop,
                  "gaps":sum(b[0]-a[0]!=step for a,b in zip(rows,rows[1:])),
                  "file":name,"sha256":sha256(data).hexdigest()}
            result["frames"][frame]=info
            archive[frame]=rows
            print(json.dumps({"symbol":symbol,"frame":frame,**info}),flush=True)
        result["cross_frame_ohlc"]={frame:compare_aggregations(archive[frame],archive["M15"],FRAMES[frame],FRAMES["M15"])
                                    for frame in ("D1","H4","H1")}
        demo.validar_demo(mt.terminal_info(),mt.account_info())
        receipt=output/f"{symbol}_MANIFIESTO.json"
        data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
        if receipt.exists():
            # Existing immutable extraction timestamp is preserved.
            prior=json.loads(receipt.read_bytes())
            if {k:v for k,v in prior.items() if k!="extracted_utc"}!={k:v for k,v in result.items() if k!="extracted_utc"}:
                raise ValueError("Receipt differs; use a new archive version.")
        else:
            with receipt.open("xb") as fp:
                fp.write(data)
        print(json.dumps({"symbol":symbol,"cross_frame_ohlc":result["cross_frame_ohlc"],
                          "receipt_sha256":sha256(receipt.read_bytes()).hexdigest()},sort_keys=True),flush=True)
        return result
    finally:
        if not already_connected:
            mt.shutdown()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture", type=Path, nargs="?")
    cli.add_argument("--maximo", metavar="PAR", help="Sólo lectura: extrae y sella el máximo histórico de ForexClub.")
    cli.add_argument("--muestra", nargs=5, metavar=("PAR","D1","H4","H1","M15"),
                     help="Guarda una muestra ampliada sin afirmar que sea el máximo.")
    cli.add_argument("--desde", nargs=2, metavar=("PAR","AAAA-MM-DD"),
                     help="Lee el intervalo solicitado del feed demo sin certificar huecos.")
    cli.add_argument("--ampliar-previo-reserva",choices=FIVE_PAIRS)
    cli.add_argument("--archivo-privado",type=Path)
    cli.add_argument("--cota-inicial",action="store_true")
    args = cli.parse_args()
    if args.ampliar_previo_reserva:
        if not args.archivo_privado or any((args.capture,args.maximo,args.muestra,args.desde)):
            cli.error("La ampliación requiere una salida privada, por separado.")
        # Confirm the exact executable is already open before allowing the API to attach.
        import abrir_mt5 as demo
        paths=subprocess.check_output(["powershell","-NoProfile","-Command",
                                       "(Get-Process -Name terminal64 -ErrorAction SilentlyContinue).Path"],
                                      text=True,timeout=10).splitlines()
        if str(demo.EXE).casefold() not in {p.strip().casefold() for p in paths}:
            raise RuntimeError("The demo terminal is not already open; no launch attempted.")
        revision=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        return archive_pre_reserve(args.ampliar_previo_reserva,demo,args.archivo_privado,revision,lower_bound_only=args.cota_inicial)
    progress = Progress(ROOT,canonical)
    def process():
        return execute(args,cli,progress)
    try:
        process()
    except (RuntimeError,OSError,ValueError,TypeError,KeyError):
        progress.mark("bloqueado")
        raise


def execute(args, cli, progress):
    base = ROOT / "03_DATOS_MERCADO/Snapshots/Local"
    if sum(bool(x) for x in (args.capture,args.maximo,args.muestra,args.desde))!=1:
        cli.error("Indica un velas.json o usa --maximo EURUSD, no ambos.")
    pending_symbol = args.maximo or (args.muestra or args.desde or [None])[0]
    progress.mark("leyendo" if pending_symbol else "abriendo",symbol=pending_symbol)
    if args.maximo or args.muestra or args.desde:
        from forexclub_lectura import snapshot
        revision = subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        if args.maximo:
            fetched = snapshot(args.maximo, maximum=True, revision=revision)
        elif args.desde:
            name,start = args.desde
            target = int(datetime.combine(date.fromisoformat(start), datetime.min.time(), timezone.utc).timestamp())
            fetched = snapshot(name, history_since=target, revision=revision)
        else:
            name,*sizes = args.muestra
            fetched = snapshot(name, lab_counts=dict(zip(FRAMES,map(int,sizes))), revision=revision)
        args.capture = base / fetched["capture_id"] / "velas.json"
        if not args.capture.resolve().is_relative_to(base.resolve()):
            cli.error("La salida resuelve fuera del archivo autorizado.")
        write_once(args.capture, canonical(fetched)+b"\n")
        print(json.dumps({"capture_id":fetched["capture_id"],"history_limits":fetched["history_limits"]}),file=sys.stderr,flush=True)
    path = args.capture.resolve(strict=True)
    if path.name != "velas.json" or not path.is_relative_to(base):
        cli.error("Usa una captura local de ForexClub.")
    raw = path.read_bytes()
    capture = json.loads(raw)
    if capture.get("capture_id") != path.parent.name:
        cli.error("La carpeta no coincide con la captura.")
    result = audit(capture, ROOT, progress)
    result["input_sha256"] = sha256(raw).hexdigest()
    data = canonical(result)+b"\n"
    destination = ROOT / "10_LABORATORIO/Backtesting/Local" / capture["capture_id"] / sha256(data).hexdigest() / "informe.json"
    if not destination.resolve().is_relative_to(ROOT):
        cli.error("Informe fuera del proyecto.")
    write_once(destination,data)
    progress.mark("terminado",symbol=capture["symbol"],done=4,candles=sum(x["candles"] for x in result["frames"].values()))
    print(json.dumps({**result, "report_path":destination.relative_to(ROOT).as_posix()}, ensure_ascii=True))


if __name__ == "__main__":
    main()
