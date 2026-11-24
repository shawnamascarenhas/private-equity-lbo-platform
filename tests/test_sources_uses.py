from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path

from lbo_model.inputs import load_model_inputs
from lbo_model.sources_uses import build_sources_and_uses


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class SourcesAndUsesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)
        cls.result = build_sources_and_uses(cls.inputs)

    def test_entry_valuation(self) -> None:
        self.assertAlmostEqual(self.result.entry_enterprise_value, 847.0)
        self.assertAlmostEqual(self.result.equity_purchase_price, 737.0)

    def test_transaction_uses(self) -> None:
        self.assertAlmostEqual(self.result.transaction_fees, 16.94)
        self.assertAlmostEqual(self.result.financing_fees, 8.47)
        self.assertAlmostEqual(self.result.total_uses, 887.41)

    def test_funding_sources(self) -> None:
        self.assertEqual([source.name for source in self.result.debt_sources], ["Senior term loan", "Subordinated debt"])
        self.assertAlmostEqual(self.result.debt_sources[0].amount, 296.45)
        self.assertAlmostEqual(self.result.debt_sources[1].amount, 127.05)
        self.assertAlmostEqual(self.result.total_new_debt, 423.5)
        self.assertAlmostEqual(self.result.sponsor_equity, 463.91)

    def test_sources_and_uses_reconcile(self) -> None:
        self.assertTrue(self.result.is_reconciled)
        self.assertAlmostEqual(self.result.total_sources, self.result.total_uses)
        self.assertAlmostEqual(self.result.sources_uses_check, 0.0)

    def test_higher_entry_multiple_increases_sponsor_equity(self) -> None:
        revised_transaction = replace(
            self.inputs.transaction,
            entry_multiple=self.inputs.transaction.entry_multiple + 1.0,
        )
        revised_inputs = replace(self.inputs, transaction=revised_transaction)
        revised_result = build_sources_and_uses(revised_inputs)
        self.assertAlmostEqual(revised_result.sponsor_equity - self.result.sponsor_equity, 86.394)


if __name__ == "__main__":
    unittest.main()
