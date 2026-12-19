"""Consolidate previously issued D1 cards and unfamiliar development controls."""
import argparse
from collections import Counter
from hashlib import sha256
from html import escape
import json
from math import log
from pathlib import Path
from secrets import SystemRandom, token_hex
from statistics import median
from zipfile import ZIP_DEFLATED, ZipFile

from adjudicar_episodios_d1 import SPLIT, read_case
from contrastar_transferencia_d1 import inspect
from preparar_revision_c2 import digest, encode, freeze
from revision_ciega_hsi04 import D1_EPISODE_PACKETS, O, T, axis, private_root, svg

BASIS="02a8e6921f7a31f7831a90c37f251d1d748d0419"
PACKET="ICT4_D1_REVISION_INDEPENDIENTE_CIEGA.zip"
ORIGINALS=(
    ("D1_REVISION_CIEGA_DESARROLLO_PRIVADO.zip","CONTROL_INTERNO_SEPARADO.json"),
    ("D1_ANEXO_CIEGO_JERARQUIA_PRIVADO.zip","CONTROL_JERARQUIA_PRIVADO_FUERA_DEL_ZIP.json"),
)
EXTRA=(
    ("AUDUSD","displacement",1326931200,"replacement","BULLISH"),
    ("EURGBP","displacement",1533686400,"replacement","BULLISH"),
    ("GBPUSD","displacement",1419379200,"replacement","BEARISH"),
    ("USDJPY","fixed",1405641600,"replacement","BEARISH"),
    ("AUDUSD","displacement",1333584000,"retention","BULLISH"),
    ("USDJPY","fixed",1483660800,"retention","BULLISH"),
    ("EURGBP","fixed",1350432000,"retention","BEARISH"),
    ("EURUSD","fixed",1330041600,"retention","BEARISH"),
)
RUBRIC="""# Revisión independiente · estructura D1

Use solo estas velas cerradas. No consulte precios posteriores, informes del motor,
dictámenes anteriores ni paquetes diagnósticos. El tiempo es el eje del bróker, no UTC certificado.
Si ya conoce algún resultado asignado, no firme la declaración de revisión ciega: avise al coordinador.
La muestra fue seleccionada con propósitos diagnósticos; no sirve para estimar frecuencias.
Use el mismo criterio para ambos sentidos. No toda mecha es ruptura y no toda ruptura local tiene alcance externo.
No infiera ejecución de liquidez usando solo OHLC. Un nivel intacto, su vigencia y su rol histórico son preguntas diferentes.

Complete la plantilla con su nombre, declaración de no exposición y un juicio por ficha.
- phase: TENDENCIA, RETROCESO, CONSOLIDACION, TRANSICION, REVERSION, CONTINUACION o INDETERMINADO.
- direction: ALCISTA, BAJISTA, NEUTRA o INDETERMINADA. Separe el impulso local en evidence.
- authority_change: CONSERVA, SUSPENDE, INVALIDA, REEMPLAZA, PROMUEVE,
  ASIGNACION_NUEVA, SIN_AUTORIDAD o INDETERMINADO. Justifique por qué la estructura que propone tiene alcance externo.
- decision_cut: epoch de cierre cuando la evidencia estuvo disponible, o null si no determinable.
- known_protection: null si no puede acreditarla, o un objeto con price,
  confirmed_by_broker_epoch y date_broker_axis; siempre con evidencia en el corte o anterior.
- evidence: cite fecha, precio y relación entre el nivel anterior, el nuevo y el objetivo original/vigente.
  Distinga mecha, salto y cierre; explique qué confirma, qué refuta y qué queda incierto.
  Si identifica una suspensión sin ruptura, distíngala de una invalidez por precio.

Devuelva el JSON completo sin modificar el hash del manifiesto. Mantenga su juicio cerrado antes de ver comparaciones.
"""
FIELDS=("open","high","low","close")


def source_records(manifest, root):
    review=root/"Revision_pareada_ciega"
    entries=[]
    for name,route in ORIGINALS:
        path=review/name
        if digest(path)!=D1_EPISODE_PACKETS[name][0]:
            raise ValueError("Original packet does not match recorded identity")
        old=json.loads((review/route).read_bytes())["routing"]
        with ZipFile(path) as z:
            src=json.loads(z.read("EVIDENCIA_OHLC.json"))
        if set(old)!=set(src):
            raise ValueError("Original routing mismatch")
        for orig,q in old.items():
            rows,source_hash=read_case(manifest,q["symbol"],q["cut"])
            indexed={r[T]:r for r in rows}
            for b in src[orig]["candles"]:
                r=indexed.get(b[T])
                if not r or r[O]!=b[O] or any(abs(r[k]-float(b[k]))>1e-9 for k in FIELDS):
                    raise ValueError("Original OHLC do not match verified history")
            entries.append((rows,{"original_case":orig,"source_hash":source_hash,**q}))
    forbidden={}
    for bars,q in entries:
        forbidden.setdefault(q["symbol"],set()).add(q["cut"])
    for symbol in forbidden:
        examples=json.loads((root/(symbol+"_MSG_V2_CAPAS_PRIVADO.json")).read_bytes())
        forbidden[symbol].update(f["cut"] for seq in examples["frames"].values() for f in seq)
    for symbol,method,cut,kind,direction in EXTRA:
        if any(abs(x-cut)<28*86400 for x in forbidden.get(symbol,())):
            raise ValueError("Extra is not sufficiently distant from known review/example cuts")
        forbidden.setdefault(symbol,set()).add(cut)
        rows,source_hash=read_case(manifest,symbol,cut)
        scale=median(log(r["high"]/r["low"]) for r in rows if r[T]<SPLIT)
        audit=inspect(rows,symbol,method,scale,True,hierarchy=kind=="replacement")
        expected="ACTIVE_REPLACEMENT_INTACT" if kind=="replacement" else "RETAINS_ACTIVE"
        old=audit["old"]
        if audit["status"]!=expected or (direction=="BULLISH")!=(old["payload"]["point"]["side"]=="DOWN"):
            raise ValueError(f"Shortlisted control failed targeted replay: {symbol} {cut} {audit['status']}")
        entries.append((rows,{"symbol":symbol,"cut":cut,"method":method,"source_hash":source_hash,
                              "sample_role":kind,"candidate_reference":audit}))
    return entries


def build(manifest,root,out):
    root=private_root(root)
    out=private_root(out)
    out.mkdir()
    entries=source_records(manifest,root)
    SystemRandom().shuffle(entries)
    public={}; key={}
    for rows,meta in entries:
        alias="F-"+token_hex(4).upper()
        if alias in public:
            raise RuntimeError("Duplicate alias")
        public[alias]={"candles":rows,"cut":rows[-1][T]}
        key[alias]=meta
    page=("<!doctype html><html lang='es'><meta charset='utf-8'><title>Fichas D1</title>"
          "<style>body{background:#151e2b;color:#f3f6fb;font:16px system-ui;margin:2rem auto;max-width:1050px;padding:1rem}"
          "summary{cursor:pointer}article{margin-bottom:1.5rem}</style><h1>Fichas D1</h1>"
          "<p>Gráficos sin anotaciones. Los OHLC completos están en el JSON.</p>")
    for alias,item in public.items():
        page+=f"<article><h2>{escape(alias)} · {axis(item['cut'])}</h2>"
        for span,label in ((100,"Últimos cierres"),(None,"Contexto completo")):
            page+=f"<details {'open' if span else ''}><summary>{label}</summary>"+svg(
                {"candles":item["candles"][-span:] if span else item["candles"],"cut":item["cut"],"focus_level":None})+"</details>"
        page+="</article>"
    members={"EVIDENCIA_OHLC.json":encode(public),"FICHAS_CIEGAS.html": (page+"</html>").encode(),
             "RUBRICA.md":RUBRIC.encode()}
    seal={"schema":"D1_ACCEPTANCE_BLIND_1","cases":sorted(public),
          "sha256_evidence":sha256(members["EVIDENCIA_OHLC.json"]).hexdigest(),
          "sha256_files":{k:sha256(v).hexdigest() for k,v in members.items()}}
    members["MANIFIESTO.json"]=encode(seal)
    shape={"authority_change":"","decision_cut":None,"direction":"","evidence":"","known_protection":None,"phase":""}
    members["PLANTILLA.json"]=encode({"manifest_sha256":sha256(members["MANIFIESTO.json"]).hexdigest(),
        "reviewer":"","unexposed_to_engine_verdicts":False,"cases":{k:shape for k in public}})
    intended=out/PACKET
    with ZipFile(intended,"x",compression=ZIP_DEFLATED,compresslevel=7) as z:
        for k,raw in members.items():z.writestr(k,raw)
    with ZipFile(intended) as z:
        if z.testzip() is not None or set(z.namelist())!=set(members) or any(z.read(k)!=v for k,v in members.items()):
            raise ValueError("Archive failed verification")
    private=out/"CLAVE_D1_ACEPTACION_NO_COMPARTIR.json"
    checksum=freeze(private,encode({"basis":BASIS,"packet_sha256":digest(intended),"routing":key}))
    print(json.dumps({"packet_sha256":digest(intended),"manifest_sha256":sha256(members["MANIFIESTO.json"]).hexdigest(),
        "cases":len(public),"key_sha256":checksum,"extras":dict(Counter(q.get("sample_role") for q in key.values() if "sample_role" in q))}))


def geometria_neutral(bars):
    """Facts only: 3+3 strict extrema, then price interactions after confirmation."""
    out = []
    for end in range(6, len(bars)):
        j = end - 3
        for side, compare in (("high", max), ("low", min)):
            p = bars[j][side]
            if p != compare(b[side] for b in bars[j-3:j+4]) or sum(
                b[side] == p for b in bars[j-3:j+4]
            ) != 1:
                continue
            ident = f"P{len(out)+1:04d}"
            level = {"id":ident,"lado":side,"precio":p,"origen":bars[j][O],
                     "disponible":bars[end][T],"hechos":[]}
            for i in range(end+1, len(bars)):
                b = bars[i]
                if b[O] < level["disponible"]:
                    continue
                prev = bars[i-1]["close"]
                op,cl = b["open"],b["close"]
                cross=lambda a,c: "sube" if a<=p<c else "baja" if a>=p>c else None
                close,body,gap = cross(prev,cl),cross(op,cl),cross(prev,op)
                contact=b["low"]<=p<=b["high"]
                wick=b["low"]<=p<min(op,cl) or max(op,cl)<p<=b["high"]
                if contact or gap or close:
                    level["hechos"].append({O:b[O],T:b[T],**{k:b[k] for k in FIELDS},
                       "cierre_previo":prev,"contacto":contact,"mecha":wick,"cuerpo":body,
                       "cruce_entre_cierres":close,"salto_apertura":gap})
            out.append(level)
    return out


def neutral_focal(source, target):
    """Extend the existing four-case private ZIP; no route/key/engine dependency."""
    source, target = private_root(source), private_root(target)
    names={"FICHAS.html","EVIDENCIA_OHLC.json","RUBRICA.md","MANIFIESTO.json","RESPUESTA.json"}
    with ZipFile(source) as z:
        if len(z.namelist())!=len(names) or set(z.namelist())!=names or z.testzip() is not None:
            raise ValueError("Unexpected focal archive")
        raw={name:z.read(name) for name in names}
    old=json.loads(raw["MANIFIESTO.json"])
    if set(old)!={"EVIDENCIA_OHLC.json","FICHAS.html","RUBRICA.md"} or any(
        sha256(raw[k]).hexdigest()!=v for k,v in old.items()
    ):
        raise ValueError("Focal manifest mismatch")
    evidence=json.loads(raw["EVIDENCIA_OHLC.json"]); template=json.loads(raw["RESPUESTA.json"])
    if len(evidence)!=4 or set(evidence)!=set(template["casos"]) or template["manifest_sha256"]!=sha256(raw["MANIFIESTO.json"]).hexdigest():
        raise ValueError("Focal template mismatch")
    audit={}; neutral={}
    page=["<!doctype html><html lang='es'><meta charset='utf-8'><title>Geometria neutral D1</title>",
          "<style>body{margin:2rem auto;max-width:1000px;font:16px system-ui;background:#17212d;color:white}svg{width:100%}table{text-align:left}td,th{padding:.25rem .8rem}</style>",
          "<h1>Fichas D1: geometria observable</h1><p>Todos los candidatos 3+3 estrictos reciben el mismo estilo; son referencias auxiliares, no una clasificacion. Eje del proveedor.</p>"]
    for k,item in sorted(evidence.items()):
        answer=template["casos"][k]
        expected={"corte_evaluado_epoch_broker","disposicion_protector_anterior","origen_autoridad_nueva",
                  "protector_externo_anterior","pivote_interno_previo","objetivo_externo_previo",
                  "protector_nuevo","cierre_evento_epoch_broker","justificacion"}
        if set(answer)!=expected or any(answer[n] not in (None,"") for n in expected-{"corte_evaluado_epoch_broker"}):
            raise ValueError("Review template contains answers or extra fields")
        if set(item) not in ({"candles"}, {"candles","cut"}) or any(set(x)!={O,T,*FIELDS} for x in item["candles"]):
            raise ValueError("Focal evidence is not pure OHLC")
        b=item["candles"]; ct=template["casos"][k]["corte_evaluado_epoch_broker"]
        if not k.startswith("K-") or len(k)!=10 or not b or b[-1][T]!=ct or any(
            a[T]>=c[T] for a,c in zip(b,b[1:])) or not all(
            x[O]<x[T]<=ct and x["low"]<=min(x["open"],x["close"])<=max(x["open"],x["close"])<=x["high"] for x in b):
            raise ValueError("Invalid case cut or OHLC")
        seq=geometria_neutral(b)
        audit[k]={"velas":len(b),"pivotes":len(seq),"hechos":sum(len(p["hechos"]) for p in seq)}
        neutral[k]={"corte":ct,"pivotes":seq}
        page.extend([f"<section><h2>{escape(k)} | {axis(ct)}</h2>",
                     svg({"candles":b[-120:],"cut":ct,"focus_level":None,"neutral_levels":seq}),
                     "<details><summary>Contexto completo</summary>",
                     svg({"candles":b,"cut":ct,"focus_level":None,"neutral_levels":seq}),"</details>",
                     "<details><summary>Tabla de candidatos</summary><table><thead><tr><th>ID</th><th>Lado</th><th>Precio</th><th>Origen</th><th>Disponible</th></tr></thead><tbody>"])
        for p in seq:
            page.append(f"<tr><td>{p['id']}</td><td>{p['lado']}</td><td>{p['precio']}</td><td>{axis(p['origen'])}</td><td>{axis(p['disponible'])}</td></tr>")
        page.append("</tbody></table></details></section>")
    guide=raw["RUBRICA.md"]+("\n## Geometria auxiliar\n"
        "El anexo incluye todos los extremos 3+3 estrictos sin desempate: el nivel se conoce al cierre de la tercera vela a la derecha. "
        "Luego registra contactos, mechas y cruces: cuerpo usa apertura y cierre de la misma vela; salto usa cierre previo y apertura; cruce entre cierres usa ambos cierres. "
        "Pueden coexistir; ninguno acredita autoridad, continuidad, ni causa de un hueco. El catalogo no sustituye tu propio metodo. "
        "Justifica la identidad, disponibilidad previa y alcance de cada nivel; una confirmacion de pivote no es una asignacion de autoridad.\n").encode()
    files={"EVIDENCIA_OHLC.json":raw["EVIDENCIA_OHLC.json"],"FICHAS.html":"".join(page+["</html>"]).encode(),
           "RUBRICA.md":guide,"GEOMETRIA_NEUTRAL.json":encode(neutral)}
    files["MANIFIESTO.json"]=encode({k:sha256(v).hexdigest() for k,v in files.items()})
    template["manifest_sha256"]=sha256(files["MANIFIESTO.json"]).hexdigest()
    files["RESPUESTA.json"]=encode(template)
    if target.exists():
        raise FileExistsError(target)
    from zipfile import ZipInfo
    with ZipFile(target,"x") as z:
        for name,v in sorted(files.items()):
            z.writestr(ZipInfo(name,date_time=(1980,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        if z.testzip() or set(z.namelist())!=set(files) or any(z.read(k)!=v for k,v in files.items()):
            raise ValueError("Neutral archive failed verification")
    return {"casos":audit,"sha256":digest(target),"manifiesto_sha256":template["manifest_sha256"]}


if __name__=="__main__":
    import sys
    if len(sys.argv)==4 and sys.argv[1]=="--neutral-focal":
        print(json.dumps(neutral_focal(Path(sys.argv[2]),Path(sys.argv[3])),sort_keys=True))
        raise SystemExit(0)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest",type=Path);cli.add_argument("root",type=Path);cli.add_argument("output",type=Path)
    a=cli.parse_args()
    build(a.manifest,a.root,a.output)
