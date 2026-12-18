"""Build an offline phase-8 viewer from private sealed evidence; never publish it."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sys

from reproducir import LOCAL, ROOT, SOURCE, FRAMES, SCHEMA, canonical, validate
sys.path.insert(0, str(ROOT / "04_MOTOR_TECNICO/Graficos"))
from visor_interactivo import LIB_HASH, VENDOR


def document(report_path, *, cursor_store=None, start_index=None, closes=96):
    report_path = Path(report_path).resolve(strict=True)
    dest = (LOCAL/"Fase8").resolve()
    if not report_path.is_relative_to(dest):
        raise ValueError("Expected a private phase 8 report.")
    report = json.loads(report_path.read_bytes())
    cpath = (SOURCE/report["capture_id"]/"velas.json").resolve(strict=True)
    if not cpath.is_relative_to(SOURCE):
        raise ValueError("Source escaped local store.")
    capture = validate(json.loads(cpath.read_bytes()))
    if report["schema"] != SCHEMA or report["entry_authorized"] is not False or report["row_sha256"] != capture["row_sha256"]:
        raise ValueError("Report does not match the sealed source.")
    deterministic = report.get("replay_kind") == "M15_DETERMINISTA"
    result = {}
    examples = report["examples"]
    if start_index is not None:
        total = len(capture["frames"]["M15"]["rows"])
        if not cursor_store or not 0 <= start_index < total or not 1 <= closes <= 256:
            raise ValueError("Use a sealed store and an observed index; at most 256 closes per visual page.")
        rows = capture["frames"]["M15"]["rows"]
        first = rows[start_index]["closed_by_broker_epoch"]
        end = rows[min(total, start_index + closes)-1]["closed_by_broker_epoch"]
        examples = {"VENTANA": {"scenario": None, "trace": [], "gap": None, "from": first, "to": end}}
    for name, case in examples.items():
        if case["scenario"] is None:
            first, end = case["from"], case["to"]
        else:
            birth = case["scenario"]["born"]
            end = case["trace"][-1].get("observed_at", case["trace"][-1]["evidence"]["known_at"])
            first = birth - 4 * 3600
        result[name] = {**case, "frames":{}, "from":first, "to":end}
        for frame in FRAMES:
            rows = capture["frames"][frame]["rows"]
            prior = [row for row in rows if row["closed_by_broker_epoch"] < first][-34:]
            current = [row for row in rows if first <= row["closed_by_broker_epoch"] <= end]
            result[name]["frames"][frame] = [
                {"time":r["open_broker_epoch"],"closed":r["closed_by_broker_epoch"],
                 **{k:r[k] for k in ("open","high","low","close")}} for r in prior+current
            ]
    packet = {"symbol":report["card"]["symbol"],"capture":report["capture_id"],"dataset_kind":report.get("dataset_kind"),"hashes":report["row_sha256"],"examples":result}
    if deterministic:
        packet.update(replay_kind=report["replay_kind"], state_sha256=report["state_sha256"],
                      closed_m15=report["closed_m15"])
    if cursor_store is not None:
        from proyeccion_visual import snapshots
        from replay import open_replay
        if not deterministic:
            raise ValueError("A deterministic report is required for cursor parity.")
        with open_replay(Path(cursor_store)) as (engine, _):
            if engine.source["capture_id"] != report["capture_id"] or engine.source["row_sha256"] != report["row_sha256"]:
                raise ValueError("Viewer and cursor use different sealed captures.")
            cuts = {x["cut"]: x for x in snapshots(engine, [(c["from"], c["to"]) for c in result.values()])}
        for case in result.values():
            case["cursor"] = [cuts[r["closed"]] for r in case["frames"]["M15"] if case["from"] <= r["closed"] <= case["to"]]
            if not case["cursor"]:
                raise ValueError("No observed closes in the chapter.")
        packet["visual_contract"] = "ict4.cursor_visual/1"
    payload = canonical(packet).decode().replace("<","\\u003c")
    lib = (ROOT / VENDOR / "lightweight-charts.standalone.production.js").read_bytes()
    if sha256(lib).hexdigest()!=LIB_HASH:
        raise ValueError("Unexpected chart library.")
    geom = (ROOT/"04_MOTOR_TECNICO/Graficos/capas_geometricas.js").read_text(encoding="utf8")
    script = Path(__file__).with_name("visor.js").read_text(encoding="utf8")
    assets = [lib.decode(),geom,script,payload]
    if any("</script" in a.lower() for a in assets):
        raise ValueError("Unsafe inline asset.")
    template = """<!doctype html><html lang="es"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';script-src 'unsafe-inline';style-src 'unsafe-inline';connect-src 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ICT 4.0 · Fase 8</title>
<style>
body{margin:0;padding:24px;background:#101923;color:#e8f2fc;font:15px system-ui} header{max-width:86rem;margin:auto}
h1{font-size:27px;margin:0} p{margin:8px 0;color:#b9cadc} label,button,select{font:inherit}
button,select{border:1px solid #536d86;background:#20354b;color:#edf5ff;padding:8px 12px;border-radius:7px}
button:not(:disabled):hover{background:#2f506e} #bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:14px 0}
#maps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;max-width:86rem;margin:auto} section{background:#142334;border-radius:9px;padding:11px}
h2{font-size:16px;margin:0 0 5px} .chart{height:178px} code{overflow-wrap:anywhere}
@media(max-width:700px){#maps{grid-template-columns:1fr}}
</style>
<header><h1 id="title">ICT 4.0 · Fase 8</h1><p>Replay local · hora del bróker · solo observación · sin órdenes</p>
<div id="bar"><label>Caso <select id="case"></select></label><button id="prev">← Atrás</button><button id="play">▶ Reproducir</button>
<button id="next">Adelante →</button><label>Velocidad <select id="speed"><option value="1">1×</option><option value="2">2×</option><option value="4">4×</option></select></label><output id="time"></output></div>
<p id="status"></p><p id="context"></p><p id="details"></p><p id="gap" role="status" hidden></p></header><div id="maps"></div>
<footer><p>Gráficos: <a href="https://www.tradingview.com/">TradingView Lightweight Charts</a>.</p></footer>
"""
    html = template + '<script type="application/json" id="payload">'+payload+'</script>'
    html += "".join("<script>"+x+"\n</script>" for x in assets[:3])+"</html>"
    raw=html.encode()
    out=dest/f"{packet['symbol']}-{sha256(raw).hexdigest()[:12]}-visor-{'determinista' if deterministic else 'fase8'}.html"
    if not out.exists():
        with out.open("xb") as handle: handle.write(raw)
    if out.read_bytes()!=raw:
        raise ValueError("Viewer differs on replay.")
    return out


if __name__=="__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("report")
    ap.add_argument("--cursor-store", type=Path)
    ap.add_argument("--desde-indice", type=int, help="Primer índice M15 observado, desde cero.")
    ap.add_argument("--cierres", type=int, default=96, help="Tamaño de página visual, no profundidad del motor.")
    args = ap.parse_args()
    print(document(args.report, cursor_store=args.cursor_store, start_index=args.desde_indice, closes=args.cierres))
