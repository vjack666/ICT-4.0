"""Checklist gates: civil clock, synthetic evidence and reproducibility."""
from dataclasses import asdict
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_intradia_cadena import demo_fixture, synthetic_daybook
from test_intradia_ejecucion import utc, run, long_case
from test_fase8_expectativas import advance, birth, candle, initial
from sesiones_civiles import corte_m15, cierres_contexto_londres, TZDATA_VERSION
from contexto_civil import contexto_londres, CivilBar
from ejecucion_sintetica import Signal, Quote


class Gates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            installed = version("tzdata")
        except PackageNotFoundError:
            installed = None
        if installed != TZDATA_VERSION:
            raise unittest.SkipTest("Load the pinned isolated laboratory timezone data.")

    def test_f1_02_verified_fixture_roundtrips_before_and_after_each_transition(self):
        dates = [date(2026, 1, 15), date(2026, 3, 6), date(2026, 3, 9),
                 date(2026, 3, 30), date(2026, 7, 15), date(2026, 10, 23),
                 date(2026, 10, 26), date(2026, 11, 2)]
        for d in dates:
            for s in ("LONDRES", "NUEVA_YORK"):
                with self.subTest(d=d, s=s):
                    p = corte_m15(s, d, time(8, 15))
                    self.assertEqual(p.utc.astimezone(p.market.tzinfo), p.market)
                    self.assertEqual(p.guayaquil.astimezone(timezone.utc), p.utc)
                    self.assertEqual(p.market.replace(tzinfo=None), datetime.combine(d, time(8, 15)))

    def test_f2_01_ny_boundary_and_no_entry_already_beyond_stop(self):
        incl = long_case(confirmation=utc(12))
        incl = Signal(incl.case_id, incl.direction, utc(11), incl.confirmed_at, incl.low_h1, incl.high_h1)
        before = Signal("early",1,utc(11),utc(11,45),109910,110050)
        after = Signal("late",1,utc(13),utc(15),109910,110050)
        prices = [Quote(utc(12,0,1),1,109899,109920)]
        self.assertEqual(run(incl,prices).reason,"RIESGO_NO_POSITIVO_O_STOP_YA_TOCADO")
        self.assertEqual(run(before,prices).reason,"FUERA_DE_REGLA_CAUSAL_U_HORARIA")
        self.assertEqual(run(after,prices).reason,"FUERA_DE_REGLA_CAUSAL_U_HORARIA")

    def test_f2_02_second_touch_does_not_replace_original_h1(self):
        state = initial("EURUSD")
        advance(state,birth(14400),{})
        h1, row = candle("H1",18000,103,101,105)
        advance(state,[h1],{"H1":row})
        original = next(iter(state["pending"].values()))["touch"].copy()
        h1, row = candle("H1",21600,103,98,106)
        self.assertEqual(advance(state,[h1],{"H1":row})["changes"],[])
        self.assertEqual(next(iter(state["pending"].values()))["touch"],original)

    def test_f2_02_two_possible_fills_are_retained_but_not_selected(self):
        t=utc(13,24)
        data=[Quote(utc(13,15,1),1,109998,109999),Quote(t,2,110201,110203),Quote(t,2,109890,109892)]
        end = run(long_case(),data,fee=Fraction(2))
        self.assertIsNone(end.net_r)
        self.assertEqual(end.status,"SALIDA_INDETERMINADA")
        self.assertEqual(end.possible_net_r,{"stop_first_min":Fraction(-113,100),
                                           "stop_first_max":Fraction(-113,100),
                                           "target_first":Fraction(99,50)})

    def test_f2_02_removing_d1_and_london_labels_is_not_a_filter(self):
        d=date(2026,3,10)
        closes=cierres_contexto_londres(d)
        rows=[CivilBar(x-timedelta(minutes=15),x,109800,110050) for x in closes]
        full=contexto_londres(d,rows,price=110050,civil_clock_verified=True)
        self.assertEqual(full["position"],"DENTRO")
        self.assertEqual(contexto_londres(d,rows[:-1],price=110050,civil_clock_verified=True)["state"],
                         "CONTEXTO_INCOMPLETO")
        self.assertEqual(contexto_londres(d,rows,price=110050,civil_clock_verified=False)["state"],
                         "SIN_PROCEDENCIA_UTC")
        signals,tapes=demo_fixture()
        bare=synthetic_daybook(signals,tapes)
        annotated=synthetic_daybook(signals,tapes,labels={"synthetic-a":{"D1":"CONTRARIO","LONDRES":full}})
        for row in annotated["ledger"]:
            row.pop("context",None)
        self.assertEqual(bare,annotated)

    def test_f2_03_synthetic_tape_persists_prefix_restart_and_rewind(self):
        s=long_case()
        quotes=[Quote(utc(13,15,1),1,109998,109999),Quote(utc(13,18),2,110000,110002),
                Quote(utc(13,20),3,110201,110203)]
        t=utc(13,18)
        before=run(s,quotes[:2],t)
        self.assertEqual(before,run(s,quotes,t))
        with TemporaryDirectory() as d:
            p=Path(d)/"prefix.json"
            p.write_text(json.dumps([{**asdict(q),"at":q.at.isoformat()} for q in quotes[:2]]),encoding="utf8")
            prefix=[Quote(**{**r,"at":datetime.fromisoformat(r["at"])}) for r in json.loads(p.read_text())]
        self.assertEqual(run(s,prefix,t),before)
        self.assertEqual(run(s,prefix+quotes[2:]),run(s,quotes))
        self.assertEqual(run(s,prefix+quotes[2:],t),before)
