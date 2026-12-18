"""Pure lab rehearsals for the EUR/USD pilot's freeze, ledger and final audit.

No input files, no market connector and no support for opening a blind sample.
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from fractions import Fraction
from random import Random
from statistics import median

SYNTHETIC = "ENSAYO_SINTETICO_NO_OOS"
SEED = 4001
REPLICATES = 10_000
ONE = timedelta(days=1)


def proposed_block(signed_day, last_seen):
    """A proposal only; create no act, reservation, clock evidence or access."""
    base = max(signed_day, last_seen)
    start = date(base.year + (base.month == 12), base.month % 12 + 1, 1)
    return start, date(start.year + 1, start.month, 1)


def boundary(birth_day, finish_day, start, end):
    if not start < end or finish_day is not None and finish_day < birth_day:
        raise ValueError("Frontera o secuencia inválida.")
    if not start <= birth_day < end:
        return "NACIMIENTO_FUERA"
    if finish_day is None:
        return "PENDIENTE"
    if finish_day >= end:
        return "RESULTADO_FUERA"
    return "DENTRO"


def partition_synthetic_boundaries(cases, *, start, end, lane):
    """Route known synthetic cases before any financial aggregation."""
    if lane != SYNTHETIC:
        raise ValueError("Synthetic fixtures only.")

    def check_utc(value):
        if not isinstance(value, datetime) or value.utcoffset() != timedelta(0):
            raise ValueError("Expected an explicit UTC instant.")

    check_utc(start)
    check_utc(end)
    if not start < end:
        raise ValueError("The block must be nonempty.")
    usable, excluded, seen = [], {}, set()
    for row in cases:
        ident = row["id"]
        if not isinstance(ident, str) or not ident or ident in seen:
            raise ValueError("Invalid or duplicate case ID.")
        seen.add(ident)
        birth, finish = row["birth_h4_utc"], row["result_available_utc"]
        check_utc(birth)
        if finish is not None:
            check_utc(finish)
        state = boundary(birth, finish, start, end)
        if state == "DENTRO":
            usable.append({k: v for k, v in row.items()
                           if k not in {"birth_h4_utc", "result_available_utc"}})
        else:
            # Neither pending nor boundary cases may carry outcome/fee into the ledger.
            excluded[ident] = state
    return usable, excluded


def percentile(sorted_values, p):
    idx = (len(sorted_values) - 1) * p
    k = idx.numerator // idx.denominator
    residue = idx - k
    return sorted_values[k] if not residue else sorted_values[k] + residue * (sorted_values[k+1]-sorted_values[k])


def weekly_interval(weeks):
    """One tuple (net R sum, count) per calendar week; keep empty weeks."""
    if not weeks or any(not isinstance(s, Fraction) or type(n) is not int or n<0 or (n==0 and s)
                        for s,n in weeks):
        raise ValueError("Serie semanal inválida.")
    gen, means = Random(SEED), []
    for _ in range(REPLICATES):
        sampled = [weeks[gen.randrange(len(weeks))] for _ in weeks]
        n = sum(v[1] for v in sampled)
        if n==0:
            return None
        means.append(sum(v[0] for v in sampled)/n)
    means.sort()
    return percentile(means,Fraction(1,40)), percentile(means,Fraction(39,40))


TERMINAL = {"CONFIRMADO","INVALIDADO","SIN_EVIDENCIA","PENDIENTE"}
REJECTED = {"FUERA_VENTANA","NO_SELECCIONADO"}
SELECTED = {"SIN_ENTRADA_JUSTIFICADA","ENTRADA_INCIERTA","RESUELTO","SALIDA_INDETERMINADA"}


def evaluate_synthetic(*, cases, start, end, day_coverage, lane):
    if lane != SYNTHETIC:
        raise ValueError("Esta ruta no autoriza abrir la muestra inédita.")
    if start.day!=1 or end!=date(start.year+1,start.month,1):
        raise ValueError("Se requieren doce meses naturales completos.")
    days = [start+i*ONE for i in range((end-start).days)]
    expected = {d for d in days if d.weekday()<5}
    if set(day_coverage)!=expected or set(day_coverage.values())-{"INTEGRO","AFECTADO"}:
        raise ValueError("Cada día laborable del ensayo requiere estado explícito.")
    counts, selections = Counter(), Counter()
    seen, attempted = set(), set()
    resolved, reasons = [], Counter()
    for c in cases:
        ident, state, passed = c["id"],c["case"],c.get("attempt")
        day = c.get("ny_day")
        if not ident or ident in seen or state not in TERMINAL or day not in expected:
            raise ValueError("Caso duplicado, fuera del bloque o inválido.")
        seen.add(ident)
        counts[state]+=1
        if state=="CONFIRMADO":
            if passed not in REJECTED|SELECTED:
                raise ValueError("Falta el destino del caso confirmado.")
            selections[passed]+=1
            if passed in SELECTED:
                if day in attempted:
                    raise ValueError("El plan permite un solo intento por día.")
                attempted.add(day)
        elif passed is not None:
            raise ValueError("Solo se intenta un caso confirmado.")
        if passed=="RESUELTO":
            net, cost = c.get("net_r"), c.get("cost")
            if not isinstance(net,Fraction) or not isinstance(cost,Fraction) or cost<0:
                raise ValueError("R neto y costo exactos requeridos; no restar comisión otra vez.")
            resolved.append((day,ident,net,cost))
        elif c.get("net_r") is not None or c.get("cost") is not None:
            raise ValueError("No se imputan resultados o costes de un caso no resuelto.")
        if not isinstance(c.get("reason"),str) or not c["reason"].strip():
            raise ValueError("Falta motivo auditable.")
        reasons[c["reason"]]+=1

    resolved.sort()
    months = {d.isoformat()[:7]:0 for d in days}
    weekly=defaultdict(lambda:(Fraction(),0), {d-timedelta(days=d.weekday()):(Fraction(),0) for d in days})
    peak, curve, drawdown = Fraction(), Fraction(), Fraction()
    for day, _, net, _ in resolved:
        months[day.isoformat()[:7]]+=1
        monday=day-timedelta(days=day.weekday())
        s,n=weekly[monday]
        weekly[monday]=(s+net,n+1)
        curve+=net
        peak=max(peak,curve)
        drawdown=max(drawdown,peak-curve)
    problems=[]
    if "AFECTADO" in day_coverage.values():
        problems.append("COBERTURA_RELEVANTE_INCOMPLETA")
    if counts["SIN_EVIDENCIA"] or counts["PENDIENTE"] or selections["ENTRADA_INCIERTA"] or selections["SALIDA_INDETERMINADA"]:
        problems.append("INCERTIDUMBRE_RELEVANTE")
    n=len(resolved)
    if n<30 or sum(v>0 for v in months.values())<6:
        problems.append("MUESTRA_INSUFICIENTE")
    # Synthetic inputs explicitly enumerate full blocks; dates outside the 12 months
    # do not insert prices or trades into the edge week buckets.
    interval=None if problems else weekly_interval([weekly[w] for w in sorted(weekly)])
    if interval is None and not problems:
        problems.append("REPLICA_VACIA")
    if interval is not None and interval[0]<=0<=interval[1]:
        problems.append("EL_INTERVALO_INCLUYE_CERO")
    values=[x[2] for x in resolved]
    return {"scope":SYNTHETIC,"opens_holdout":False,"entry_authorized":False,
            "evidence_economic":False,"verdict_training":(
                "INCONCLUSO" if problems else "DESFAVORABLE" if interval[1]<0 else "FAVORABLE_PRELIMINAR"),
            "blockers":problems,"counts":{"nacidos":len(seen),**dict(counts)},
            "attempts":{"seleccionados":len(attempted),
                        "entradas_conocidas":selections["RESUELTO"]+selections["SALIDA_INDETERMINADA"],
                        **dict(selections)},
            "days":{"expected":len(expected),**dict(Counter(day_coverage.values()))},
            "month_count":months,"weekly":{d.isoformat():weekly[d] for d in sorted(weekly)},
            "n":n,"net_sum":curve,"mean":curve/n if n else None,"median":median(values) if n else None,
            "win_share":Fraction(sum(v>0 for v in values),n) if n else None,"max_drawdown":drawdown,
            "total_cost":sum((x[3] for x in resolved),Fraction()),"reasons":dict(reasons),
            "interval":interval,"seed":SEED,"replicates":REPLICATES}


def demo_receipt():
    """Recorded demonstration on invented outcomes, not a backtest."""
    from hashlib import sha256
    from pathlib import Path
    import json

    start,end=date(2030,1,1),date(2031,1,1)
    all_days=[start+i*ONE for i in range((end-start).days)]
    days={d:"INTEGRO" for d in all_days if d.weekday()<5}
    mondays=[d for d in all_days if d.weekday()==0]
    results={}
    for k,n in (("positivo",1),("negativo",-1),("cero",0)):
        cases=[{"id":f"fixture-{i}","ny_day":day,"case":"CONFIRMADO","attempt":"RESUELTO",
                "net_r":Fraction(n),"cost":Fraction(7,100),"reason":"CIERRE_SINTETICO"}
               for i,day in enumerate(mondays)]
        result=evaluate_synthetic(cases=cases,start=start,end=end,day_coverage=days,lane=SYNTHETIC)
        if evaluate_synthetic(cases=list(reversed(cases)),start=start,end=end,
                              day_coverage=days,lane=SYNTHETIC)!=result:
            raise ValueError("La reconciliación sintética cambió de una corrida a otra.")
        results[k]=result
    packet={"schema":"ict4.piloto.auditoria.ensayo/1","opens_holdout":False,
            "entry_authorized":False,"fixture_months":12,"results":results}
    raw=(json.dumps(packet,sort_keys=True,default=str,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    digest=sha256(raw).hexdigest()
    root=Path(__file__).resolve().parents[3]
    output=root/"10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Direccion"
    output.mkdir(parents=True,exist_ok=True)
    path=output/f"ensayo-auditoria-{digest[:12]}.json"
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(raw)
    if path.read_bytes()!=raw:
        raise ValueError("Recibo de auditoría inconsistente.")
    print(json.dumps({"file":path.name,"sha256":digest,
                      "results":{k:{f:r[f] for f in ("n","verdict_training")} for k,r in results.items()}}))


if __name__ == "__main__":
    demo_receipt()
