"""Generate didactic H4 visual evidence from synthetic candles, not a blind fixture."""
import base64
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autoprueba_chromium import default_browser
from capturar_chromium_cdp import Channel
from proyectar_msg_v2 import persist_frames, reconstruct, render
from replay_fractal_h4 import O, T, STEP, packet


def candles(seed, mirror=False, length=64, *, wide=False):
    rng, previous, rows = random.Random(seed), 100, []
    for i in range(length):
        end = previous + rng.choice((-5, -4, -3, -2, -1, 1, 2, 3, 4, 5))
        reflect = lambda price: 200 - price if mirror else price
        width = 12.25 if wide and i % 7 == 3 else .25
        low, high = sorted(reflect(x) for x in (min(previous, end) - width, max(previous, end) + width))
        rows.append({O: i * STEP, T: (i+1) * STEP, "open": reflect(previous), "close": reflect(end),
                     "low": low, "high": high})
        previous = end
    return rows


def replay(rows, method="C", atomic=False):
    result = packet(rows, method, .015, "SYN", closed_through=rows[-1][T],
                    include_hierarchy=True, include_authority=True, include_reading=True,
                    include_zones=True, atomic_hierarchy=atomic)[0]
    result["synthetic"] = True
    return result


def cases(rows, frames):
    seen, live, invalidated = set(), None, None
    for i, frame in enumerate(frames):
        nodes = frame["delta"]["nodes"]
        outer = [n for n in nodes if n["kind"] == "H4_AUTHORITY" and n["lane"] == "outer"]
        holds = live
        for n in outer:
            tag, why = n["payload"]["classification"], n["payload"]["reason"]
            if tag == "INVALIDATED":
                invalidated, live = holds, None
                if not any(x["payload"]["classification"] == "ACTIVE" for x in outer):
                    yield "invalida_sin_giro", i, n
            elif tag == "SUSPENDED":
                live = None
            elif tag == "ACTIVE":
                live = n
                direction = n["payload"]["direction"]
                if why == "ACQUISITION_BY_CLOSED_BREAK" and not seen:
                    yield "nacimiento", i, n
                if invalidated and direction != invalidated["payload"]["direction"] and invalidated["at"] < n["at"]:
                    yield "opuesta_posterior", i, n
                    invalidated = None
                if (why == "FRESH_SAME_DIRECTION_EXTENSION" and holds and direction == holds["payload"]["direction"]
                        and n["object_id"] != holds["object_id"]
                        and (rows[i]["low"] > holds["price"] if direction == "UP" else rows[i]["high"] < holds["price"])):
                    yield "reemplazo_intacto", i, n
                seen.add(n["id"])
        if holds and not outer:
            yield "persiste", i, holds
        for n in nodes:
            if n["payload"].get("classification") == "INTERNAL_BOS" and holds and not outer:
                yield "bos_interno_sin_traspaso", i, n
        conflict = [n for n in nodes if n["payload"].get("reason") == "SIMULTANEOUS_INCOMPARABLE_PROPOSALS"]
        if len(conflict) >= 2 and not outer:
            yield "competencia_sin_eleccion", i, conflict[0]


def compile_cases(out):
    wanted = {"nacimiento", "persiste", "reemplazo_intacto", "bos_interno_sin_traspaso",
              "invalida_sin_giro", "opuesta_posterior", "competencia_sin_eleccion"}
    chosen = {}
    for seed in range(100):
        for method, atomic in (("C", False), ("A", True)):
            pair = []
            for mirror in (False, True):
                bars = candles(seed, mirror, wide=atomic)
                p = replay(bars, method, atomic)
                f = p["frames"][method]
                matches = {(tag, i): n for tag, i, n in cases(bars, f) if 0 < i < len(bars)-1 and tag not in chosen}
                pair.append((bars, p, matches))
            for tag, i in sorted(pair[0][2].keys() & pair[1][2].keys()):
                if tag in chosen:
                    continue
                chosen[tag] = {}
                for side, (bars, p, matches) in zip(("original", "espejo"), pair):
                    f = p["frames"][method][:i+2]
                    p = {**p, "frames": {method: f}}
                    cuts = [i-1, i, i+1]
                    for j in cuts:
                        prefix = replay(bars[:j+1], method, atomic)
                        assert f[:j+1] == prefix["frames"][method], (tag, side, j)
                    with tempfile.TemporaryDirectory() as tmp:
                        db = Path(tmp) / "fixture.sqlite3"
                        persist_frames(db, p["frames"])
                        with closing(sqlite3.connect(db.as_uri()+"?mode=ro", uri=True)) as cx:
                            assert all(reconstruct(cx, method, f[j]["cut"]) == f[:j+1] for j in cuts)
                    stem = f"{tag}_{side}"
                    (out / (stem + ".json")).write_text(json.dumps(p, ensure_ascii=True, separators=(",",":")), encoding="ascii")
                    n = matches[(tag, i)]
                    links = [e for frame in f[:i+1] for e in frame["delta"]["edges"] if e["from"] == n["id"]]
                    chosen[tag][side] = dict(seed=seed, method=method, atomic=atomic, cut_indices=cuts,
                                             cut_seconds=[f[j]["cut"] for j in cuts], node=n, links=links,
                                             open=bars[i]["open"], close=bars[i]["close"], replay=stem+".json")
            if set(chosen) == wanted:
                break
        if set(chosen) == wanted:
            break
    return chosen, sorted(wanted-set(chosen))


def screenshots(out, chosen):
    chrome = default_browser()
    if not chrome:
        raise RuntimeError("Chromium no disponible")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        profile = Path(tmp)
        opts = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
        cmd = [str(chrome), "--headless=new", "--disable-background-networking", "--no-first-run",
               "--remote-debugging-port=0", f"--user-data-dir={tmp}", "about:blank"]
        if os.name != "nt" and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **opts)
        try:
            port_file = profile / "DevToolsActivePort"
            for _ in range(200):
                if port_file.exists(): break
                if proc.poll() is not None: raise RuntimeError("Chromium terminó antes de abrir")
                time.sleep(.1)
            port = int(port_file.read_text().splitlines()[0])
            with urlopen(f"http://127.0.0.1:{port}/json/list", timeout=6) as r:
                c = Channel(next(x["webSocketDebuggerUrl"] for x in json.load(r) if x["type"]=="page"))
            try:
                c.call("Page.enable")
                c.call("Emulation.setDeviceMetricsOverride", width=1500, height=1080, deviceScaleFactor=1, mobile=False)
                c.call("Page.navigate", url=(out / "visor_msg_v2.html").resolve().as_uri())
                for _ in range(300):
                    if c.eval("typeof window.loadMSG==='function' && document.readyState==='complete'"): break
                    time.sleep(.04)
                for tag, variants in chosen.items():
                    for side, info in variants.items():
                        p = (out / info["replay"]).read_text(encoding="ascii")
                        c.eval(f"window.loadMSG({p});true")
                        info["capturas"] = []
                        for label, i, cut in zip(("antes","evento","despues"),info["cut_indices"],info["cut_seconds"]):
                            c.eval(f"""(()=>{{const el=document.getElementById('cut');el.value='{i}';
                              el.dispatchEvent(new Event('change'));window.scrollTo(0,0);
                              const box=document.getElementById('jump-search');
                              box.value={json.dumps(info["node"]["id"] if label=="evento" else "")};
                              box.dispatchEvent(new Event('input'));
                              document.querySelector('#events [data-target-id]')?.click();
                              window.scrollTo(0,0);}})()""")
                            actual = c.eval("Number(document.body.dataset.cut)")
                            assert actual == cut, (tag, side, actual, cut)
                            c.eval("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            name=f"{tag}_{side}_{label}.png"
                            shot = base64.b64decode(c.call("Page.captureScreenshot",format="png")["data"],validate=True)
                            assert shot.startswith(bytes.fromhex("89504e470d0a1a0a"))
                            (out/name).write_bytes(shot)
                            info["capturas"].append(name)
            finally:
                c.close()
        finally:
            if proc.poll() is None: proc.terminate()
            proc.wait(timeout=10)


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "visor_msg_v2.html").write_bytes(render())
    selected, missing = compile_cases(out)
    screenshots(out, selected)
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    receipt = {"scope":"SYNTHETIC_DIDACTIC_NOT_INDEPENDENT_ACCEPTANCE", "selected":selected,
               "missing":missing, "sha256":hashes}
    (out/"recibo.json").write_text(json.dumps(receipt, ensure_ascii=True,indent=2)+"\n",encoding="ascii")
    print(sorted(selected), missing)
