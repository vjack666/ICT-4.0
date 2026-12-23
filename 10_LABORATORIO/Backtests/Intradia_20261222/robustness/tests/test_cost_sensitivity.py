"""Regression test for the cost-sensitivity adjustment.

The 15k CSV is already net of its documented 7 USD/lot commission and 0.1 pip
slippage per side. The sensitivity must start from that net series and change
only the incremental cost; otherwise commission 0 would double-count the CSV
cost and produce impossible values.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROBUSTNESS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROBUSTNESS))

from robustness import net_r_for_scenario  # noqa: E402

LAB = Path(__file__).resolve().parents[4]  # 10_LABORATORIO
TRADES = LAB / "Externos" / "Skills" / "reports" / "trades_variants.csv"


class CostSensitivityRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(TRADES)

    def test_baseline_reproduces_csv_net_r(self):
        net = net_r_for_scenario(self.df, 7.0, 0.1, 0.0)
        np.testing.assert_allclose(net, self.df["pnl_R"].to_numpy(), rtol=0, atol=1e-12)

    def test_zero_commission_improves_and_fourteen_worsens(self):
        net0 = net_r_for_scenario(self.df, 0.0, 0.1, 0.0)
        net14 = net_r_for_scenario(self.df, 14.0, 0.1, 0.0)
        self.assertGreater(net0.mean(), self.df["pnl_R"].mean())
        self.assertLess(net14.mean(), self.df["pnl_R"].mean())
        # The first-order difference is the 7 USD commission, not a pip scaling bug.
        self.assertAlmostEqual(float(net0.mean() - self.df["pnl_R"].mean()), 0.094316, places=5)
        self.assertAlmostEqual(float(net14.mean() - self.df["pnl_R"].mean()), -0.094316, places=5)


if __name__ == "__main__":
    unittest.main()