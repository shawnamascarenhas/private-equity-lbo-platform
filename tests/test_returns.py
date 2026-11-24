from __future__ import annotations

import unittest
from datetime import date
from pathlib import Path

from lbo_model.inputs import SCENARIOS, load_model_inputs
from lbo_model.returns import ReturnsModelError, SponsorCashFlow, calculate_investment_returns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class InvestmentReturnsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)
        cls.result = calculate_investment_returns(cls.inputs, scenario="Base")

    def test_exit_valuation_bridge(self) -> None:
        self.assertAlmostEqual(
            self.result.exit_enterprise_value,
            self.result.exit_ebitda * self.result.exit_multiple,
        )
        self.assertAlmostEqual(
            self.result.net_exit_equity_value,
            self.result.exit_enterprise_value - self.result.exit_net_debt - self.result.selling_costs,
        )

    def test_sponsor_returns(self) -> None:
        self.assertAlmostEqual(
            self.result.moic,
            self.result.sponsor_exit_proceeds / self.result.sponsor_equity,
        )
        expected_irr = self.result.moic ** (365 / (self.result.exit_date - self.result.entry_date).days) - 1
        self.assertAlmostEqual(self.result.irr, expected_irr)
        self.assertEqual(len(self.result.sponsor_cash_flows), 2)
        self.assertEqual(self.result.sponsor_cash_flows[0].description, "Initial sponsor equity")
        self.assertEqual(self.result.sponsor_cash_flows[-1].description, "Exit proceeds")

    def test_interim_distribution_increases_returns(self) -> None:
        distribution = SponsorCashFlow(date(2028, 3, 31), 100.0, "Dividend recapitalization")
        result = calculate_investment_returns(
            self.inputs,
            scenario="Base",
            interim_sponsor_cash_flows=(distribution,),
        )
        self.assertEqual(len(result.sponsor_cash_flows), 3)
        self.assertGreater(result.moic, self.result.moic)
        self.assertGreater(result.irr, self.result.irr)

    def test_additional_equity_contribution_reduces_returns(self) -> None:
        contribution = SponsorCashFlow(date(2028, 3, 31), -100.0, "Additional sponsor equity")
        result = calculate_investment_returns(
            self.inputs,
            scenario="Base",
            interim_sponsor_cash_flows=(contribution,),
        )
        self.assertLess(result.moic, self.result.moic)
        self.assertLess(result.irr, self.result.irr)

    def test_interim_cash_flow_date_must_be_inside_holding_period(self) -> None:
        invalid = SponsorCashFlow(self.inputs.entry_date, 10.0, "Invalid distribution")
        with self.assertRaises(ReturnsModelError):
            calculate_investment_returns(
                self.inputs,
                scenario="Base",
                interim_sponsor_cash_flows=(invalid,),
            )

    def test_value_creation_reconciles(self) -> None:
        attribution = self.result.attribution
        calculated = (
            attribution.ebitda_growth
            + attribution.multiple_change
            + attribution.net_debt_reduction
            - attribution.entry_fees
            - attribution.exit_costs
        )
        self.assertAlmostEqual(calculated, attribution.total_equity_value_creation, places=8)
        self.assertAlmostEqual(attribution.reconciliation_check, 0.0, places=8)

    def test_scenario_returns_rank_logically(self) -> None:
        results = {scenario: calculate_investment_returns(self.inputs, scenario=scenario) for scenario in SCENARIOS}
        self.assertLess(results["Downside"].moic, results["Base"].moic)
        self.assertLess(results["Base"].moic, results["Investment"].moic)
        self.assertLess(results["Downside"].irr, results["Base"].irr)
        self.assertLess(results["Base"].irr, results["Investment"].irr)

    def test_base_case_has_no_multiple_expansion(self) -> None:
        self.assertAlmostEqual(self.result.entry_multiple, self.result.exit_multiple)
        self.assertAlmostEqual(self.result.attribution.multiple_change, 0.0)


if __name__ == "__main__":
    unittest.main()
