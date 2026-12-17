"""Build the ICT 4.0 Graphify graph from an immutable, allowlisted Git snapshot."""
from hashlib import sha256, sha384
from base64 import b64encode
from importlib.metadata import version
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import json
import re
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "12_MEMORIA/Graphify"
VERSION = "0.9.130"
AREAS = ("00_DIRECCION", "01_AGENTES", "02_INFRAESTRUCTURA", "03_DATOS_MERCADO",
         "04_MOTOR_TECNICO", "05_INTELIGENCIA_MACRO", "06_PRODUCCION", "07_ESTRATEGIAS",
         "08_GESTION_RIESGO", "09_EJECUCION", "10_LABORATORIO", "11_CALIDAD_AUDITORIA",
         "13_REPORTES", "14_PANEL_CONTROL", "15_MANTENIMIENTO")
SUFFIXES = {".py", ".js", ".cjs", ".ts", ".ps1"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def tracked_source(path):
    p = PurePosixPath(path)
    return (len(p.parts) > 1 and p.parts[0] in AREAS and p.suffix in SUFFIXES
            and all(not s.startswith(".") and s.lower() not in
                    {"local", "vendor", "node_modules", "secrets", "credentials", "fixtures", "legacy", "__pycache__"}
                    for s in p.parts)
            and not p.name.endswith((".min.js", ".production.js")))


def offline_page(html):
    url="https://unpkg.com/vis-network@9.1.6/standalone/umd/vis-network.min.js"
    script = re.compile(r'<script\s+src="' + re.escape(url) +
                        r'"\s+integrity="sha384-([^"]+)"\s+crossorigin="anonymous">\s*</script>')
    vendor = (DEST/"vis-network-9.1.6.min.js").read_bytes()
    match = list(script.finditer(html))
    if (len(match)!=1 or sha256(vendor).hexdigest()
            !="576bb887733eb01bb52ee75b90ef46d818454de5fddb5b616fb8a298d307ca12"
            or b64encode(sha384(vendor).digest()).decode()!=match[0][1]
            or b"</script" in vendor.lower()):
        raise RuntimeError("Recurso local de visualización no verificado.")
    html = script.sub(lambda _: "<script>"+vendor.decode("utf8")+"</script>", html, count=1)
    if re.search(r"""<(?:script|link)\b[^>]*(?:src|href)=["']https?://""",html,re.I):
        raise RuntimeError("El grafo aún contiene recursos ejecutables externos.")
    policy = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; worker-src blob:;">"""
    if html.count("<head>")!=1:
        raise RuntimeError("No se pudo aplicar la política sin conexiones.")
    return html.replace("<head>","<head>"+policy,1).encode("utf8")


def main():
    if version("graphifyy") != VERSION:
        raise RuntimeError("Use el Graphify local fijado para ICT 4.0.")
    if DEST.resolve() != DEST or git("check-ignore", "12_MEMORIA/Graphify/graphify-out/graph.json").strip()==b"":
        raise RuntimeError("La salida del grafo debe quedar fuera de Git.")
    rev=git("rev-parse", "--verify", "HEAD").decode().strip()
    records=git("ls-tree", "-r", "-z", rev).split(b"\0")
    sources={}
    env={k:v for k,v in os.environ.items() if not any(word in k.upper() for word in
         ("API_KEY", "TOKEN", "API_BASE", "GRAPHIFY_BACKEND", "OLLAMA", "AWS_", "GOOGLE_APPLICATION_CREDENTIALS"))}
    env["PYTHONUTF8"]="1"
    with TemporaryDirectory(prefix="ict4-codigo-", dir=DEST) as d:
        corpus=Path(d)
        requested = []
        for record in records:
            if not record:
                continue
            meta, name = record.split(b"\t", 1)
            mode, kind, oid=meta.decode().split(" ")
            path=name.decode("utf8")
            if mode not in ("100644","100755") or kind!="blob" or not tracked_source(path):
                continue
            requested.append((path,oid))
        import io
        stream=io.BytesIO(subprocess.check_output(["git","cat-file","--batch"],cwd=ROOT,
            input=b"".join(oid.encode("ascii")+b"\n" for _,oid in requested)))
        for path,oid in requested:
            digest, kind, size=stream.readline().decode("ascii").rstrip("\n").split(" ")
            if digest!=oid or kind!="blob":
                raise RuntimeError("La revisión del archivo no coincide.")
            blob=stream.read(int(size))
            if len(blob)!=int(size) or stream.read(1)!=b"\n":
                raise RuntimeError("Blob de Git incompleto.")
            if len(blob) > 800_000:
                raise RuntimeError(f"Verifique el archivo fuente demasiado grande: {path}")
            out=corpus.joinpath(*PurePosixPath(path).parts)
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(blob)
            sources[path]=sha256(blob).hexdigest()
        if not sources:
            raise RuntimeError("No hay código versionado permitido.")
        subprocess.run([sys.executable,"-B","-m","graphify","extract",str(corpus),"--code-only",
                        "--max-workers","2","--out",str(corpus),"--force","--no-gitignore"],env=env,cwd=corpus,check=True)
        folder=corpus/"graphify-out"
        graph=folder/"graph.json"
        subprocess.run([sys.executable,"-B","-m","graphify","cluster-only",str(corpus),
                        "--graph",str(graph),"--no-label"],env=env,cwd=corpus,check=True)
        raw=graph.read_bytes()
        obj=json.loads(raw)
        edges=obj.get("links",obj.get("edges",[]))
        if not obj["nodes"] or not edges:
            raise RuntimeError("Graphify no produjo nodos y relaciones.")
        if not any("cadena_piloto" in str(node.get("source_file", ""))+str(node.get("label", "")) for node in obj["nodes"]):
            raise RuntimeError("No se encontró el replay del piloto.")
        refs={node["source_file"] for node in obj["nodes"] if node.get("source_file")}
        if not refs or not refs.issubset(sources):
            raise RuntimeError("El grafo contiene referencias fuera del corpus permitido.")
        artifacts={"graph.json":raw, "GRAPH_REPORT.md":(folder/"GRAPH_REPORT.md").read_bytes(),
                   "graph.html":offline_page((folder/"graph.html").read_text(encoding="utf8"))}
        dest=DEST/"graphify-out"
        dest.mkdir(exist_ok=True)
        for name,payload in artifacts.items():
            (dest/name).write_bytes(payload)
        receipt={"project":"ict-4.0","graphify":VERSION,"git_sha":rev,"mode":"OFFLINE_AST_CODE_ONLY",
                 "nodes":len(obj["nodes"]),"edges":len(edges),"source_count":len(sources),"sources":sources,
                 "graph_sha256":sha256(raw).hexdigest()}
        (dest/"recibo-ict4.json").write_text(json.dumps(receipt,indent=2,ensure_ascii=False),encoding="utf8")
        print(json.dumps({k:v for k,v in receipt.items() if k!="sources"}))


if __name__=="__main__":
    main()
