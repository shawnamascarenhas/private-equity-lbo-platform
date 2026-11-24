"""Scenario orchestration and fully recalculated LBO sensitivity tables."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Iterable, Literal

from .inputs import ModelInputs, OperatingScenario, SCENARIOS
from .returns import InvestmentReturns, calculate_investment_returns


Metric = Literal["irr", "moic", "exit_equity", "closing_debt"]


@dataclass(frozen=True)
class SensitivityTable:
    name: str
    scenario: str
    metric: Metric
    row_driver: str
    column_driver: str
    row_values: tuple[float, ...]
    column_values: tuple[float, ...]
    values: tuple[tuple[float, ...], ...]

    def records(self) -> list[dict[str, float]]:
        records: list[dict[str, float]] = []
        for row_value, row in zip(self.row_values, self.values, strict=True):
            record = {self.row_driver: row_value}
            record.update({str(column): value for column, value in zip(self.column_values, row, strict=True)})
            records.append(record)
        return records


def run_scenarios(inputs: ModelInputs) -> dict[str, InvestmentReturns]:
    """Run the complete model for each named operating and exit scenario."""
    return {scenario: calculate_investment_returns(inputs, scenario=scenario) for scenario in SCENARIOS}


def apply_underwriting_overrides(
    inputs: ModelInputs,
    scenario: str,
    *,
    entry_multiple: float | None = None,
    exit_multiple: float | None = None,
    leverage: float | None = None,
    revenue_growth_delta: float = 0.0,
    ebitda_margin_delta: float = 0.0,
) -> ModelInputs:
    """Return a copy of model inputs with explicit underwriting overrides."""
    adjusted = inputs
    if entry_multiple is not None:
        adjusted = _with_entry_multiple(adjusted, entry_multiple)
    if exit_multiple is not None:
        adjusted = _with_exit_multiple(adjusted, scenario, exit_multiple)
    if leverage is not None:
        adjusted = _with_leverage(adjusted, leverage)
    if revenue_growth_delta or ebitda_margin_delta:
        adjusted = _with_operating_delta(
            adjusted,
            scenario,
            revenue_growth_delta=revenue_growth_delta,
            ebitda_margin_delta=ebitda_margin_delta,
        )
    return adjusted


def _with_entry_multiple(inputs: ModelInputs, multiple: float) -> ModelInputs:
    return replace(inputs, transaction=replace(inputs.transaction, entry_multiple=multiple))


def _with_exit_multiple(inputs: ModelInputs, scenario: str, multiple: float) -> ModelInputs:
    exit_assumptions = dict(inputs.exit_by_scenario)
    exit_assumptions[scenario] = replace(exit_assumptions[scenario], exit_multiple=multiple)
    return replace(inputs, exit_by_scenario=exit_assumptions)


def _with_operating_delta(
    inputs: ModelInputs,
    scenario: str,
    revenue_growth_delta: float = 0.0,
    ebitda_margin_delta: float = 0.0,
) -> ModelInputs:
    scenarios = dict(inputs.scenarios)
    original = scenarios[scenario]
    updated = OperatingScenario(
        name=original.name,
        revenue_growth=tuple(value + revenue_growth_delta for value in original.revenue_growth),
        ebitda_margin=tuple(value + ebitda_margin_delta for value in original.ebitda_margin),
        capex_rate=original.capex_rate,
        nwc_rate=original.nwc_rate,
    )
    if any(growth <= -1 for growth in updated.revenue_growth):
        raise ValueError("Revenue-growth sensitivity cannot imply a decline of 100% or more")
    if any(margin < 0 or margin > 1 for margin in updated.ebitda_margin):
        raise ValueError("EBITDA-margin sensitivity must remain between 0% and 100%")
    scenarios[scenario] = updated
    return replace(inputs, scenarios=scenarios)


def _with_leverage(inputs: ModelInputs, leverage: float) -> ModelInputs:
    if leverage < 0:
        raise ValueError("Leverage cannot be negative")
    current_leverage = inputs.transaction.initial_leverage
    if current_leverage <= 0:
        raise ValueError("Current leverage must be positive to allocate debt proportionally")
    scale = leverage / current_leverage
    tranches = tuple(
        replace(tranche, entry_leverage=tranche.entry_leverage * scale)
        for tranche in inputs.debt.tranches
    )
    return replace(
        inputs,
        transaction=replace(inputs.transaction, initial_leverage=leverage),
        debt=replace(inputs.debt, tranches=tranches),
    )


def _metric(result: InvestmentReturns, metric: Metric) -> float:
    values = {
        "irr": result.irr,
        "moic": result.moic,
        "exit_equity": result.net_exit_equity_value,
        "closing_debt": result.exit_debt,
    }
    try:
        return values[metric]
    except KeyError as exc:
        raise ValueError(f"Unsupported sensitivity metric: {metric}") from exc


def _build_table(
    *,
    name: str,
    inputs: ModelInputs,
    scenario: str,
    metric: Metric,
    row_driver: str,
    column_driver: str,
    row_values: Iterable[float],
    column_values: Iterable[float],
    transform: Callable[[ModelInputs, float, float], ModelInputs],
) -> SensitivityTable:
    rows = tuple(float(value) for value in row_values)
    columns = tuple(float(value) for value in column_values)
    values = tuple(
        tuple(
            _metric(
                calculate_investment_returns(transform(inputs, row_value, column_value), scenario=scenario),
                metric,
            )
            for column_value in columns
        )
        for row_value in rows
    )
    return SensitivityTable(
        name=name,
        scenario=scenario,
        metric=metric,
        row_driver=row_driver,
        column_driver=column_driver,
        row_values=rows,
        column_values=columns,
        values=values,
    )


def build_entry_exit_sensitivity(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
    entry_multiples: Iterable[float] = (8, 9, 10, 11, 12),
    exit_multiples: Iterable[float] = (8, 9, 10, 11, 12),
) -> SensitivityTable:
    def transform(model_inputs: ModelInputs, entry_multiple: float, exit_multiple: float) -> ModelInputs:
        return _with_exit_multiple(_with_entry_multiple(model_inputs, entry_multiple), scenario, exit_multiple)

    return _build_table(
        name="Entry multiple vs exit multiple",
        inputs=inputs,
        scenario=scenario,
        metric=metric,
        row_driver="entry_multiple",
        column_driver="exit_multiple",
        row_values=entry_multiples,
        column_values=exit_multiples,
        transform=transform,
    )


def build_growth_exit_sensitivity(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
    growth_deltas: Iterable[float] = (-0.04, -0.02, 0, 0.02, 0.04),
    exit_multiples: Iterable[float] = (8, 9, 10, 11, 12),
) -> SensitivityTable:
    def transform(model_inputs: ModelInputs, growth_delta: float, exit_multiple: float) -> ModelInputs:
        adjusted = _with_operating_delta(model_inputs, scenario, revenue_growth_delta=growth_delta)
        return _with_exit_multiple(adjusted, scenario, exit_multiple)

    return _build_table(
        name="Revenue growth delta vs exit multiple",
        inputs=inputs,
        scenario=scenario,
        metric=metric,
        row_driver="revenue_growth_delta",
        column_driver="exit_multiple",
        row_values=growth_deltas,
        column_values=exit_multiples,
        transform=transform,
    )


def build_margin_exit_sensitivity(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
    margin_deltas: Iterable[float] = (-0.02, -0.01, 0, 0.01, 0.02),
    exit_multiples: Iterable[float] = (8, 9, 10, 11, 12),
) -> SensitivityTable:
    def transform(model_inputs: ModelInputs, margin_delta: float, exit_multiple: float) -> ModelInputs:
        adjusted = _with_operating_delta(model_inputs, scenario, ebitda_margin_delta=margin_delta)
        return _with_exit_multiple(adjusted, scenario, exit_multiple)

    return _build_table(
        name="EBITDA margin delta vs exit multiple",
        inputs=inputs,
        scenario=scenario,
        metric=metric,
        row_driver="ebitda_margin_delta",
        column_driver="exit_multiple",
        row_values=margin_deltas,
        column_values=exit_multiples,
        transform=transform,
    )


def build_leverage_exit_sensitivity(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
    leverage_values: Iterable[float] = (3, 4, 5, 6, 7),
    exit_multiples: Iterable[float] = (8, 9, 10, 11, 12),
) -> SensitivityTable:
    def transform(model_inputs: ModelInputs, leverage: float, exit_multiple: float) -> ModelInputs:
        adjusted = _with_leverage(model_inputs, leverage)
        return _with_exit_multiple(adjusted, scenario, exit_multiple)

    return _build_table(
        name="Initial leverage vs exit multiple",
        inputs=inputs,
        scenario=scenario,
        metric=metric,
        row_driver="initial_leverage",
        column_driver="exit_multiple",
        row_values=leverage_values,
        column_values=exit_multiples,
        transform=transform,
    )


def build_growth_margin_sensitivity(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
    growth_deltas: Iterable[float] = (-0.04, -0.02, 0, 0.02, 0.04),
    margin_deltas: Iterable[float] = (-0.02, -0.01, 0, 0.01, 0.02),
) -> SensitivityTable:
    def transform(model_inputs: ModelInputs, growth_delta: float, margin_delta: float) -> ModelInputs:
        return _with_operating_delta(
            model_inputs,
            scenario,
            revenue_growth_delta=growth_delta,
            ebitda_margin_delta=margin_delta,
        )

    return _build_table(
        name="Revenue growth delta vs EBITDA margin delta",
        inputs=inputs,
        scenario=scenario,
        metric=metric,
        row_driver="revenue_growth_delta",
        column_driver="ebitda_margin_delta",
        row_values=growth_deltas,
        column_values=margin_deltas,
        transform=transform,
    )


def build_standard_sensitivities(
    inputs: ModelInputs,
    scenario: str = "Base",
    metric: Metric = "irr",
) -> tuple[SensitivityTable, ...]:
    """Build the five standard 5x5 underwriting sensitivity tables."""
    return (
        build_entry_exit_sensitivity(inputs, scenario, metric),
        build_growth_exit_sensitivity(inputs, scenario, metric),
        build_margin_exit_sensitivity(inputs, scenario, metric),
        build_leverage_exit_sensitivity(inputs, scenario, metric),
        build_growth_margin_sensitivity(inputs, scenario, metric),
    )
