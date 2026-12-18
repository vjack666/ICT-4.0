import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = ROOT / "10_LABORATORIO/Experimentos/Fase8"
sys.path.insert(0, str(EXPERIMENT))
from expectativas import advance, briefing, canonical, initial


def evt(frame, t, kind, oid=None, parent=None, **payload):
    step = {"D1":86400, "H4":14400, "H1":3600, "M15":900}[frame]
    return {"symbol":"EURUSD", "frame":frame, "available_at":t, "source_open":t-step,
            "origin_time":t-step, "kind":kind, "object_id":oid, "parent_id":parent, "payload":payload}


def candle(frame, t, close, low, high):
    e=evt(frame,t,"CANDLE",close=close)
    return e, {"open_broker_epoch":e["source_open"],"closed_by_broker_epoch":t,
               "close":close,"low":low,"high":high}


def birth(t, tag="a", lo=100, hi=102):
    return [evt("H4",t,"STRUCTURE","bos"+tag,type="BOS",direction="UP",level=103),
            evt("H4",t,"OBJECT_CREATED","zone"+tag,type="FVG",direction="UP",low=lo,high=hi),
            evt("H4",t,"SCENARIO","scenario"+tag,"bos"+tag,state="ZONA",zone_id="zone"+tag,direction="UP")]


class Fase8(unittest.TestCase):
    def test_controlled_case_uses_only_closes_and_keeps_ids(self):
        s=initial("EURUSD")
        t=14400
        h1,b=candle("H1",t,103,101,104)
        opened=advance(s,birth(t)+[h1],{"H1":b})["changes"]
        ids=[(x["case_id"],x["zone_id"]) for x in opened]
        self.assertEqual([x["state"] for x in opened],["EN_ESPERA"])
        self.assertIsNone(next(iter(s["pending"].values()))["touch"])
        t+=3600
        h1,b=candle("H1",t,103,101,104)
        m15,m=candle("M15",t,103,101,104)
        bos=evt("M15",t,"STRUCTURE","fast",type="BOS",direction="UP",level=102)
        touched=advance(s,[h1,m15,bos],{"H1":b,"M15":m})["changes"]
        self.assertEqual([x["state"] for x in touched],["TOCADO_H1"])
        restored=json.loads(canonical(s))
        t+=900
        m15,m=candle("M15",t,104,103,105)
        bos=evt("M15",t,"STRUCTURE","late",type="BOS",direction="UP",level=103)
        got=advance(s,[m15,bos],{"M15":m})
        self.assertEqual(got,advance(restored,[m15,bos],{"M15":m}))
        self.assertEqual([x["state"] for x in got["changes"]],["CONFIRMADO"])
        self.assertEqual([(x["case_id"],x["zone_id"]) for x in touched+got["changes"]],ids*2)
        self.assertEqual(canonical(briefing(s)),canonical(briefing(restored)))

    def test_m15_ending_when_h4_is_born_cannot_resolve_it(self):
        state=initial("EURUSD")
        t=14400
        m15,bar=candle("M15",t,99,98,103)
        bos=evt("M15",t,"STRUCTURE","same",type="BOS",direction="UP",level=98)
        step=advance(state,birth(t)+[m15,bos],{"M15":bar})
        self.assertEqual([x["state"] for x in step["changes"]],["EN_ESPERA"])
        self.assertIsNone(next(iter(state["pending"].values()))["touch"])

    def test_gap_and_competitor_are_independent(self):
        s=initial("EURUSD")
        advance(s,birth(14400)+birth(14400,"b",101,103),{})
        self.assertEqual(len(s["pending"]),2)
        gap=evt("M15",28800,"GAP",next_open=27900,previous_close=14400)
        changes=advance(s,[gap]+birth(28800,"c"),{})["changes"]
        self.assertEqual({e["zone_id"]:e["state"] for e in changes},
                         {"zonea":"SIN_EVIDENCIA","zoneb":"SIN_EVIDENCIA","zonec":"EN_ESPERA"})
        m,b=candle("M15",29700,99,98,101)
        self.assertEqual(advance(s,[m],{"M15":b})["changes"][0]["state"],"INVALIDADO")

    def test_unchanged_close_and_future_data_rejected(self):
        s=initial("EURUSD")
        c,b=candle("M15",900,3,2,4)
        self.assertEqual(advance(s,[c],{"M15":b}),{"cut":900,"m15":True,"changes":[]})
        c,b=candle("M15",1800,3,2,4)
        with self.assertRaisesRegex(ValueError,"future"):
            advance(s,[c,evt("D1",99999,"GAP",next_open=10)],{"M15":b})


if __name__ == "__main__":
    unittest.main()
