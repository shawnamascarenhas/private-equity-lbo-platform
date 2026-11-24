from __future__ import annotations

import unittest
from pathlib import Path

from lbo_model.inputs import load_model_inputs
from lbo_model.operating_model import build_operating_forecast


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class OperatingModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)
        cls.forecast = build_operating_forecast(cls.inputs)

    def test_forecast_has_five_periods(self) -> None:
        self.assertEqual([period.year for period in self.forecast.periods], [2027, 2028, 2029, 2030, 2031])

    def test_first_year_base_case(self) -> None:
        first = self.forecast.periods[0]
        self.assertAlmostEqual(first.revenue, 582.12, places=6)
        self.assertAlmostEqual(first.ebitda, 96.0498, places=6)
        self.assertAlmostEqual(first.depreciation_and_amortization, 17.4636, places=6)
        self.assertAlmostEqual(first.ebit, 78.5862, places=6)
        self.assertAlmostEqual(first.cash_taxes_before_interest, 19.64655, places=6)
        self.assertAlmostEqual(first.capex, 24.44904, places=6)
        self.assertAlmostEqual(first.change_in_nwc, 6.3544, places=6)
        self.assertAlmostEqual(first.pre_debt_cash_flow, 45.59981, places=6)

    def test_scenarios_order_operating_performance(self) -> None:
        downside = build_operating_forecast(self.inputs, "Downside")
        base = build_operating_forecast(self.inputs, "Base")
        investment = build_operating_forecast(self.inputs, "Investment")
        self.assertLess(downside.periods[-1].revenue, base.periods[-1].revenue)
        self.assertLess(base.periods[-1].revenue, investment.periods[-1].revenue)
        self.assertLess(downside.periods[-1].ebitda, base.periods[-1].ebitda)
        self.assertLess(base.periods[-1].ebitda, investment.periods[-1].ebitda)

    def test_forecast_reconciles(self) -> None:
        for period in self.forecast.periods:
            self.assertAlmostEqual(period.ebit, period.ebitda - period.depreciation_and_amortization)
            self.assertAlmostEqual(
                period.pre_debt_cash_flow,
                period.ebitda - period.cash_taxes_before_interest - period.capex - period.change_in_nwc,
            )


if __name__ == "__main__":
    unittest.main()
