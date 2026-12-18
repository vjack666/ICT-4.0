"""Strictly local, read-only MCP view of sealed backtest receipts and a synthetic cross-check."""
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import isclose
from pathlib import Path
import json

from auditoria_piloto_sintetica import SYNTHETIC, evaluate_synthetic

ROOT=Path(__file__).resolve().parents[3]
LOCAL=ROOT/"10_LABORATORIO/Backtesting/Local"
PRIVATE=LOCAL/"Piloto_EURUSD"
VENDOR=LOCAL/"MCP_Comparador"
CHECKPOINT = ("Direccion/checklist-23-bc43412f5943.json",
              "bc43412f59439c18ed70ee4cbf2712e9ef52118822c4a010df2dff21eb94ba07")
SENSITIVITY = ("Fase2_Exploratoria/sensibilidad-e88c5a46467e.json",
               "e88c5a46467e71c7091890476eea0e650c5426d4b8c6a5a396bee476d49e613b")
METRICS_SHA="a9145924652343037f366b2d73a33366883a32d563336db6bcd0782cc3b6f141"


def _sealed(root, name, expected):
    directory=root.resolve(strict=True)
    if directory!=root.absolute() or not directory.is_relative_to(LOCAL):
        raise ValueError("La fuente debe estar dentro del laboratorio local.")
    path=(directory/name).resolve(strict=True)
    if not path.is_relative_to(directory) or path.stat().st_size>2_000_000:
        raise ValueError("Recibo fuera de alcance.")
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=expected:
        raise ValueError("Recibo modificado. Usar una versión revisada.")
    return raw


def estado_piloto():
    """Devuelve solo conteos del punto de control del piloto ICT 4.0, sin cotizaciones."""
    packet=json.loads(_sealed(PRIVATE,*CHECKPOINT))
    rows=packet["criteria"]
    if (packet["id"]!="ICT4-EURUSD-01" or packet["entry_authorized"] is not False
            or packet["opens_holdout"] is not False or len({r["id"] for r in rows})!=23 or len(rows)!=23):
        raise ValueError("El punto de control no cumple el alcance.")
    states=dict(Counter(x["status"] for x in rows))
    return {"pilot":"ICT4-EURUSD-01","checkpoint":"2026-12-17/7c470c5","criteria":23,
            "verified":states["VERIFICADO"],"by_state":states,"economic":packet["economic"],
            "coverage":packet["data_coverage"],"entry_authorized":False,"opens_holdout":False}


def sensibilidad_existente():
    """Devuelve el rango experimental por hipótesis de reloj, nunca las filas ni los precios."""
    d=json.loads(_sealed(PRIVATE,*SENSITIVITY))
    if (d["scope"]!="EXPLORATORIO_NO_CERTIFICADO" or d["entry_authorized"] is not False
            or d["allow_release"] is not False or d["opened_holdout"] is not False
            or len(d["scenarios"])!=24 or d["case_count"]!=1):
        raise ValueError("Ensayo fuera de alcance.")
    scenarios={}
    for clock in (2,3):
        rows=[r for r in d["scenarios"] if r["offset_hypothesis"]==clock]
        values=[Fraction(r["net_r"]) for r in rows if r["status"]=="RESUELTO" and r["net_r"] is not None]
        if len(rows)!=12 or len(values)!=12:
            raise ValueError("La cuadrícula ya no concilia.")
        scenarios[str(clock)]={"tested":len(rows),"min_r":str(min(values)),"max_r":str(max(values))}
    return {"scope":d["scope"],"underlying_cases":1,"scenario_count":24,
            "broker_clock_hypothesis":scenarios,"entry_authorized":False}


@lru_cache(maxsize=1)
def comparar_metricas_sinteticas():
    """Compara Backtester MCP y el auditor ICT4 con cinco resultados inventados."""
    import numpy as np

    raw=_sealed(VENDOR,"backtester_metrics_0_2_0.py",METRICS_SHA)
    # Only this exact, hash-verified upstream metrics module; no external MCP runner.
    metrics={}
    exec(compile(raw,"backtester_metrics_0_2_0.py","exec"),metrics)
    values=[Fraction(1),Fraction(1,2),Fraction(),Fraction(-1),Fraction(-1,2)]
    start,end=date(2030,1,1),date(2031,1,1)
    coverage={start+timedelta(days=i):"INTEGRO" for i in range((end-start).days)
              if (start+timedelta(days=i)).weekday()<5}
    rows=[{"id":f"fixture-{i}","case":"CONFIRMADO","attempt":"RESUELTO","ny_day":day,"reason":"SINTETICO",
           "net_r":value,"cost":Fraction()} for i,(day,value) in enumerate(zip(coverage,values))]
    our=evaluate_synthetic(cases=rows,start=start,end=end,day_coverage=coverage,lane=SYNTHETIC)
    array=np.array([float(v) for v in values])
    cross={"win_rate_excluding_zero":float(metrics["win_rate"](array)),
           "profit_factor":float(metrics["profit_factor"](array))}
    if not (isclose(cross["win_rate_excluding_zero"],.5) and isclose(cross["profit_factor"],1.0)
            and our["win_share"]==Fraction(2,5)):
        raise ValueError("Desacuerdo no explicado en el control sintético.")
    return {"scope":"SYNTHETIC_METRIC_COMPARISON_ONLY","cases":5,
            "ict4_win_rate_all_resolved":float(our["win_share"]),"external":cross,
            "difference":"ICT incluye el cierre en cero en el denominador; Backtester lo excluye.",
            "engine_replaced":False,"entry_authorized":False}


def main():
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations
    comparar_metricas_sinteticas()  # Verify and prewarm the fixed computation before accepting tools.
    server=FastMCP("ICT4 Backtest de laboratorio")
    read_only=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)
    for fn in (estado_piloto,sensibilidad_existente,comparar_metricas_sinteticas):
        server.tool(annotations=read_only)(fn)
    server.run(transport="stdio")


if __name__=="__main__":
    main()
