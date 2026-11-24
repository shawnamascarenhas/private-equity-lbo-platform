"""Native pytest coverage for integrated scenario and sensitivity execution."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from lbo_model.inputs import load_model_inputs
from lbo_model.sensitivity import build_standard_sensitivities, run_scenarios


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"


@pytest.fixture(scope="module")
def model_inputs():
    return load_model_inputs(WORKBOOK)


@pytest.mark.parametrize("scenario", ("Downside", "Base", "Investment"))
def test_scenarios_produce_finite_pytest_outputs(model_inputs, scenario: str) -> None:
    result = run_scenarios(model_inputs)[scenario]
    assert math.isfinite(result.irr)
    assert result.moic > 0


@pytest.mark.parametrize("metric", ("irr", "moic", "exit_equity", "closing_debt"))
def test_all_sensitivity_metrics_run_under_pytest(model_inputs, metric: str) -> None:
    tables = build_standard_sensitivities(model_inputs, metric=metric)
    assert len(tables) == 5
    assert all(table.metric == metric for table in tables)
    assert all(len(table.values) == 5 for table in tables)
