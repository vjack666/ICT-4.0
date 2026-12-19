"""Capture private historical H4 cases in the existing MSG V2 viewer."""
import argparse
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from auditar_autoridad_h4 import START, END, digest, dump, demand, private_root
from auditar_ciclo_autoridad_h4 import load
from autoprueba_chromium import default_browser
from capturar_chromium_cdp import Channel
from proyectar_msg_v2 import render

TAGS={
    "initial_context_or_dev":"Nace la primera autoridad: el cierre acredita un objetivo y un protector sin autoridad anterior.",
    "persistence":"El mismo protector sigue vigente. No se volvió a otorgar autoridad en esta vela.",
    "replacement_without_touch_up":"Reemplazo alcista: el protector viejo sigue intacto en la vela, pero otro pasa a gobernar.",
    "replacement_without_touch_down":"Reemplazo bajista: el protector viejo sigue intacto en la vela, pero otro pasa a gobernar.",
    "internal_with_intact_external":"El BOS interno no transfirió la autoridad externa.",
    "choch_no_new_same_cut":"El cierre invalida el protector, pero no acredita una autoridad opuesta en ese corte.",
    "opposite_after_invalidated":"Más tarde, otra ruptura con su propio testigo acredita el sentido contrario.",
    "suspended":"La autoridad se suspende, no se registra como invalidada por un cierre continuo.",
    "unresolved_without_outer_change":"Las dos propuestas quedan sin elección; el orden de presentación no decide."
}


def groups(data):
    for sym, views in data.items():
        planned={}
        for tag in TAGS:
            options=["A_E01","B_E01"] if tag.startswith("unresolved") else ["C","A","B","D"]
            view=next((v for v in options if tag in views.get(v,{})),None)
            if view:
                planned.setdefault(view,{})[tag]=views[view][tag]
        for view,picks in planned.items():
            yield sym,view,picks


def capture(base, index, out):
    base=private_root(base)
    index=private_root(index)
    out=private_root(out)
    out.mkdir(exist_ok=False,parents=True)
    cases=json.loads(index.read_bytes())
    # Supplemental branch cases use existing records. Mark the target node only if it is already available.
    supplemental=index.parent/"FICHAS_CONCILIACION_VISUAL_PRIVADO.json"
    batches={(s,v):dict(x) for s,v,x in groups(cases)}
    if supplemental.exists():
        for extra in json.loads(supplemental.read_bytes()):
            demand(extra["symbol"] in cases and extra["view"] in cases[extra["symbol"]],"Unexpected view")
            batches.setdefault((extra["symbol"],extra["view"]),{})[extra["tag"]]=extra
    html=out/"visor-msg-v2.html"
    html.write_bytes(render())
    manifest={}
    chrome=default_browser()
    if not chrome: raise RuntimeError("Chromium no encontrado")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        opts={"creationflags":subprocess.CREATE_NO_WINDOW} if os.name=="nt" else {}
        cmd=[str(chrome),"--headless=new","--disable-background-networking","--disable-extensions",
             "--disable-sync","--no-first-run","--remote-debugging-port=0",f"--user-data-dir={profile}","about:blank"]
        if os.name!="nt" and os.geteuid()==0:cmd.insert(1,"--no-sandbox")
        proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**opts)
        try:
            p=Path(profile)/"DevToolsActivePort"
            for _ in range(180):
                if p.exists():break
                if proc.poll() is not None:raise RuntimeError("Chromium cerró antes de CDP")
                time.sleep(.1)
            port=int(p.read_text().splitlines()[0])
            with urlopen(f"http://127.0.0.1:{port}/json/list",timeout=6) as reply:
                c=Channel(next(t["webSocketDebuggerUrl"] for t in json.load(reply) if t["type"]=="page"))
            try:
                c.call("Page.enable")
                c.call("DOM.enable")
                c.call("Emulation.setDeviceMetricsOverride",width=1550,height=1180,deviceScaleFactor=1,mobile=False)
                for (symbol,view),picks in batches.items():
                    method=view[0]
                    db=base/"E01_Confirmado_bcc20b7"/f"{symbol}_{view}.sqlite3" if view.endswith("_E01") else base/symbol/"MSG_V2_AUTORIDAD_H4.sqlite3"
                    frames=load(db,method)
                    by_cut={f["cut"]:i for i,f in enumerate(frames)}
                    through=max(by_cut[x["cut"]] for x in picks.values())
                    demand(through+1<len(frames),"Missing close after event")
                    frames=frames[:through+2]
                    path=out/f"{symbol}_{view}_REPLAY_PRIVADO.json"
                    dump(path,dict(schema="MSG_V2",synthetic=False,frame="H4",symbol=symbol,
                                   mode="OBSERVE_ONLY_NO_ORDER",entry_authorized=False,frames={method:frames}))
                    c.call("Page.navigate",url=html.resolve().as_uri())
                    for _ in range(250):
                        if c.eval("typeof window.loadMSG==='function' && document.readyState==='complete'"):
                            break
                        time.sleep(.04)
                    rid=c.call("DOM.getDocument")["root"]["nodeId"]
                    selector=c.call("DOM.querySelector",nodeId=rid,selector="#replay-file")["nodeId"]
                    c.call("DOM.setFileInputFiles",nodeId=selector,files=[str(path.resolve())])
                    for _ in range(270):
                        status=c.eval("({ok:!!packet && packet.synthetic===false, err:document.querySelector('#data-status').dataset.error==='true',text:document.querySelector('#data-status').textContent})")
                        if status["err"]: raise ValueError(status["text"])
                        if status["ok"]: break
                        time.sleep(.1)
                    else: raise TimeoutError("The historical replay was not loaded")
                    info={}
                    # Walk forward over deltas for an independently assembled per-cut membership count.
                    cut_indices={by_cut[x["cut"]]+offset for x in picks.values() for offset in (-1,0,1)}
                    expected={}
                    count=links=0
                    active_expected={}
                    for pos,f in enumerate(frames):
                        count+=len(f["delta"]["nodes"]); links+=len(f["delta"]["edges"])
                        for n in f["delta"]["nodes"]:
                            if n["kind"]=="H4_AUTHORITY":
                                active_expected[n["lane"]]=n["id"] if n["payload"]["validity"]=="ACTIVE" else None
                        if pos in cut_indices:
                            assert len(f["delta"]["candles"])==1
                            last=f["delta"]["candles"][0]
                            expected[pos]=(count,links,sorted(x for x in active_expected.values() if x),
                                           [last[k] for k in ("time","open","high","low","close")])
                    for tag,x in sorted(picks.items(),key=lambda item:item[1]["cut"]):
                        i=by_cut[x["cut"]]
                        assert i>0 and START<=frames[i-1]["cut"]<frames[i+1]["cut"]<END
                        out_case=[]
                        for delta,label in ((-1,"ANTES"),(0,"CIERRE"),(1,"DESPUES")):
                            j=i+delta
                            anchor=x.get("event") if delta==0 else x.get("old") if delta<0 else x.get("new")
                            msg=json.dumps(anchor or "")
                            js="""(()=>{const s=document.getElementById('cut');s.value=String(POS);
                            s.dispatchEvent(new Event('change'));
                            const id=ID, box=document.getElementById('jump-search');
                            if(id&&cache.nodes.has(id)){box.value=id;box.dispatchEvent(new Event('input'));
                            const a=[...document.querySelectorAll('#events [data-target-id]')].find(n=>n.dataset.targetId===id);
                            if(a)a.click();}
                            window.scrollTo(0,0);
                            return {cut:Number(document.body.dataset.cut), nodes:cache.nodes.size, edges:cache.edges.length,
                            anchorAvailable:!!id&&cache.nodes.has(id), version:packet.schema,
                            active:[...active.values()].filter(n=>n.kind==="H4_AUTHORITY").map(n=>n.id).sort(),
                            drawnActive:chartHits.filter(h=>h.start===null).map(h=>h.id).sort(),
                            last:[...cache.candles.values()].slice(-1).map(b=>[b.time,b.open,b.high,b.low,b.close])[0]};})()"""
                            actual=c.eval(js.replace("POS",str(j),1).replace("ID",msg,1))
                            assert (actual["nodes"],actual["edges"],actual["active"],actual["last"])==expected[j],(symbol,view,i,delta,actual,expected[j])
                            assert all(x in actual["drawnActive"] for x in actual["active"])
                            assert actual["cut"]==frames[j]["cut"]
                            if delta==0 and anchor:assert actual["anchorAvailable"]
                            c.eval("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                            name=f"{symbol}_{view}_{tag}_{label}.png"
                            raw=base64.b64decode(c.call("Page.captureScreenshot",format="png")["data"],validate=True)
                            assert raw.startswith(bytes.fromhex("89504e470d0a1a0a"))
                            (out/name).write_bytes(raw)
                            out_case.append(dict(file=name,sha256=digest(out/name),index=j,**actual))
                        info[tag]=dict(explanation=TAGS.get(tag,x.get("explanation","Conciliación privada")),
                                       event=x.get("event"), captures=out_case)
                    manifest[f"{symbol}/{view}"]=dict(replay=path.name,sha256=digest(path), cases=info)
                    dump(out/"INDICE_VISUAL_PRIVADO.json",manifest)
                    print(symbol,view,len(info),flush=True)
            finally:
                c.close()
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait(timeout=10)
    guide=["EVIDENCIA PRIVADA H4",
           "Velas históricas autorizadas, sólo 2024–2025. No publicar ni compartir con el revisor.",
           "Abra visor-msg-v2.html y seleccione el JSON del caso. Use el índice de corte en INDICE_VISUAL_PRIVADO.json.",
           "El archivo replay de una vista llega hasta la última captura posterior de los casos de esa vista. Para revisión ciega se necesitarían prefijos separados."]
    for view,r in manifest.items():
        guide.append("\n"+view+" | "+r["replay"])
        for tag,c in r["cases"].items():
            guide.extend([f"- {tag}: {c['explanation']}",*(f"  {s['file']} (índice {s['index']})" for s in c["captures"])])
    (out/"LEEME_PRIVADO.txt").write_text("\n".join(guide)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("base","index","out"):p.add_argument(name,type=Path)
    a=p.parse_args()
    capture(a.base,a.index,a.out)
