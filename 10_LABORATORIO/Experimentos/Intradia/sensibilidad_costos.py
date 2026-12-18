"""Fixed-grid cost sensitivity of the existing sealed EUR/USD development case."""
from fractions import Fraction
from hashlib import sha256
from replay_exploratorio import (LAB, OFFSETS, CHAIN, RAW_RECEIPT, TAPE_HASH, as_hypothesis,
    candidate_signal, receive_exploratory_inputs, sealed_bytes)
from cadena_piloto import canonical, private_immutable
from ejecucion_sintetica import Quote, _solve_quote_path, SLIP
import json

COSTS = (0, 4, 7, 14)
SLIPPAGE = (0, 1, 3)  # 0, 0.1, 0.3 pip adverse per eligible fill
OBSERVED_FEE = "9706ad653a22"


def grid(development, tape):
    rows=[]
    for offset in OFFSETS:
        signal, count=candidate_signal(development,offset)
        quotes=tuple(Quote(as_hypothesis(ms,offset),seq,bid,ask) for seq,ms,bid,ask in tape)
        end=quotes[-1].at
        for fee in COSTS:
            for slip in SLIPPAGE:
                result=_solve_quote_path(signal, quotes, covered_through=end,
                                         commission=Fraction(fee), slippage=slip)
                rows.append({"offset_hypothesis":offset,"case":signal.case_id,
                             "same_day_candidates":count,"commission_usd_per_round_turn_lot":fee,
                             "adverse_slippage_in_0_00001_units":slip,
                             "baseline": fee==7 and slip==SLIP,
                             "status":result.status,"reason":result.reason,
                             "net_r":str(result.net_r) if result.net_r is not None else None})
    return rows


def main():
    dev,tape=receive_exploratory_inputs()
    fee_path=LAB/"Direccion"/f"tarifa-observada-{OBSERVED_FEE}.json"
    fee_bytes=fee_path.read_bytes()
    fee_hash=sha256(fee_bytes).hexdigest()
    fees=json.loads(fee_bytes)
    if (not fee_hash.startswith(OBSERVED_FEE) or fees["proves_tariff_for_october_09"] is not False
            or fees["rate_usd_per_standard_lot_round_trip"]!={"4.00":96}):
        raise ValueError("No mezclar ventanas ni convertir observación en tarifa histórica.")
    rows=grid(dev,tape)
    baseline={row["offset_hypothesis"]:row["net_r"] for row in rows if row["baseline"]}
    if len(rows)!=24 or len({r["case"] for r in rows})!=1 or baseline!={2:"-114/523",3:"-95/523"}:
        raise ValueError("La receta base debe repetir exactamente; no cambiar el piloto en sensibilidad.")
    packet={"schema":"ict4.piloto.sensibilidad/1","scope":"EXPLORATORIO_NO_CERTIFICADO","symbol":"EURUSD",
            "entry_authorized":False,"allow_release":False,"opened_holdout":False,"optimized":False,
            "case_count":1,"tick_count":len(tape),"baseline_unchanged":True,
            "cost_observation_historical_applicability":False,"input_digests":{
                "replay":CHAIN,"diagnostic":RAW_RECEIPT,"tape":TAPE_HASH,"fees":fee_hash},"scenarios":rows}
    raw=canonical(packet)+b"\n"; digest=sha256(raw).hexdigest()
    dest=LAB/"Fase2_Exploratoria"/f"sensibilidad-{digest[:12]}.json"
    private_immutable(dest,raw)
    print(json.dumps({"receipt":dest.name,"scenarios":len(rows),"baseline":baseline,
        "resolved":sum(r["status"]=="RESUELTO" for r in rows),"sign": {
            offset:sorted(Fraction(r["net_r"]) for r in rows if r["offset_hypothesis"]==offset
                              and r["net_r"] is not None)[0].__str__() for offset in OFFSETS},
        "ranges":{offset:[str(min(values)),str(max(values))]
                    for offset in OFFSETS if (values:=[Fraction(r["net_r"]) for r in rows
                          if r["offset_hypothesis"]==offset and r["net_r"] is not None])}}))


if __name__=="__main__":
    main()
