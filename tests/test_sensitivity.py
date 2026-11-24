from __future__ import annotations

import unittest
from pathlib import Path

from lbo_model.inputs import load_model_inputs
from lbo_model.sensitivity import (
    build_entry_exit_sensitivity,
    build_growth_margin_sensitivity,
    build_leverage_exit_sensitivity,
    build_standard_sensitivities,
    run_scenarios,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


class SensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_model_inputs(WORKBOOK)

    def test_scenario_orchestration(self) -> None:
        results = run_scenarios(self.inputs)
        self.assertEqual(list(results), ["Downside", "Base", "Investment"])
        self.assertLess(results["Downside"].irr, results["Base"].irr)
        self.assertLess(results["Base"].irr, results["Investment"].irr)

    def test_standard_tables_are_five_by_five(self) -> None:
        tables = build_standard_sensitivities(self.inputs)
        self.assertEqual(len(tables), 5)
        for table in tables:
            self.assertEqual(len(table.row_values), 5)
            self.assertEqual(len(table.column_values), 5)
            self.assertTrue(all(len(row) == 5 for row in table.values))

    def test_entry_exit_directionality(self) -> None:
        table = build_entry_exit_sensitivity(self.inputs)
        for row in table.values:
            self.assertTrue(all(later > earlier for earlier, later in zip(row, row[1:])))
        for column_index in range(len(table.column_values)):
            column = [row[column_index] for row in table.values]
            self.assertTrue(all(later < earlier for earlier, later in zip(column, column[1:])))

    def test_base_case_is_center_of_entry_exit_table(self) -> None:
        base = run_scenarios(self.inputs)["Base"]
        expected = {
            "irr": base.irr,
            "moic": base.moic,
            "exit_equity": base.net_exit_equity_value,
            "closing_debt": base.exit_debt,
        }
        for metric, expected_value in expected.items():
            with self.subTest(metric=metric):
                table = build_entry_exit_sensitivity(self.inputs, metric=metric)
                self.assertAlmostEqual(table.values[2][2], expected_value, places=8)

    def test_all_output_metrics_are_available_for_standard_tables(self) -> None:
        for metric in ("irr", "moic", "exit_equity", "closing_debt"):
            with self.subTest(metric=metric):
                tables = build_standard_sensitivities(self.inputs, metric=metric)
                self.assertTrue(all(table.metric == metric for table in tables))
                self.assertTrue(
                    all(value >= 0 for table in tables for row in table.values for value in row)
                )

    def test_growth_and_margin_improve_returns(self) -> None:
        table = build_growth_margin_sensitivity(self.inputs)
        self.assertGreater(table.values[-1][-1], table.values[0][0])
        for row in table.values:
            self.assertTrue(all(later > earlier for earlier, later in zip(row, row[1:])))

    def test_higher_leverage_increases_base_case_irr(self) -> None:
        table = build_leverage_exit_sensitivity(self.inputs)
        base_exit_column = table.column_values.index(10.0)
        results = [row[base_exit_column] for row in table.values]
        self.assertTrue(all(later > earlier for earlier, later in zip(results, results[1:])))


if __name__ == "__main__":
    unittest.main()
