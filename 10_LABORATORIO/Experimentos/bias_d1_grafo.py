"""Experimental causal D1 history. Does not feed the strategy or place orders."""
from hashlib import sha256
from math import isfinite, log
from statistics import median
import json
from xml.etree import ElementTree as ET

from pivote_por_movimiento import directional_pivots
from estructura_activa import confirmed_structure

DAY=86400
GRAPH_SCHEMA="ict4.bias_d1.graph/1"


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def escala_2024(rows, begin, end):
    if not rows or any(not begin<=b["open_broker_epoch"]<b["closed_by_broker_epoch"]<end
                       or not 0<b["low"]<=b["high"] for b in rows):
        raise ValueError("Escala requiere solo velas validas del periodo de calibracion.")
    scale=median(log(b["high"]/b["low"]) for b in rows)
    if not isfinite(scale) or not 0<scale<1:
        raise ValueError("Escala de desplazamiento invalida.")
    return scale


def construir(rows, scale, source):
    """Build a DAG of closes, gaps, pivots, breaks and successive context cards."""
    opened=[b["open_broker_epoch"] for b in rows]
    closed=[b["closed_by_broker_epoch"] for b in rows]
    if not rows or opened!=sorted(set(opened)) or closed!=sorted(set(closed)):
        raise ValueError("Velas fuera de secuencia.")
    if any(not x<y for x,y in zip(opened,closed)):
        raise ValueError("Intervalo de vela invalido.")
    if not isinstance(source,str) or not source:
        raise ValueError("Identidad de captura requerida.")
    pivots=directional_pivots(rows,DAY,scale)
    reports=confirmed_structure(rows,DAY,pivots)
    when={}
    for p in pivots:
        when.setdefault(p["confirmed_closed_by_broker_epoch"],[]).append(p)
    broke={}
    for item in reports:
        broke.setdefault(item[0],[]).append(item)
    vertices, edges, cards, ids={},[],[],{}
    segment=0
    current={}
    saved={}
    bos=reference=warning=prior=None
    last_gap=None

    def node(kind,t,key,values,parents=()):
        ident=sha256(canonical([GRAPH_SCHEMA,source,scale,kind,t,key])).hexdigest()[:32]
        if ident in vertices:
            raise ValueError("Nodo repetido.")
        for rel,ref in parents:
            if ref not in vertices or vertices[ref]["known_at"]>t:
                raise ValueError("Arista hacia evidencia futura.")
            edges.append({"from":ident,"to":ref,"relation":rel})
        vertices[ident]={"kind":kind,"known_at":t,**values}
        return ident

    def pk(p):
        return p["direction"],p["pivot_open_broker_epoch"],p["confirmed_closed_by_broker_epoch"]

    bars={}
    for i,row in enumerate(rows):
        o,t,price=row["open_broker_epoch"],row["closed_by_broker_epoch"],row["close"]
        bar=node("CIERRE_D1",t,o,{"open_at":o,"close":price})
        bars[o]=bar
        if i and o-opened[i-1]!=DAY:
            segment+=1
            last_gap=node("SALTO_NO_VERIFICADO",t,o,{"from_open":opened[i-1],"to_open":o},
                          [("DETECTADO_EN",bar),("CIERRE_ANTERIOR",bars[opened[i-1]])])
            if bos: reference=bos
            bos=warning=None
            current={}
        for p in when.get(t,[]):
            x=pk(p)
            origin=x[1]
            n=node("SWING",t,x,{"direction":x[0],"origin":origin,"level":p["level"],"segment":segment},
                   [("EXTREMO",bars[origin]),("CONFIRMADO_AL_CIERRE",bar)])
            ids[x]=(n,segment)
            saved[x[0]]=n
            current[x[0]]=n
        flags=[]
        for _,kind,p,stage,protected in broke.get(t,[]):
            pid,sp=ids[pk(p)]
            px=ids[pk(protected)] if protected is not None else None
            same=sp==segment and (px is None or px[1]==segment)
            # An accepted continuation needs supporting swings and a protected level in its segment.
            # A turn warning may be displayed, but cannot establish direction.
            has_pair=set(current)=={"UP","DOWN"}
            parents=[("ROMPE_PIVOTE",pid),("CIERRE_QUE_ROMPE",bar)]
            if px: parents.append(("NIVEL_PROTEGIDO",px[0]))
            if last_gap: parents.append(("CONTINUIDAD_EVALUADA_CON",last_gap))
            verdict="REFERENCIA_NO_VERIFICADA"
            if same and kind=="CHoCH":
                warning=p["direction"]
                bos=None
                verdict="GIRO_PENDIENTE"
            elif same and kind=="BOS" and px and has_pair:
                verdict="ESTRUCTURA_LOCAL"
            ident=node(kind,t,pk(p),{"direction":p["direction"],"stage":stage,"verdict":verdict},parents)
            if kind=="BOS":
                reference=ident
                if verdict=="ESTRUCTURA_LOCAL":bos=ident;warning=None
            flags.append(ident)
        valid_pair = set(current)=={"UP","DOWN"} and vertices[current["UP"]]["level"]>vertices[current["DOWN"]]["level"]
        local=bool(bos and valid_pair and not warning)
        status=("ESTRUCTURA_LOCAL" if local else "GIRO_PENDIENTE" if warning else
                "RANGO_MEDIBLE_SIN_DIRECCION" if valid_pair else
                "REFERENCIA_NO_VERIFICADA" if len(saved)==2 or reference else "INSUFICIENTE")
        links=[("CORTE",bar)]
        if prior: links.append(("CONTINUA",prior))
        if last_gap: links.append(("ULTIMO_SALTO",last_gap))
        if bos: links.append(("DIRECCION_LOCAL",bos))
        if reference and reference!=bos:links.append(("BOS_DE_REFERENCIA",reference))
        links.extend(("EXTREMO_"+side,ref) for side,ref in sorted((current if valid_pair else saved).items()))
        links.extend(("CAMBIO",ref) for ref in flags)
        prior=node("CONTEXTO_D1",t,o,{"status":status,"bias":vertices[bos]["direction"] if local else None,
                "turn_watch":warning,"segment":segment,"share_with":["H4","H1","M15"],
                "entry_authorized":False},links)
        cards.append(prior)
    return {"schema":GRAPH_SCHEMA,"source":source,"scale":scale,"entry_authorized":False,
            "nodes":vertices,"edges":edges,"cards":cards}


def export_graphml(graph):
    """Portable GraphML view of the actual provenance edges; values stay private."""
    root=ET.Element("graphml",xmlns="http://graphml.graphdrawing.org/xmlns")
    ET.SubElement(root,"key",id="node_data",attrib={"for":"node","attr.name":"context","attr.type":"string"})
    ET.SubElement(root,"key",id="relation",attrib={"for":"edge","attr.name":"relation","attr.type":"string"})
    g=ET.SubElement(root,"graph",id="bias_d1",edgedefault="directed")
    for key,v in graph["nodes"].items():
        n=ET.SubElement(g,"node",id=key)
        ET.SubElement(n,"data",key="node_data").text=canonical(v).decode()
    for e in graph["edges"]:
        edge=ET.SubElement(g,"edge",source=e["from"],target=e["to"])
        ET.SubElement(edge,"data",key="relation").text=e["relation"]
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)
