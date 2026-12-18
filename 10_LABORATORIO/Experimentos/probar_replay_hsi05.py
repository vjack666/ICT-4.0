"""Chromium smoke of the real local HSI replay, without a visible window."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

SCRIPT=r"""
try{
  const E=id=>document.getElementById(id);
  const packs=JSON.parse(E("pack").textContent);
  const assert=(ok,msg)=>{if(!ok) throw new Error(msg)};
  let count=0;
  for (const [key,frames] of Object.entries(packs)){
    E("frame").value=key; E("frame").dispatchEvent(new Event("change"));
    for(const x of frames){
      const b=document.body.dataset;
      assert(b.hash===x.sha256&&Number(b.cut)===x.packet.cut,"different replay close");
      assert(JSON.stringify(JSON.parse(E("state").textContent))===JSON.stringify(x.packet.state),"different visual state");
      const nodes=[...document.querySelectorAll("#chart [data-record]")];
      const read=nodes.map(n=>JSON.parse(n.getAttribute("data-record"))).sort((a,b)=>a.id.localeCompare(b.id));
      const expected=[...x.packet.marks].sort((a,b)=>a.id.localeCompare(b.id));
      assert(JSON.stringify(read)===JSON.stringify(expected),"different chart marks");
      for(const node of nodes){
        const k=JSON.parse(node.getAttribute("data-record")).kind;
        assert(k==="FVG" ? node.tagName.toLowerCase()==="rect"&&Number(node.getAttribute("height"))>0 :
          node.tagName.toLowerCase()==="line"&&node.getAttribute("y1")===node.getAttribute("y2"),"wrong geometry");
      }
      count++; E("next").click();
    }
    assert(E("next").disabled,"replay advanced beyond its clip");
    if(frames.length>1){ E("prev").click(); assert(Number(document.body.dataset.cut)===frames.at(-2).packet.cut,"reverse mismatch"); }
  }
  E("play").click(); assert(E("play").textContent==="Pausa","play missing");
  E("speed").value="3"; E("speed").dispatchEvent(new Event("change"));
  assert(E("play").textContent==="Play","speed change did not pause");
  document.body.dataset.hsiAudit="PASS:"+count;
}catch(e){document.body.dataset.hsiAudit="FAIL:"+e.message;}
"""


def check(page,browser):
    src=page.read_text(encoding="utf-8").replace("</body>","")
    with TemporaryDirectory(prefix="ict4-hsi-browser-",ignore_cleanup_errors=True) as tmp:
        root=Path(tmp)
        test=root/"hsi-check.html"
        test.write_text(src+"<script>"+SCRIPT+"</script>",encoding="utf-8")
        out=subprocess.run([str(browser),"--headless=new","--disable-gpu","--no-first-run",
            "--disable-background-networking",f"--user-data-dir={root/'profile'}",
            "--virtual-time-budget=8000","--dump-dom",test.as_uri()],
            check=True,capture_output=True,timeout=95,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        seen=re.search(rb'data-hsi-audit="([^"]+)"',out.stdout)
        if not seen or not seen[1].startswith(b"PASS:"):
            raise ValueError(seen[1].decode(errors="replace") if seen else "browser verdict missing")
        return int(seen[1].split(b":")[1])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("page",type=Path)
    p.add_argument("--browser",type=Path)
    a=p.parse_args()
    edge=Path(os.environ.get("ProgramFiles(x86)",""))/"Microsoft/Edge/Application/msedge.exe"
    root=Path(os.environ.get("LOCALAPPDATA",""))/"ms-playwright"
    chrome=next((x for x in sorted(root.glob("chromium-*/chrome-win/chrome.exe"),reverse=True) if x.is_file()),None)
    selected=a.browser or chrome or edge
    print(json.dumps({"offline_browser":selected.name,"cuts":check(a.page,selected),
                      "rendered_html_sha256":sha256(a.page.read_bytes()).hexdigest()}))
