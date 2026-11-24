from __future__ import annotations

import unittest
from pathlib import Path

from lbo_model.debt_schedule import build_debt_schedule
from lbo_model.inputs import load_model_inputs
from lbo_model.operating_model import build_operating_forecast


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class DebtScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)
        cls.operating = build_operating_forecast(cls.inputs)
        cls.schedule = build_debt_schedule(cls.inputs, cls.operating)

    def test_schedule_has_five_periods(self) -> None:
        self.assertEqual([period.year for period in self.schedule.periods], [2027, 2028, 2029, 2030, 2031])

    def test_debt_roll_forward_reconciles(self) -> None:
        for period in self.schedule.periods:
            expected_closing = (
                period.opening_total_debt
                + period.revolver_draw
                - period.mandatory_repayment
                - period.optional_repayment
                - period.revolver_repayment
            )
            self.assertAlmostEqual(period.closing_total_debt, expected_closing, places=8)
            self.assertAlmostEqual(period.closing_term_debt, sum(t.closing_balance for t in period.tranches))

    def test_average_balance_interest(self) -> None:
        for period in self.schedule.periods:
            term_interest = sum(
                tranche.interest_rate * (tranche.opening_balance + tranche.closing_balance) / 2
                for tranche in period.tranches
            )
            revolver_interest = self.inputs.debt.revolver_interest_rate * (
                period.opening_revolver + period.closing_revolver
            ) / 2
            self.assertAlmostEqual(period.cash_interest, term_interest + revolver_interest, places=8)

    def test_tax_shield_reduces_provisional_taxes(self) -> None:
        for debt_period, operating_period in zip(self.schedule.periods, self.operating.periods, strict=True):
            self.assertLessEqual(debt_period.cash_taxes, operating_period.cash_taxes_before_interest)

    def test_base_case_deleverages_and_revolver_is_repaid(self) -> None:
        closing_debt = [period.closing_total_debt for period in self.schedule.periods]
        self.assertTrue(all(later < earlier for earlier, later in zip([self.schedule.initial_debt] + closing_debt, closing_debt)))
        self.assertAlmostEqual(self.schedule.periods[0].revolver_draw, 3.442902, places=6)
        self.assertAlmostEqual(self.schedule.periods[1].revolver_repayment, 3.442902, places=6)
        self.assertAlmostEqual(self.schedule.periods[1].closing_revolver, 0.0, places=8)
        self.assertTrue(all(period.revolver_draw == 0 for period in self.schedule.periods[1:]))
        self.assertLess(self.schedule.periods[-1].net_debt_to_ebitda, 3.0)

    def test_first_year_integrated_cash_flow(self) -> None:
        first = self.schedule.periods[0]
        self.assertAlmostEqual(first.cash_interest, 45.626949, places=6)
        self.assertAlmostEqual(first.cash_taxes, 8.239813, places=6)
        self.assertAlmostEqual(first.cash_flow_before_debt_paydown, 11.379598, places=6)
        self.assertAlmostEqual(first.closing_total_debt, 412.120402, places=6)

    def test_minimum_cash_is_preserved(self) -> None:
        for period in self.schedule.periods:
            self.assertGreaterEqual(period.closing_cash, self.inputs.debt.minimum_cash)


if __name__ == "__main__":
    unittest.main()
