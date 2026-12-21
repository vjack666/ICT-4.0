import copy
import sys
import tempfile
import unittest
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from sesiones_civiles import TZDATA_VERSION
from clasificar_bordes_desarrollo import shape
from protocolo_prospectivo import Identity, intake, SCOPES
from ejecucion_sintetica import _solve_quote_path, Quote, Signal, simulate
from auditar_comision_demo import summarize


def _tzdata_disponible():
    """True only when the pinned lab timezone data is installed."""
    try:
        return version("tzdata") == TZDATA_VERSION
    except PackageNotFoundError:
        return False


class FactoryAlternatives(unittest.TestCase):
    def test_gap_geometry_half_open_and_not_a_session_claim(self):
        def raw(s):
            return int((datetime.fromisoformat(s)-datetime(1970,1,1)).total_seconds())
        self.assertEqual(shape(raw("2026-11-06T23:45"),raw("2026-11-07T00:00")),"INTRADIA_EN_RELOJ_ORIGINAL")
        self.assertEqual(shape(raw("2026-11-06T23:45"),raw("2026-11-08T23:00")),"INCLUYE_SABADO_EN_RELOJ_ORIGINAL")
        self.assertEqual(shape(raw("2026-11-04T23:45"),raw("2026-11-05T00:15")),"CRUZA_DIA_SIN_SABADO")

    @unittest.skipUnless(_tzdata_disponible(), "Use isolated requirements-lab.txt (tzdata==2026.6).")
    def test_spread_remains_in_both_prices_and_stress_cannot_change_the_baseline(self):
        # March 10 2026, 09:15 New York; use a synthetic UTC time.
        from datetime import timezone
        def at(h,m,s=0):
            return datetime(2026,3,10,h,m,s,tzinfo=timezone.utc)
        case=Signal("fixture",1,at(13,0),at(13,15),109910,110040)
        tape=[Quote(at(13,15,1),0,109997,109999),Quote(at(20,0,1),1,110020,110022)]
        baseline=simulate(case,tape,covered_through=at(20,1),commission=Fraction(7),lane="SYNTHETIC_LAB_ONLY")
        stress=_solve_quote_path(case,tape,covered_through=at(20,1),commission=Fraction(14),slippage=3)
        self.assertEqual((baseline.entry,baseline.exit),(110000,110019))
        self.assertEqual(baseline.net_r,Fraction(12,100))
        self.assertEqual(stress.net_r,Fraction(1,102))
        self.assertLess(stress.net_r,baseline.net_r)
        self.assertEqual(baseline,simulate(case,tape,covered_through=at(20,1),commission=Fraction(7),lane="SYNTHETIC_LAB_ONLY"))
        with self.assertRaises(ValueError):
            _solve_quote_path(case,tape,covered_through=at(20,1),commission=Fraction(7),slippage=-1)


class ProspectiveProtocol(unittest.TestCase):
    def evidence(self,folder):
        identity=dict(provider="MT5",server="demo-test",mode="DEMO",symbol="EURUSD",pseudonym="synthetic-feed")
        start,end=80_000_000,90_000_000
        evidence=[]
        for kind in sorted(SCOPES):
            raw=kind.encode()
            (folder/f"{kind}.txt").write_bytes(raw)
            evidence.append(dict(kind=kind,identity=identity,file=f"{kind}.txt",sha256=sha256(raw).hexdigest(),
                   raw_begin_ms=start,raw_end_ms=end,source="synthetic receipt",recorded_utc_ms=start-7200000))
        anchors=[dict(point=k,event_id=k,raw_ms=t,utc_ms=t-7200000,uncertainty_ms=10,
                      broker_source="test terminal",utc_source="independent test witness")
                  for k,t in (("PRE_OPEN",start),("AT_CLOSE",end-1),("POST_BREAK",end+1))]
        return Identity(**identity),dict(identity=identity,purpose="DEVELOPMENT_COLLECTION_ONLY",
                    raw_begin_ms=start,raw_end_ms=end,frames=["D1","H4","H1","M15"],
                    holdout=False,entry_authorized=False,evidence=evidence,paired_clock_events=anchors)

    def test_accepts_structure_only_not_historic_utc_or_calendar(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); ident, doc=self.evidence(p)
            checked=intake(doc,p,ident)
            self.assertEqual(checked["observed_offset_candidate_hours"],2)
            self.assertTrue(checked["review_required"])
            self.assertFalse(checked["historical_utc_verified"])
            self.assertFalse(checked["calendar_certified"])
            (p/"CLOCK.txt").write_text("tampered")
            with self.assertRaisesRegex(ValueError,"cambió"):
                intake(doc,p,ident)

    def test_refuses_holdout_mixed_offsets_and_self_confirmation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); ident,doc=self.evidence(p)
            with self.assertRaises(ValueError):
                intake({**doc,"holdout":True},p,ident)
            copy_doc=copy.deepcopy(doc)
            copy_doc["paired_clock_events"][0]["utc_ms"]-=3600000
            with self.assertRaisesRegex(ValueError,"cambio de reloj"):
                intake(copy_doc,p,ident)
            doc["paired_clock_events"][0]["utc_source"]=doc["paired_clock_events"][0]["broker_source"]
            with self.assertRaisesRegex(ValueError,"independientes"):
                intake(doc,p,ident)


class ObservedFeesTest(unittest.TestCase):
    def test_separate_fee_plus_commission_normalized_and_no_hidden_third_deal(self):
        from types import SimpleNamespace
        class History:
            DEAL_ENTRY_IN,DEAL_ENTRY_OUT,DEAL_TYPE_BUY,DEAL_TYPE_SELL=0,1,0,1
            def history_deals_get(self,*,position):
                return self.values.get(position)
        def leg(position,ticket,entry,sec,comm,fee):
            return SimpleNamespace(symbol="EURUSD", position_id=position,ticket=ticket,entry=entry,
                       time=sec,time_msc=sec*1000,type=entry,volume=.5,commission=comm,fee=fee)
        a,b=leg(1,1,0,100,-.5,0),leg(1,2,1,101,-1,-.5)
        c,d=leg(2,3,0,101,-.5,0),leg(2,4,1,102,-1,-.5)
        mt=History(); mt.values={1:[a,b],2:[c,d,leg(2,5,1,103,0,0)]}
        got=summarize(mt,[a,b,c,d],99,110,"USD")
        self.assertEqual(got["rate_usd_per_standard_lot_round_trip"],{"4.00":1})
        self.assertEqual(got["omissions"]["FULL_POSITION_MISMATCH"],1)
        self.assertFalse(got["proves_tariff_for_october_09"])
        with self.assertRaises(ValueError):
            summarize(mt,[a,b],99,110,"EUR")
