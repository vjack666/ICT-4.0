from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
from importlib.metadata import PackageNotFoundError, version
import unittest

from test_intradia_referencias import TZDATA_VERSION
from sesiones_civiles import cierres_contexto_londres
from ejecucion_sintetica import Gap, Quote, Signal, daily_selection, simulate


def utc(h, m=0, s=0):
    # Synthetic 10 March 2026: NY at UTC-4, London at UTC+0.
    return datetime(2026,3,10,h,m,s,tzinfo=timezone.utc)


def long_case(cid="case", confirmation=None):
    return Signal(cid, 1, utc(13), confirmation or utc(13,15), 109910, 110050)


def run(s, data, cut=None, fee=Fraction(0)):
    return simulate(s, data, covered_through=cut or utc(20,1), commission=fee, lane="SYNTHETIC_LAB_ONLY")


class IntradiaEjecucion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            installed = version("tzdata")
        except PackageNotFoundError:
            installed = None
        if installed != TZDATA_VERSION:
            raise unittest.SkipTest("Use isolated requirements-lab.txt.")

    def test_london_grid_20_normal_16_mismatch_with_ending_bar(self):
        for d,n in ((date(2026,1,12),20),(date(2026,3,10),16),
                    (date(2026,7,15),20),(date(2026,10,27),16)):
            with self.subTest(d=d):
                steps=cierres_contexto_londres(d)
                self.assertEqual(len(steps),n)
                self.assertEqual(steps[-1].hour,12 if d.month in (3,7,10) else 13)
                self.assertTrue(all(b-a==timedelta(minutes=15) for a,b in zip(steps,steps[1:])))

    def test_confirmation_is_not_fill_and_ask_cannot_take_long_target(self):
        s=long_case()
        ticks=[Quote(utc(13,15),1,109998,109999), Quote(utc(13,15,1),2,109998,109999),
               Quote(utc(13,20),3,110199,110200),Quote(utc(13,21),4,110205,110206)]
        mid=run(s,ticks,utc(13,20))
        self.assertEqual((mid.status,mid.entry,mid.stop,mid.target),("PENDIENTE",110000,109900,110200))
        end=run(s,ticks,fee=Fraction(2))
        self.assertEqual((end.reason,end.exit,end.net_r),("OBJETIVO",110200,Fraction(99,50)))

    def test_inverse_short_and_spread_only_once(self):
        s=Signal("short",-1,utc(13),utc(13,15),109920,110090)
        q=[Quote(utc(13,15,1),1,110001,110004), Quote(utc(13,20),2,109799,109801),
           Quote(utc(13,21),3,109793,109797)]
        self.assertEqual(run(s,q,utc(13,20)).status,"PENDIENTE")
        x=run(s,q,fee=Fraction(2))
        self.assertEqual((x.entry,x.stop,x.target,x.net_r),(110000,110100,109800,Fraction(99,50)))

    def test_gap_stop_and_missing_horizon(self):
        s=long_case()
        entry=Quote(utc(13,15,1),1,109998,109999)
        x=run(s,[entry,Quote(utc(13,20),2,109886,109891)])
        self.assertEqual((x.reason,x.exit,x.net_r),("STOP",109885,Fraction(-115,100)))
        self.assertEqual(run(s,[entry,Gap(utc(13,20))]).status,"SALIDA_INDETERMINADA")
        self.assertEqual(run(s,[entry]).reason,"SIN_COTIZACION_PARA_CIERRE_HORARIO")
        self.assertEqual(run(s,[]).status,"ENTRADA_INCIERTA")

    def test_time_cut_overrides_target_and_simultaneous_confirmation_rejected(self):
        s=long_case()
        q=[Quote(utc(13,15,1),1,109998,109999),Quote(utc(20),2,110201,110203)]
        self.assertEqual(run(s,q).reason,"CIERRE_HORARIO")
        early=Signal("no",1,utc(13,15),utc(13,15),109910,110000)
        self.assertEqual(run(early,q).status,"SIN_ENTRADA")
        self.assertEqual(run(long_case(confirmation=utc(15)),q).status,"SIN_ENTRADA")

    def test_equal_time_without_sequence_never_takes_favorable_fill(self):
        s=long_case()
        entry=Quote(utc(13,15,1),1,109998,109999)
        t=utc(13,24)
        target,stop=Quote(t,2,110201,110202),Quote(t,2,109890,109892)
        self.assertEqual(run(s,[entry,target,stop]).status,"SALIDA_INDETERMINADA")
        ordered=Quote(t,3,109890,109892)
        self.assertEqual(run(s,[entry,target,ordered]).reason,"OBJETIVO")

    def test_first_candidate_and_terminal_prefix_stable(self):
        a,b=long_case("a"),long_case("b")
        self.assertEqual(list(daily_selection([b,a]).values()),[a])
        q=[Quote(utc(13,15,1),1,109998,109999),Quote(utc(13,20),2,110210,110213)]
        self.assertEqual(run(a,q,utc(13,20)),run(a,q+[Gap(utc(13,21))]))
        with self.assertRaisesRegex(ValueError,"not enabled"):
            simulate(a,q,covered_through=utc(13,20),commission=Fraction(0),lane="HISTORICAL")
