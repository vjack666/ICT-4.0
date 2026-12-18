import sys
import unittest
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from auditoria_piloto_sintetica import evaluate_synthetic, boundary, proposed_block, weekly_interval, SYNTHETIC, partition_synthetic_boundaries


class AuditPilotRehearsal(unittest.TestCase):
    start,end=date(2030,1,1),date(2031,1,1)
    def setUp(self):
        days=[self.start+timedelta(days=i) for i in range((self.end-self.start).days)]
        self.coverage={x:"INTEGRO" for x in days if x.weekday()<5}
        self.mondays=[x for x in days if x.weekday()==0]

    def fixture(self, val):
        return [{"id":str(i),"ny_day":day,"case":"CONFIRMADO","attempt":"RESUELTO",
                 "net_r":Fraction(val),"cost":Fraction(7,100),"reason":"CIERRE_SINTETICO"}
                for i,day in enumerate(self.mondays)]

    def run_report(self, cases, lane=SYNTHETIC):
        return evaluate_synthetic(cases=cases,start=self.start,end=self.end,day_coverage=self.coverage,lane=lane)

    def test_next_month_uses_later_of_seen_and_signature_and_no_repeated_boundary(self):
        a,b=proposed_block(date(2026,12,17),date(2027,1,1))
        self.assertEqual((a,b),(date(2027,2,1),date(2028,2,1)))
        self.assertEqual(boundary(a-timedelta(days=1),a,a,b),"NACIMIENTO_FUERA")
        self.assertEqual(boundary(a,b,a,b),"RESULTADO_FUERA")
        self.assertEqual(boundary(a,b-timedelta(days=1),a,b),"DENTRO")
        self.assertEqual(boundary(a,None,a,b),"PENDIENTE")

    def test_utc_partition_routes_subday_edges_before_any_aggregation(self):
        a=datetime(2030,1,1,12,tzinfo=timezone.utc)
        b=a+timedelta(hours=1)
        tick=timedelta(microseconds=1)
        def row(id,born,end):
            return {"id":id,"birth_h4_utc":born,"result_available_utc":end,"cost":7,"net_r":2}
        sample=[row("before",a-tick,a),row("in",a,b-tick),row("outcome_at_end",a,b),
                row("pending",a,None),row("birth_at_end",b,b)]
        accepted,excluded=partition_synthetic_boundaries(sample,start=a,end=b,lane=SYNTHETIC)
        self.assertEqual(accepted,[{"id":"in","cost":7,"net_r":2}])
        self.assertEqual(excluded,{"before":"NACIMIENTO_FUERA","outcome_at_end":"RESULTADO_FUERA",
                                   "pending":"PENDIENTE","birth_at_end":"NACIMIENTO_FUERA"})

    def test_utc_partition_rejects_naive_mixed_and_non_synthetic_inputs(self):
        a=datetime(2030,1,1,12,tzinfo=timezone.utc)
        b=a+timedelta(hours=1)
        for t in (a.replace(tzinfo=None),a.astimezone(timezone(timedelta(hours=2)))):
            with self.assertRaises(ValueError):
                partition_synthetic_boundaries([{"id":"x","birth_h4_utc":t,"result_available_utc":None}],
                                               start=a,end=b,lane=SYNTHETIC)
        with self.assertRaises(ValueError):
            partition_synthetic_boundaries([],start=a,end=b,lane="OOS_REAL")

    def test_favorable_negative_and_zero_rehearsals_not_evidence(self):
        for value, expected in ((1,"FAVORABLE_PRELIMINAR"),(-1,"DESFAVORABLE"),(0,"INCONCLUSO")):
            one=self.run_report(self.fixture(value))
            self.assertEqual(one,self.run_report(list(reversed(self.fixture(value)))))
            self.assertEqual(one["verdict_training"],expected)
            self.assertEqual(one["interval"],(Fraction(value),Fraction(value)))
            self.assertFalse(one["evidence_economic"])
            self.assertEqual(one["total_cost"],Fraction(7,100)*len(self.mondays))

    def test_empty_weeks_and_uncertainty_cannot_make_a_positive(self):
        self.assertIsNone(weekly_interval([(Fraction(),0)]*8))
        x=self.fixture(1)
        self.coverage[self.mondays[-1]]="AFECTADO"
        x[0].update(attempt="SALIDA_INDETERMINADA",net_r=None,cost=None)
        r=self.run_report(x)
        self.assertEqual(r["verdict_training"],"INCONCLUSO")
        self.assertIn("COBERTURA_RELEVANTE_INCOMPLETA",r["blockers"])
        self.assertIn("INCERTIDUMBRE_RELEVANTE",r["blockers"])
        self.assertEqual(r["n"],len(self.mondays)-1)
        self.assertEqual(r["attempts"]["entradas_conocidas"],len(self.mondays))

    def test_gate_duplicate_and_unjustified_outcome(self):
        x=self.fixture(1)
        with self.assertRaises(ValueError):
            self.run_report(x,lane="OOS_REAL")
        with self.assertRaises(ValueError):
            self.run_report(x+[dict(x[0],id="duplicated day")])
        with self.assertRaises(ValueError):
            self.run_report(x+[x[0]])
        self.coverage.pop(self.mondays[-1])
        with self.assertRaises(ValueError):
            self.run_report(x)

    def test_drawdown_uses_time_order_and_keeps_empty_months(self):
        x=self.fixture(1)[:3]
        for row,value in zip(x,(2,-3,2)):
            row["net_r"]=Fraction(value)
        one=self.run_report(x)
        self.assertEqual(one["net_sum"],1)
        self.assertEqual(one["max_drawdown"],3)
        self.assertEqual(one["median"],2)
        self.assertEqual(len(one["month_count"]),12)
        self.assertEqual(one["month_count"]["2030-12"],0)
        self.assertEqual(one["verdict_training"],"INCONCLUSO")
