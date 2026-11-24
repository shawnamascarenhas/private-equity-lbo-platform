from __future__ import annotations

import math
import unittest
from pathlib import Path

from lbo_model.debt_schedule import build_debt_schedule
from lbo_model.inputs import SCENARIOS, load_model_inputs
from lbo_model.returns import calculate_investment_returns
from lbo_model.sensitivity import build_entry_exit_sensitivity


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class EndToEndModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)
        cls.results = {
            scenario: calculate_investment_returns(cls.inputs, scenario=scenario)
            for scenario in SCENARIOS
        }

    def test_every_scenario_produces_finite_returns(self) -> None:
        for result in self.results.values():
            self.assertTrue(math.isfinite(result.irr))
            self.assertTrue(math.isfinite(result.moic))
            self.assertGreater(result.sponsor_exit_proceeds, 0)

    def test_all_scenario_debt_schedules_preserve_cash(self) -> None:
        for scenario in SCENARIOS:
            schedule = build_debt_schedule(self.inputs, scenario=scenario)
            for period in schedule.periods:
                self.assertGreaterEqual(period.closing_cash, self.inputs.debt.minimum_cash)
                self.assertGreaterEqual(period.closing_total_debt, 0)

    def test_underwriting_hurdles(self) -> None:
        self.assertGreaterEqual(self.results["Base"].irr, 0.20)
        self.assertGreaterEqual(self.results["Base"].moic, 2.50)
        self.assertGreaterEqual(self.results["Downside"].moic, 1.0)

    def test_sensitivity_centers_match_base_case(self) -> None:
        irr_table = build_entry_exit_sensitivity(self.inputs, metric="irr")
        moic_table = build_entry_exit_sensitivity(self.inputs, metric="moic")
        self.assertAlmostEqual(irr_table.values[2][2], self.results["Base"].irr)
        self.assertAlmostEqual(moic_table.values[2][2], self.results["Base"].moic)


if __name__ == "__main__":
    unittest.main()
