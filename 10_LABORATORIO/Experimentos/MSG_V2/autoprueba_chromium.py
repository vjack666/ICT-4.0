"""Automated Chromium checks and screenshots for a compiled offline MSG V2 viewer."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


SELF_TEST = r"""
(()=>{
try{
const checks=[];
function check(condition,name){if(!condition)throw Error(name);checks.push(name);}
const data=PAYLOAD;
check(document.getElementById("replay-file")?.type==="file","local_file_picker_present");
window.loadMSG(data);
check(!document.getElementById("workspace").hidden,"replay_ingestion");
const fixed=data.frames.fixed;
const d=data.frames.displacement;
function idx(i){const sel=document.getElementById("cut");sel.value=String(i);sel.dispatchEvent(new Event("change"));}
function method(m){const sel=document.getElementById("method");sel.value=m;sel.dispatchEvent(new Event("change"));}
function mode(m){const sel=document.getElementById("mode");sel.value=m;sel.dispatchEvent(new Event("change"));}
function nodesThrough(fs,i){return fs.slice(0,i+1).flatMap(f=>f.delta.nodes);}
const dateCut=()=>Number(document.body.dataset.cut);
const find=(list,kind)=>list.find(n=>n.kind===kind);
const confirmed=fixed.findIndex(f=>f.delta.nodes.some(n=>n.kind==="FRACTAL_CONFIRMED"));
if(confirmed>=0){
 const target=find(fixed[confirmed].delta.nodes,"FRACTAL_CONFIRMED");
 idx(confirmed);
 check(cache.nodes.has(target.id),"fractal_visible_at_confirmation");
 if(confirmed>0){
  idx(confirmed-1);check(!cache.nodes.has(target.id),"no_fractal_before_confirmation");idx(confirmed);
 }else{
  check(nodesThrough(fixed,0).every(n=>n.at<=dateCut()),"no_fractal_before_first_available_cut");
 }
}
const atBreak=fixed.findLastIndex(f=>f.delta.nodes.some(n=>["BOS","CHOCH"].includes(n.kind)&&n.start_time<n.end_time));
check(atBreak>=0,"fixture_has_bounded_break");idx(atBreak);
const target=fixed[atBreak].delta.nodes.find(n=>["BOS","CHOCH"].includes(n.kind)&&n.start_time<n.end_time);
check(document.querySelectorAll("#graph [data-edge-type]").length>0,"visible_labeled_directed_edges");
const direct=document.querySelector("#graph .graphNode[data-node-id]");
check(!!direct,"selectable_svg_node");
const directId=direct.dataset.nodeId;
direct.dispatchEvent(new MouseEvent("click",{bubbles:true}));
check(selected===directId&&document.getElementById("inspector").textContent.includes(directId),"direct_svg_selection_syncs_inspector");
const group=document.querySelector("#graph [data-node-id='"+CSS.escape(target.id)+"']");
if(group)group.dispatchEvent(new MouseEvent("click",{bubbles:true}));
else{
 const search=document.getElementById("jump-search");search.value=target.id;search.dispatchEvent(new Event("input"));
 document.querySelector("#events [data-target-id='"+CSS.escape(target.id)+"']")?.click();
}
check(selected===target.id&&document.getElementById("inspector").textContent.includes(target.id),"graph_or_audit_selection_syncs_inspector");
check(Number(document.getElementById("chart").dataset.segments)>0,"bounded_chart_segments");
const seg=chartHits.find(h=>h.id===target.id);
check(seg?.start===target.start_time&&seg?.end===target.end_time,"segment_end_matches_confirming_candle");
const beforeTransform=document.getElementById("viewport").getAttribute("transform");document.getElementById("plus").click();
check(document.getElementById("viewport").getAttribute("transform")!==beforeTransform,"zoom_changes_view");
document.getElementById("center").click();
const graph=document.getElementById("graph");
const atCenter=document.getElementById("viewport").getAttribute("transform");
graph.dispatchEvent(new PointerEvent("pointerdown",{pointerId:99,clientX:41,clientY:41,bubbles:true}));
graph.dispatchEvent(new PointerEvent("pointermove",{pointerId:99,clientX:89,clientY:73,bubbles:true}));
graph.dispatchEvent(new PointerEvent("pointerup",{pointerId:99,clientX:89,clientY:73,bubbles:true}));
check(document.getElementById("viewport").getAttribute("transform")!==atCenter,"pointer_pan_changes_view");
document.getElementById("center").click();
const branch=target.lane==="inner"?"inner":"outer";document.getElementById(branch).click();
check(![...document.querySelectorAll("#graph [data-node-id]")].some(e=>lane(cache.nodes.get(e.dataset.nodeId))===branch),"branch_collapse");
document.getElementById(branch).click();
const invalidIdx=fixed.findLastIndex(f=>f.delta.nodes.some(n=>n.kind==="INVALIDATED"));
check(invalidIdx>=0,"fixture_has_invalidation");idx(invalidIdx);
const invalid=find(fixed[invalidIdx].delta.nodes,"INVALIDATED");
check(cache.nodes.has(invalid.id),"invalidation_in_history");
const audit=document.getElementById("jump-search");audit.value=invalid.id;audit.dispatchEvent(new Event("input"));
document.querySelector("#events [data-target-id='"+CSS.escape(invalid.id)+"']")?.click();
check(selected===invalid.id&&document.getElementById("inspector").textContent.includes(invalid.id),"invalidation_inspectable");
mode("active");
check(![...active.values()].some(n=>n.object_id===invalid.object_id&&lane(n)===lane(invalid)),"invalidation_not_an_active_protection");
check(!document.querySelector("#graph [data-node-id='"+CSS.escape(invalid.id)+"']"),"active_filter_excludes_invalidated_node");
mode("history");audit.value="";audit.dispatchEvent(new Event("input"));
const beforeSwitch=dateCut();method("displacement");
check(dateCut()===(d.findLast(f=>f.cut<=beforeSwitch)||d[0]).cut,"method_switch_preserves_available_cut");
check(JSON.stringify([...cache.nodes.keys()])===JSON.stringify(nodesThrough(d,currentIndex).map(n=>n.id)),"method_switch_rebuilds_only_causal_nodes");
method("fixed");idx(0);
check(JSON.stringify([...cache.nodes.keys()])===JSON.stringify(nodesThrough(fixed,0).map(n=>n.id)),"backward_navigation_rebuilds_prefix");
if(invalidIdx>0){
 check(!cache.nodes.has(invalid.id),"later_invalidation_not_visible_earlier");
 audit.value=invalid.id;audit.dispatchEvent(new Event("input"));
 check(!document.getElementById("events").querySelector("button"),"search_excludes_future_invalidation");
 audit.value="";audit.dispatchEvent(new Event("input"));
}
document.getElementById("next").click();check(dateCut()===fixed[1].cut,"forward_one_candle");
const desired=SCREEN_VIEW==="active"?fixed.findLastIndex(f=>f.delta.nodes.some(n=>["ACQUIRED","RESUMED"].includes(n.kind))):atBreak;
idx(desired>=0?desired:atBreak);
if(SCREEN_VIEW==="active")mode("active");
else{
 mode("history");
 const node=document.querySelector("#graph [data-node-id='"+CSS.escape(target.id)+"']");
 if(node)node.dispatchEvent(new MouseEvent("click",{bubbles:true}));
}
document.body.dataset.browserResult="passed";
const receipt=document.createElement("pre");receipt.id="browser-results";receipt.hidden=true;
receipt.textContent=JSON.stringify(checks);document.body.append(receipt);
}catch(e){document.body.dataset.browserResult="failed";const r=document.createElement("pre");r.id="browser-error";r.textContent=e.stack;document.body.append(r);}
})();
"""


SELF_TEST_H4 = r'''
(()=>{
try{
const checks=[], data=PAYLOAD;
const check=(ok,label)=>{if(!ok)throw Error(label);checks.push(label)};
window.loadMSG(data);
const methods=Object.keys(data.frames), m=methods[0], frames=data.frames[m];
const idx=i=>{const s=document.getElementById("cut");s.value=String(i);s.dispatchEvent(new Event("change"));};
const confirmed=frames.findIndex(f=>f.delta.nodes.some(n=>n.kind==="FRACTAL_CONFIRMED"));
check(confirmed>0,"h4_fixture_has_later_confirmation");
const n=frames[confirmed].delta.nodes.find(n=>n.kind==="FRACTAL_CONFIRMED");
const c=frames.slice(0,confirmed).flatMap(f=>f.delta.nodes).find(e=>e.object_id===n.object_id&&e.kind==="FRACTAL_CANDIDATE");
idx(confirmed-1);
check(c&&cache.nodes.has(c.id)&&!cache.nodes.has(n.id),"candidate_visible_before_confirmation");
check(chartHits.some(x=>x.id===c.id)&&!chartHits.some(x=>x.id===n.id),"only_provisional_chart_mark");
idx(confirmed);
check(cache.nodes.has(n.id)&&chartHits.some(x=>x.id===n.id)&&!chartHits.some(x=>x.id===c.id),"same_object_confirmed_marker_replaces_candidate");
idx(confirmed-1);
check(cache.nodes.has(c.id)&&!cache.nodes.has(n.id),"backwards_hides_confirmation");
const discarded=frames.findIndex(f=>f.delta.nodes.some(e=>e.kind==="FRACTAL_DISCARDED"));
check(discarded>=0,"fixture_has_discard");
idx(discarded);
const gone=frames[discarded].delta.nodes.find(e=>e.kind==="FRACTAL_DISCARDED");
const search=document.getElementById("jump-search");
search.value=gone.id;search.dispatchEvent(new Event("input"));
check(document.querySelector("#events [data-target-id='"+CSS.escape(gone.id)+"']"),"discard_can_be_inspected");
check([...active.values()].length===0,"no_structural_protection");
const previewMode=document.getElementById("mode");
const mode=m=>{previewMode.value=m;previewMode.dispatchEvent(new Event("change"));};
idx(confirmed-1);
check(chartHits.some(x=>x.id===c.id),"h4_history_before_toggle");
mode("active");
check(previewMode.value==="active" && !chartHits.some(x=>x.id===c.id),"h4_active_hides_candidate");
check(document.getElementById("chart").dataset.protections==="0","h4_active_no_authority");
mode("history");
check(chartHits.some(x=>x.id===c.id),"h4_history_restores_candidate");
const relIdx=frames.findIndex(f=>f.delta.nodes.some(n=>n.kind==="HIERARCHY_LEG"));
if(relIdx>=0){
 const rel=frames[relIdx].delta.nodes.find(n=>n.kind==="HIERARCHY_LEG");
 idx(relIdx); check(cache.nodes.has(rel.id),"hierarchy_visible_at_available_cut");
 if(relIdx>0){idx(relIdx-1);check(!cache.nodes.has(rel.id),"hierarchy_not_visible_at_earlier_cut");idx(relIdx);}
 search.value=rel.id;search.dispatchEvent(new Event("input"));
 document.querySelector("#events [data-target-id='"+CSS.escape(rel.id)+"']")?.click();
 check(selected===rel.id&&document.getElementById("inspector").textContent.includes(rel.payload.reason),"hierarchy_reason_inspectable");
 search.value="";search.dispatchEvent(new Event("input"));
}

if(methods.length>1){const sel=document.getElementById("method");sel.value=methods[1];sel.dispatchEvent(new Event("change"));
check(cache.method===methods[1]&&!cache.nodes.has(c.id),"h4_variant_isolation");}
mode(SCREEN_VIEW);
check(previewMode.value===SCREEN_VIEW,"h4_capture_mode_"+SCREEN_VIEW);

document.body.dataset.browserResult="passed";
const receipt=document.createElement("pre");receipt.id="browser-results";receipt.hidden=true;receipt.textContent=JSON.stringify(checks);document.body.append(receipt);
}catch(e){document.body.dataset.browserResult="failed";const r=document.createElement("pre");r.id="browser-error";r.textContent=e.stack;document.body.append(r);}
})();
'''


def default_browser():
    candidates = [
        shutil.which("chrome"), shutil.which("chromium"), shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    return next((Path(x) for x in candidates if x and Path(x).is_file()), None)


def invoke(chrome: Path, profile: Path, html: Path, *flags: str) -> str:
    command = [
        str(chrome), "--headless=new", "--disable-background-networking",
        "--disable-component-update", "--disable-sync", "--disable-extensions",
        "--no-first-run", "--window-size=1480,1050", "--virtual-time-budget=5000",
        f"--user-data-dir={profile}", *flags, html.as_uri(),
    ]
    if os.name != "nt" and os.geteuid() == 0:
        command.insert(1, "--no-sandbox")
    opts = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    done = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                          check=False, timeout=40, **opts)
    if done.returncode:
        raise RuntimeError(f"Chromium falló: {done.stderr[-900:]}")
    return done.stdout


def run(compiled: Path, replay: Path, output: Path, chrome: Path) -> dict:
    template = compiled.read_text(encoding="utf-8-sig")
    if "__VENDOR__" in template or "</body>" not in template:
        raise ValueError("El HTML no está compilado.")
    p = json.loads(replay.read_bytes())
    payload = json.dumps(p, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    output.mkdir(parents=True, exist_ok=True)
    checks = None
    by_mode = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        base = Path(temp).resolve()
        for view in ("history", "active"):
            src = (SELF_TEST_H4 if p.get("frame")=="H4" else SELF_TEST).replace("PAYLOAD", payload, 1).replace('SCREEN_VIEW', json.dumps(view))
            test_html = base / f"test-{view}.html"
            test_html.write_text(template.replace("</body>", "<script>"+src+"</script></body>"),
                                 encoding="utf-8")
            dom = invoke(chrome, base / f"profile-dom-{view}", test_html, "--dump-dom")
            if not re.search(r'<body[^>]+data-browser-result="passed"', dom):
                error = re.search(r'<pre id="browser-error">(.*?)</pre>', dom, re.S)
                raise AssertionError(error.group(1) if error else "Sin recibo del navegador.")
            result = re.search(r'<pre id="browser-results"[^>]*>(.*?)</pre>', dom, re.S)
            checks = json.loads(result.group(1))
            by_mode[view] = checks
            screenshot = (output / f"msg-v2-{view}.png").resolve()
            invoke(chrome, base / f"profile-capture-{view}", test_html, f"--screenshot={screenshot}")
            if screenshot.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
                raise AssertionError("Captura PNG inválida.")
    receipt = {"browser": chrome.name, "synthetic": p["synthetic"], "checks": checks, "checks_by_mode": by_mode,
               "captures": ["msg-v2-history.png", "msg-v2-active.png"]}
    (output / "recibo_browser_msg_v2.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+"\n",
                                                     encoding="utf-8")
    return receipt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("compiled_html", type=Path)
    cli.add_argument("replay_json", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--chrome", type=Path, default=default_browser())
    a = cli.parse_args()
    if not a.chrome:
        cli.error("No se encontró Chromium/Chrome/Edge local; usa --chrome.")
    print(json.dumps(run(a.compiled_html, a.replay_json, a.output, a.chrome),
                     ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
