"""Run MSG Chromium assertions using real-time DevTools rather than virtual-time RAF."""
import argparse
import base64
import importlib.util
import json
import os
from pathlib import Path
import secrets
import socket
import struct
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import urlopen

spec=importlib.util.spec_from_file_location("msg_browser_assertions",Path(__file__).with_name("autoprueba_chromium.py"))
assert spec and spec.loader
driver=importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)


class Channel:
    def __init__(self,address):
        u=urlsplit(address)
        self.s=socket.create_connection((u.hostname,u.port),15)
        self.s.settimeout(30)
        token=base64.b64encode(secrets.token_bytes(16)).decode()
        self.s.sendall((f"GET {u.path} HTTP/1.1\r\nHost: {u.netloc}\r\nUpgrade: websocket\r\n"
                        f"Connection: Upgrade\r\nSec-WebSocket-Key: {token}\r\n"
                        "Sec-WebSocket-Version: 13\r\n\r\n").encode())
        self.r=self.s.makefile("rb")
        reply=self.r.readline()
        if b" 101 " not in reply: raise RuntimeError(reply.decode())
        while self.r.readline().strip(): pass
        self.n=0

    def recv(self):
        parts=[]
        while True:
            h=self.r.read(2)
            if not h: raise RuntimeError("DevTools closed")
            op=h[0]&15; n=h[1]&127
            if n==126:n=struct.unpack("!H",self.r.read(2))[0]
            if n==127:n=struct.unpack("!Q",self.r.read(8))[0]
            if h[1]&128: raise RuntimeError("Unexpected masked server data")
            b=self.r.read(n)
            if op==8: raise RuntimeError("DevTools close frame")
            if op==9:
                self.send_frame(10,b)
                continue
            if op==10: continue
            parts.append(b)
            if h[0]&128:return json.loads(b"".join(parts))

    def send_frame(self,op,data):
        n=len(data)
        head=bytes([128|op,128|n]) if n<126 else bytes([128|op,254])+struct.pack("!H",n) if n<65536 else bytes([128|op,255])+struct.pack("!Q",n)
        key=secrets.token_bytes(4)
        self.s.sendall(head+key+bytes(x^key[i%4] for i,x in enumerate(data)))

    def call(self,method,**params):
        self.n+=1
        self.send_frame(1,json.dumps({"id":self.n,"method":method,"params":params}).encode())
        while True:
            msg=self.recv()
            if msg.get("id")!=self.n:continue
            if "error" in msg: raise RuntimeError(msg["error"])
            return msg.get("result",{})

    def eval(self,exp):
        ret=self.call("Runtime.evaluate",expression=exp,awaitPromise=True,returnByValue=True)
        if "exceptionDetails" in ret:raise RuntimeError(ret["exceptionDetails"].get("text"))
        return ret["result"].get("value")

    def close(self):
        self.r.close()
        self.s.close()


def run(compiled,replays,output):
    chrome=driver.default_browser()
    if not chrome:raise RuntimeError("Chrome is not installed")
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        p=Path(profile)
        opts={"creationflags": subprocess.CREATE_NO_WINDOW} if os.name=="nt" else {}
        proc=subprocess.Popen([str(chrome),"--headless=new","--disable-background-networking",
                               "--no-first-run","--disable-extensions","--disable-sync",
                               "--remote-debugging-port=0",f"--user-data-dir={profile}","about:blank"],
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**opts)
        try:
            portfile=p/"DevToolsActivePort"
            for _ in range(120):
                if portfile.is_file():break
                if proc.poll() is not None:raise RuntimeError("Chrome exited early")
                time.sleep(.1)
            port=int(portfile.read_text().splitlines()[0])
            with urlopen(f"http://127.0.0.1:{port}/json/list",timeout=6) as reply: targets=json.load(reply)
            c=Channel(next(x["webSocketDebuggerUrl"] for x in targets if x["type"]=="page"))
            try:
                c.call("Page.enable")
                c.call("Emulation.setDeviceMetricsOverride",width=1480,height=1050,deviceScaleFactor=1,mobile=False)
                for name,path in replays:
                    dest=output/name;dest.mkdir(exist_ok=True)
                    packet=json.loads(path.read_bytes())
                    payload=json.dumps(packet,ensure_ascii=True,separators=(",",":"))
                    for view in ("history","active"):
                        file=compiled.resolve().as_uri()
                        c.call("Page.navigate",url=file)
                        for _ in range(300):
                            if c.eval("typeof window.loadMSG==='function' && document.readyState==='complete'"):break
                            time.sleep(.04)
                        c.eval(driver.SELF_TEST.replace("PAYLOAD",payload,1).replace("SCREEN_VIEW",json.dumps(view)))
                        result=c.eval("({status:document.body.dataset.browserResult,error:document.querySelector('#browser-error')?.textContent,checks:document.querySelector('#browser-results')?.textContent})")
                        if result.get("status")!="passed":raise RuntimeError(f"{name}/{view}: {result.get('error')}")
                        c.eval("new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
                        shot=c.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
                        content=base64.b64decode(shot["data"],validate=True)
                        if content[:8]!=b"\x89PNG\r\n\x1a\n":raise RuntimeError("Invalid screenshot")
                        (dest/f"msg-v2-{view}.png").write_bytes(content)
                    receipt={"browser":chrome.name,"synthetic":packet["synthetic"],"checks":json.loads(result["checks"]),
                             "captures":["msg-v2-history.png","msg-v2-active.png"]}
                    (dest/"recibo_browser_msg_v2.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
                    print(name,receipt,flush=True)
            finally: c.close()
        finally:
            proc.terminate()
            proc.wait(timeout=8)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("compiled",type=Path)
    cli.add_argument("private",type=Path)
    cli.add_argument("synthetic",type=Path)
    cli.add_argument("output",type=Path)
    a=cli.parse_args()
    run(a.compiled,[("verificacion-privada",a.private),("verificacion-sintetica",a.synthetic)],a.output)
