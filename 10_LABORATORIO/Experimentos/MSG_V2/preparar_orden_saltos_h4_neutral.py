
"""Build a neutral synthetic-only review packet, never send it from this script."""
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import argparse
import hashlib
import json
import secrets
import sys
from html import escape

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from auditar_autoridad_h4 import private_root,encode,dump,digest
from capturar_orden_saltos_h4 import sequence,search_orders,mirrored_jumps,geometry_fixture
from capturar_autoridad_h4_didactica import candles,cases
from replay_fractal_h4 import O,T,STEP
from revision_ciega_hsi04 import svg

RUBRIC="""# Revisión neutral H4
Cada ficha es una serie sintética distinta, con OHLC y reloj relativos. Sólo se permite la información que aparece hasta el cierre de la última vela. No deduzca un recorrido intravela de OHLC.
En cada ficha: cite origen y confirmación exacta de los pivotes utilizables al abrir la vela final; separe el objetivo, el origen de la pierna y el eventual protector. Separe estructura interna de externa, y una estructura geométrica de una autoridad con testigo propio. Identifique el tipo de contacto: toque, mecha, cuerpo, salto, o evidencia insuficiente. Explique si puede defender continuidad, reemplazo, pérdida, suspensión, recuperación o indeterminación; indique qué observación posterior faltaría. Sobre el mismo precio, distinga identidades por su origen.
Una evidencia futura, una concesión retroactiva o una falsa ruptura invalida la propuesta. No consulte la guía didáctica, casos anteriores, criterios del motor ni fuentes externas; declare si ha visto la ficha o una respuesta. Si un pivote se confirma exactamente al abrir, documente la igualdad sin suponer que equivale a conocimiento previo. En un salto distinga continuidad temporal de continuidad de precios; no etiquete un giro sólo por abrir al otro lado. La cobertura no da puntos. Se admiten metodologías alternativas si documentan el alcance y controles; no se exige concordar con el motor. Devolver los campos de la plantilla en un archivo sellado antes de debatir con nadie.
"""


def select(seeds):
    wanted_geom={"protector_antes","objetivo_antes"}
    wanted_life={"nacimiento","reemplazo_intacto","bos_interno_sin_traspaso","invalida_sin_giro","opuesta_posterior","competencia_sin_eleccion"}
    wanted_jump={"salto_recupera","salto_sigue_comprometido"}
    selected={}
    for seed in seeds:
        mirror=seed%2==0
        rows=geometry_fixture(seed,mirror)
        _,f=sequence(rows,"A")
        options=sorted((k[0],k[1],rows) for k,_ in search_orders(rows,f) if k[0] in wanted_geom)
        for method,atomic in (("C",False),("A",True)):
            bars=candles(seed,mirror,wide=atomic)
            from capturar_autoridad_h4_didactica import replay
            ff=replay(bars,method,atomic)["frames"][method]
            for tag,i,node in cases(bars,ff):
                if tag in wanted_life and 0<i<len(bars)-1:options.append((tag,i,bars))
                if tag=="persiste" and 0<i<len(bars)-1 and method=="C":
                    for t in sorted(wanted_jump):
                        mod=mirrored_jumps(bars,i,node,"recupera" if t=="salto_recupera" else "sigue")
                        if mod:options.append((t,i+1,mod))
        # One source seed per case, never two cutoffs or mirror twins from the same series.
        pick=next(((tag,i,bars) for tag,i,bars in options if tag not in selected and i>=11),None)
        if pick:
            tag,i,bars=pick
            selected[tag]=dict(seed=seed,mirror=mirror,rows=bars[:i+1])
        if set(selected)==wanted_geom|wanted_life|wanted_jump:break
    assert set(selected)==wanted_geom|wanted_life|wanted_jump,set(selected)
    return selected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("custody",type=Path,help="Separate private directory for reproduction recipe and key")
    parser.add_argument("--recipe",type=Path,help="Optional locally held recipe for exact verification")
    args=parser.parse_args()
    out=private_root(args.out)
    custody=private_root(args.custody)
    if out==custody or out.is_relative_to(custody) or custody.is_relative_to(out):
        raise ValueError("The deliverable and custody directories must be separate")
    if args.recipe:
        recipe=json.loads(private_root(args.recipe).read_bytes())
    else:
        recipe={"seeds":[secrets.randbits(128) for _ in range(256)],
                "label_nonce":secrets.token_hex(24)}
    assert len(recipe["seeds"])==len(set(recipe["seeds"]))==256
    assert all(type(n) is int and 0<=n<2**128 for n in recipe["seeds"])
    nonce=bytes.fromhex(recipe["label_nonce"]); assert len(nonce)==24
    selections=select(recipe["seeds"])
    out.mkdir(exist_ok=False,parents=True)
    custody.mkdir(exist_ok=False,parents=True)
    dump(custody/"RECETA_PRIVADA_NO_COMPARTIR.json",recipe)
    private={}; cases_public={}
    for tag,values in selections.items():
        src=values["rows"]
        raw=encode(src)
        id="HN-"+hashlib.sha256(nonce+raw).hexdigest()[:12].upper()
        cases_public[id]={"cut":src[-1][T]+946684800,"candles":[{**b,O:b[O]+946684800,T:b[T]+946684800} for b in src]}
        private[id]=dict(stratum=tag,seed=values["seed"],mirror=values["mirror"],cut=src[-1][T])
    assert len({x["seed"] for x in private.values()})==len(private)
    assert {x["mirror"] for x in private.values()}=={False,True}
    page=["<!doctype html><meta charset=utf-8><title>Fichas H4 neutrales</title><h1>Fichas H4</h1>"]
    for k,v in sorted(cases_public.items()):
        assert v["cut"]==v["candles"][-1][T]
        page.extend((f"<details><summary>{escape(k)}</summary>",svg(dict(**v,focus_level=None)),"</details>"))
    files={"FICHAS.html":"".join(page).encode("utf8"),"RUBRICA.md":RUBRIC.encode("utf8"),
           "EVIDENCIA.json":encode(cases_public),"PLANTILLA.json":encode({k:{f:None for f in
           ("pivotes","confirmacion","objetivo","protector","alcance","evidencia","estado","alternativa")} for k in cases_public})}
    manifest={k:hashlib.sha256(v).hexdigest() for k,v in files.items()}
    files["MANIFIESTO.json"]=encode({"sha256":manifest})
    path=out/"H4_PAQUETE_NEUTRAL_NO_ENVIADO.zip"
    with ZipFile(path,"x",ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(1980,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        assert not z.testzip() and set(z.namelist())==set(files)
        assert all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in manifest.items())
    dump(custody/"CLAVE_SELLADA_H4_NO_ENTREGAR.json",dict(disposition="NO_CONTACT_AUTHORIZED",zip_sha256=digest(path),cases=private))
    print(len(cases_public),digest(path),hashlib.sha256(files["MANIFIESTO.json"]).hexdigest())


if __name__=="__main__":
    main()
