"""HSI-01 leakage tripwires using the existing ICT4 market timeline."""
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
for folder in ("04_MOTOR_TECNICO/Memoria","03_DATOS_MERCADO/Validacion"):
    sys.path.insert(0,str(ROOT/folder))
from estado_mercado import apply, empty, frame_timeline, slim

BASE=1700000000
STEP=900

def cut(n):
    return BASE+n*STEP

def timeline(n, pivots=(), events=()):
    source=[{"open_broker_epoch":cut(i),"closed_by_broker_epoch":cut(i+1)} for i in range(n)]
    bars=[{"time":cut(i),"open":10,"high":12,"low":8,"close":10} for i in range(n)]
    capture={"symbol":"EURUSD","server":"SYNTHETIC_HSI01","frames":{"M15":{"rows":source}}}
    return list(frame_timeline(capture,"M15",{"bars":bars,"events":events},pivots,[]))

def snapshot(events, end, clock="available_at"):
    s=empty()
    for event in events:
        if event[clock]<=cut(end):
            apply(s,event)
    return slim(s)

class HsiLegacyLeakage(unittest.TestCase):
    def test_pivot_from_bar_five_is_invisible_until_bar_seven(self):
        pivot={"direction":"UP","level":12,"pivot_open_broker_epoch":cut(4),
               "confirmed_closed_by_broker_epoch":cut(7)}
        future=timeline(12,[pivot])
        prefix=timeline(6)
        self.assertEqual(snapshot(future,6),snapshot(prefix,6))
        self.assertNotIn("UP",snapshot(future,6)["M15"]["last_swings"])
        self.assertIn("UP",snapshot(future,7)["M15"]["last_swings"])
        # Negative control: using origin instead of first known time leaks the pivot.
        self.assertIn("UP",snapshot(future,6,"origin_time")["M15"]["last_swings"])

    def test_bar_twelve_resolution_leaves_bar_ten_unchanged(self):
        zone={"at":4,"kind":"FVG","dir":"UP","low":9,"high":11,
              "touched":None,"half":None,"filled":None,"until":None}
        prefix=timeline(10,events=[zone])
        full=timeline(12,events=[{**zone,"until":11}])
        self.assertEqual(snapshot(prefix,10),snapshot(full,10))
        self.assertEqual(snapshot(full,11)["M15"]["objects_total"],1)
        self.assertEqual(snapshot(full,12)["M15"]["objects_total"],0)
        # Negative control: overwriting the old event (or cutting by origin) changes history.
        self.assertEqual(snapshot(full,10,"origin_time")["M15"]["objects_total"],0)
