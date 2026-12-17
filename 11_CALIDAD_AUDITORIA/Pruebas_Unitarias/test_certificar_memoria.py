from pathlib import Path
import unittest,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from certificar_memoria import aggregation,audit_frame,evidence_gap


def row(t,end,o=100,h=103,l=98,c=101):
    return dict(open_broker_epoch=t,closed_by_broker_epoch=end,open=o,high=h,low=l,close=c)


class Integrity(unittest.TestCase):
    def test_no_preceding_bar_approval_for_delayed_boundary(self):
        rows=[row(0,900),row(900,2700),row(2700,3600)]
        c={"symbol":"EURUSD","server":"x","provider":"MT5","account_mode":"DEMO","broker":"Demo",
           "frames":{"M15":{"rows":rows}},"row_sha256":{"M15":"sealed"}}
        x=audit_frame(c,"M15",[{(900,2700)},{(900,2700)}])
        self.assertEqual(x["accepted_internal_only"],2)
        self.assertEqual(x["quarantined"],1)
        self.assertEqual(x["gaps"][0]["status"],"SIN_EVIDENCIA_CALENDARIO")
        self.assertEqual(x["gaps"][0]["same_boundary_in_other_pairs"],2)
        self.assertEqual([v["row_count"] for v in x["runs"]],[1,1])

    def test_aggregation_rejects_missing_children_and_price_difference(self):
        bars={i*900:row(i*900,(i+1)*900) for i in range(4)}
        self.assertEqual(aggregation(row(0,3600),bars,3600),"COINCIDE")
        self.assertEqual(aggregation(row(0,3600,h=105),bars,3600),"DIFIERE_OHLC")
        del bars[1800]
        self.assertEqual(aggregation(row(0,3600),bars,3600),"INCOMPLETO_M15")

    def test_not_cross_account_or_reused_generic_calendar(self):
        scope={"symbol":"EURUSD","frame":"M15","server":"ForexClub","account_mode":"DEMO"}
        evidence={**scope,"start_broker_epoch":900,"end_broker_epoch":1800,"status":"CIERRE_DOCUMENTADO",
                  "source_link":"https://example.com/exact","document_sha256":"a"*64}
        self.assertEqual(evidence_gap(900,1800,[evidence],scope)[0],"CIERRE_DOCUMENTADO")
        self.assertEqual(evidence_gap(900,1800,[evidence],{**scope,"server":"Other"})[0],"SIN_EVIDENCIA_CALENDARIO")
        self.assertEqual(evidence_gap(900,2700,[evidence],scope)[0],"SIN_EVIDENCIA_CALENDARIO")
