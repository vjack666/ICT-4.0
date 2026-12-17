from copy import deepcopy
import unittest

from contrato_velas import FRAMES
from bos_observacion import latest_choch


def record(name, cutoff, *, symbol="EURUSD"):
    return {"capture_id":name,"cutoff_utc_epoch":cutoff,"provider":"MetaTrader5","broker":"ForexClub",
            "server":"demo","account_mode":"DEMO","symbol":symbol,
            "row_sha256":{f: name+"-"+f for f in FRAMES},
            "frames":{f:{"excluded_head_broker_epoch":cutoff} for f in FRAMES}}


def reading(by_frame):
    return {"frames": {f:{"choch":[{"break_closed_by_broker_epoch":by_frame[f]}] if f in by_frame else []} for f in FRAMES}}


class LastChoch(unittest.TestCase):
    def test_retains_previous_and_replaces_each_frame_independently(self):
        now = record("now",100)
        earlier = record("earlier",80)
        newer = record("newer",95)
        reports = {"earlier":reading({"H4":75,"M15":79}), "newer":reading({"M15":91,"D1":81})}
        result = latest_choch(now,reading({"H4":96}),[newer,earlier],lambda c:reports[c["capture_id"]])
        self.assertEqual({f:v["capture_id"] if v else None for f,v in result.items()},
                         {"H4":"now","M15":"newer","D1":"newer","H1":None})
        self.assertEqual(result["M15"]["row_sha256"],"newer-M15")
        retained = latest_choch(now,reading({}),[earlier],lambda _:reports["earlier"])
        self.assertEqual(retained["H4"]["event"]["break_closed_by_broker_epoch"],75)

    def test_ignores_future_foreign_and_unverifiable(self):
        now = record("now",100)
        invalid = record("invalid",80)
        def analyze(data):
            self.assertEqual(data["capture_id"],"invalid")
            raise ValueError("Invalid seal")
        other_feed = deepcopy(record("other",90))
        other_feed["server"]="other"
        result = latest_choch(now,reading({}),[
            record("future",105),record("another_pair",80,symbol="GBPUSD"),other_feed,invalid
        ],analyze)
        self.assertEqual(result,{f:None for f in FRAMES})
