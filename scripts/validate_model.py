"""Run cross-module model controls and write a machine-readable validation report."""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from lbo_model.debt_schedule import build_debt_schedule
from lbo_model.inputs import SCENARIOS, load_model_inputs
from lbo_model.returns import calculate_investment_returns
from lbo_model.sensitivity import build_entry_exit_sensitivity
from lbo_model.sources_uses import build_sources_and_uses


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate the complete LBO model")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--output", type=Path, required=True, help="JSON validation-report path")
    return parser


def _check(checks: list[dict[str, str]], name: str, passed: bool, details: str) -> None:
    checks.append({"name": name, "status": "PASS" if passed else "FAIL", "details": details})


def main() -> None:
    args = _parser().parse_args()
    inputs = load_model_inputs(args.workbook)
    transaction = build_sources_and_uses(inputs)
    checks: list[dict[str, str]] = []

    _check(
        checks,
        "Sources and uses",
        transaction.is_reconciled,
        f"Difference: {transaction.sources_uses_check:.10f} {inputs.currency}",
    )
    _check(
        checks,
        "Debt allocation",
        abs(sum(source.leverage or 0 for source in transaction.debt_sources) - inputs.transaction.initial_leverage) < 1e-9,
        f"Allocated leverage: {sum(source.leverage or 0 for source in transaction.debt_sources):.2f}x",
    )

    scenario_results = {}
    scenario_schedules = {}
    for scenario in SCENARIOS:
        schedule = build_debt_schedule(inputs, scenario=scenario)
        result = calculate_investment_returns(inputs, debt_schedule=schedule, scenario=scenario)
        scenario_results[scenario] = result
        scenario_schedules[scenario] = schedule

        rollforward_ok = all(
            abs(
                period.opening_total_debt
                + period.revolver_draw
                - period.mandatory_repayment
                - period.optional_repayment
                - period.revolver_repayment
                - period.closing_total_debt
            )
            < 1e-7
            for period in schedule.periods
        )
        _check(checks, f"{scenario} debt roll-forward", rollforward_ok, "All five periods reconcile")
        _check(
            checks,
            f"{scenario} minimum cash",
            all(period.closing_cash + 1e-9 >= inputs.debt.minimum_cash for period in schedule.periods),
            f"Minimum required cash: {inputs.debt.minimum_cash:.1f} {inputs.currency}",
        )
        _check(
            checks,
            f"{scenario} debt balances",
            all(period.closing_total_debt >= -1e-9 for period in schedule.periods),
            f"Exit debt: {schedule.closing_debt:.1f} {inputs.currency}",
        )
        _check(
            checks,
            f"{scenario} returns",
            all(math.isfinite(value) for value in (result.moic, result.irr, result.sponsor_exit_proceeds)),
            f"MOIC: {result.moic:.2f}x; IRR: {result.irr:.1%}",
        )
        _check(
            checks,
            f"{scenario} attribution",
            abs(result.attribution.reconciliation_check) < 1e-8,
            f"Difference: {result.attribution.reconciliation_check:.10f} {inputs.currency}",
        )

    base = scenario_results["Base"]
    downside = scenario_results["Downside"]
    _check(checks, "Base IRR hurdle", base.irr >= 0.20, f"Actual: {base.irr:.1%}; minimum: 20.0%")
    _check(checks, "Base MOIC hurdle", base.moic >= 2.50, f"Actual: {base.moic:.2f}x; minimum: 2.50x")
    _check(checks, "Downside capital preservation", downside.moic >= 1.0, f"Actual: {downside.moic:.2f}x")
    _check(
        checks,
        "Base exit leverage hurdle",
        scenario_schedules["Base"].periods[-1].net_debt_to_ebitda < 3.0,
        f"Actual: {scenario_schedules['Base'].periods[-1].net_debt_to_ebitda:.2f}x; maximum: 3.00x",
    )

    irr_table = build_entry_exit_sensitivity(inputs, metric="irr")
    moic_table = build_entry_exit_sensitivity(inputs, metric="moic")
    _check(
        checks,
        "IRR sensitivity center",
        abs(irr_table.values[2][2] - base.irr) < 1e-9,
        f"Center: {irr_table.values[2][2]:.1%}; base: {base.irr:.1%}",
    )
    _check(
        checks,
        "MOIC sensitivity center",
        abs(moic_table.values[2][2] - base.moic) < 1e-9,
        f"Center: {moic_table.values[2][2]:.2f}x; base: {base.moic:.2f}x",
    )

    failures = [check for check in checks if check["status"] == "FAIL"]
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workbook": str(args.workbook),
        "company": inputs.company,
        "currency": inputs.currency,
        "status": "PASS" if not failures else "FAIL",
        "checks_run": len(checks),
        "checks_passed": len(checks) - len(failures),
        "checks_failed": len(failures),
        "scenario_returns": {
            scenario: {"moic": result.moic, "irr": result.irr}
            for scenario, result in scenario_results.items()
        },
        "checks": checks,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status']}: {report['checks_passed']}/{report['checks_run']} checks passed")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
