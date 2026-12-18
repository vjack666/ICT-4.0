import sys
import unittest
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from auditoria_piloto_sintetica import evaluate_synthetic, boundary, proposed_block, weekly_interval, partition_synthetic_boundaries, SYNTHETIC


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

    def test_h4_birth_and_available_result_gate_the_ledger_at_exact_utc_edges(self):
        start = datetime(2030, 1, 1, tzinfo=timezone.utc)
        end = datetime(2031, 1, 1, tzinfo=timezone.utc)
        step = timedelta(microseconds=1)
        row = self.fixture(2)[0]
        cases = [
            dict(row, id="before", birth_h4_utc=start-step, result_available_utc=start),
            dict(row, id="inside", birth_h4_utc=start, result_available_utc=end-step),
            dict(row, id="exact_end", birth_h4_utc=start, result_available_utc=end),
            dict(row, id="late", birth_h4_utc=start, result_available_utc=end+step),
            dict(row, id="new_block", birth_h4_utc=end, result_available_utc=end+step),
            dict(row, id="pending", birth_h4_utc=start, result_available_utc=None),
        ]
        cases[1]["ny_day"] = (end-step).date()
        # Preserve the report's NY-day semantics: the fixture's UTC end is 19:00 NY.
        ledger, excluded = partition_synthetic_boundaries(cases, start=start, end=end, lane=SYNTHETIC)
        self.assertEqual(excluded, {"before":"NACIMIENTO_FUERA", "exact_end":"RESULTADO_FUERA",
                                   "late":"RESULTADO_FUERA", "new_block":"NACIMIENTO_FUERA",
                                   "pending":"PENDIENTE"})
        self.assertEqual([r["id"] for r in ledger], ["inside"])
        report = self.run_report(ledger)
        self.assertEqual((report["n"], report["net_sum"], report["total_cost"]), (1, 2, Fraction(7,100)))
        for r in cases:
            if r["id"] != "inside":
                r.update(net_r=Fraction(9999), cost=Fraction(9999))
        clean, recheck = partition_synthetic_boundaries(cases[::-1], start=start, end=end, lane=SYNTHETIC)
        self.assertEqual((clean, recheck), (ledger, excluded))
        self.assertEqual(self.run_report(clean), report)

    def test_boundary_gate_rejects_naive_reversed_duplicate_and_reserved_inputs(self):
        start = datetime(2030, 1, 1, tzinfo=timezone.utc)
        end = datetime(2031, 1, 1, tzinfo=timezone.utc)
        row = {"id":"a", "birth_h4_utc":start, "result_available_utc":None}
        for rows, lane in (([row], "OOS_REAL"), ([row,row], SYNTHETIC),
                           ([dict(row, birth_h4_utc=start.replace(tzinfo=None))], SYNTHETIC),
                           ([dict(row, result_available_utc=start-timedelta(seconds=1))], SYNTHETIC)):
            with self.subTest(rows=rows, lane=lane), self.assertRaises(ValueError):
                partition_synthetic_boundaries(rows, start=start, end=end, lane=lane)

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
