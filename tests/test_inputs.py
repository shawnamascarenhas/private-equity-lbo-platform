from __future__ import annotations

import unittest
from pathlib import Path

from lbo_model.inputs import load_model_inputs


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class InputLoaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)

    def test_control_values_load(self) -> None:
        self.assertEqual(self.inputs.selected_scenario, "Base")
        self.assertEqual(self.inputs.entry_date.isoformat(), "2026-03-31")
        self.assertEqual(self.inputs.exit_date.isoformat(), "2031-03-31")

    def test_ltm_financials_load(self) -> None:
        self.assertAlmostEqual(self.inputs.ltm.revenue, 529.2)
        self.assertAlmostEqual(self.inputs.ltm.ebitda, 84.7)
        self.assertAlmostEqual(self.inputs.ltm.net_working_capital, 63.5)

    def test_debt_allocation_reconciles(self) -> None:
        allocated_leverage = sum(tranche.entry_leverage for tranche in self.inputs.debt.tranches)
        self.assertAlmostEqual(allocated_leverage, self.inputs.transaction.initial_leverage)

    def test_common_forecast_assumptions_load(self) -> None:
        self.assertAlmostEqual(self.inputs.da_rate, 0.03)
        self.assertAlmostEqual(self.inputs.cash_tax_rate, 0.25)


if __name__ == "__main__":
    unittest.main()
