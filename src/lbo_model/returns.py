"""Exit valuation, sponsor returns, and value-creation attribution."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable

from .debt_schedule import DebtSchedule, build_debt_schedule
from .inputs import ModelInputs
from .operating_model import OperatingForecast, build_operating_forecast
from .sources_uses import SourcesAndUses, build_sources_and_uses


RECONCILIATION_TOLERANCE = 1e-8


class ReturnsModelError(ValueError):
    """Raised when the exit and sponsor-return calculation is invalid."""


@dataclass(frozen=True)
class SponsorCashFlow:
    """A dated sponsor contribution (negative) or distribution (positive)."""

    date: date
    amount: float
    description: str


@dataclass(frozen=True)
class ValueCreationAttribution:
    ebitda_growth: float
    multiple_change: float
    net_debt_reduction: float
    entry_fees: float
    exit_costs: float
    total_equity_value_creation: float
    reconciliation_check: float


@dataclass(frozen=True)
class InvestmentReturns:
    company: str
    scenario: str
    currency: str
    entry_date: date
    exit_date: date
    holding_period_years: float
    entry_ebitda: float
    entry_multiple: float
    entry_enterprise_value: float
    initial_debt: float
    initial_cash: float
    initial_net_debt: float
    sponsor_equity: float
    management_rollover: float
    sponsor_ownership: float
    exit_ebitda: float
    exit_multiple: float
    exit_enterprise_value: float
    exit_debt: float
    exit_cash: float
    exit_net_debt: float
    gross_exit_equity_value: float
    selling_costs: float
    net_exit_equity_value: float
    sponsor_exit_proceeds: float
    sponsor_cash_flows: tuple[SponsorCashFlow, ...]
    moic: float
    irr: float
    attribution: ValueCreationAttribution

    def summary_row(self) -> dict[str, str | float]:
        return {
            "scenario": self.scenario,
            "entry_enterprise_value": self.entry_enterprise_value,
            "sponsor_equity": self.sponsor_equity,
            "exit_ebitda": self.exit_ebitda,
            "exit_multiple": self.exit_multiple,
            "exit_enterprise_value": self.exit_enterprise_value,
            "exit_net_debt": self.exit_net_debt,
            "selling_costs": self.selling_costs,
            "sponsor_exit_proceeds": self.sponsor_exit_proceeds,
            "sponsor_contributions": -sum(flow.amount for flow in self.sponsor_cash_flows if flow.amount < 0),
            "sponsor_distributions": sum(flow.amount for flow in self.sponsor_cash_flows if flow.amount > 0),
            "moic": self.moic,
            "irr": self.irr,
            "ebitda_growth_value": self.attribution.ebitda_growth,
            "multiple_change_value": self.attribution.multiple_change,
            "net_debt_reduction_value": self.attribution.net_debt_reduction,
            "entry_fees": self.attribution.entry_fees,
            "exit_costs": self.attribution.exit_costs,
            "attribution_check": self.attribution.reconciliation_check,
        }


def calculate_sponsor_returns(cash_flows: Iterable[SponsorCashFlow]) -> tuple[float, float]:
    """Calculate gross MOIC and XIRR from an arbitrary dated sponsor cash-flow schedule."""
    flows = tuple(sorted(cash_flows, key=lambda flow: flow.date))
    if len(flows) < 2:
        raise ReturnsModelError("At least two sponsor cash flows are required")
    if any(flow.amount == 0 for flow in flows):
        raise ReturnsModelError("Sponsor cash flows cannot be zero")
    if not any(flow.amount < 0 for flow in flows) or not any(flow.amount > 0 for flow in flows):
        raise ReturnsModelError("Sponsor cash flows require at least one contribution and one distribution")
    if flows[-1].date <= flows[0].date:
        raise ReturnsModelError("Sponsor cash flows must span more than one date")

    contributions = -sum(flow.amount for flow in flows if flow.amount < 0)
    distributions = sum(flow.amount for flow in flows if flow.amount > 0)
    moic = distributions / contributions
    start_date = flows[0].date

    def xnpv(rate: float) -> float:
        return sum(
            flow.amount / (1.0 + rate) ** ((flow.date - start_date).days / 365.0)
            for flow in flows
        )

    low = -0.999999
    high = 1.0
    low_value = xnpv(low)
    high_value = xnpv(high)
    while low_value * high_value > 0 and high < 1_000_000:
        high = high * 2.0 + 1.0
        high_value = xnpv(high)
    if low_value * high_value > 0:
        raise ReturnsModelError("Sponsor cash-flow schedule does not produce a solvable XIRR")

    for _ in range(200):
        midpoint = (low + high) / 2.0
        midpoint_value = xnpv(midpoint)
        if abs(midpoint_value) < 1e-10:
            return moic, midpoint
        if low_value * midpoint_value <= 0:
            high = midpoint
        else:
            low = midpoint
            low_value = midpoint_value
    return moic, (low + high) / 2.0


def calculate_investment_returns(
    inputs: ModelInputs,
    operating_forecast: OperatingForecast | None = None,
    sources_uses: SourcesAndUses | None = None,
    debt_schedule: DebtSchedule | None = None,
    scenario: str | None = None,
    interim_sponsor_cash_flows: Iterable[SponsorCashFlow] = (),
) -> InvestmentReturns:
    """Calculate exit equity proceeds, sponsor MOIC/IRR, and value creation."""
    scenario_name = scenario or inputs.selected_scenario
    if scenario_name not in inputs.exit_by_scenario:
        raise ReturnsModelError(f"Missing exit assumptions for scenario: {scenario_name}")

    forecast = operating_forecast or build_operating_forecast(inputs, scenario_name)
    transaction = sources_uses or build_sources_and_uses(inputs)
    schedule = debt_schedule or build_debt_schedule(
        inputs,
        operating_forecast=forecast,
        sources_uses=transaction,
        scenario=scenario_name,
    )
    if forecast.scenario != scenario_name or schedule.scenario != scenario_name:
        raise ReturnsModelError("Operating forecast, debt schedule, and return scenarios must agree")

    exit_assumptions = inputs.exit_by_scenario[scenario_name]
    exit_operating = forecast.periods[-1]
    exit_debt = schedule.periods[-1]

    exit_enterprise_value = exit_operating.ebitda * exit_assumptions.exit_multiple
    exit_net_debt = exit_debt.closing_total_debt - exit_debt.closing_cash
    gross_exit_equity_value = exit_enterprise_value - exit_net_debt
    selling_costs = exit_enterprise_value * exit_assumptions.selling_cost_rate
    net_exit_equity_value = gross_exit_equity_value - selling_costs
    if net_exit_equity_value < 0:
        raise ReturnsModelError("Exit equity value is negative after debt and selling costs")

    total_initial_equity = transaction.sponsor_equity + transaction.management_rollover
    if total_initial_equity <= 0:
        raise ReturnsModelError("Total initial equity must be positive")
    sponsor_ownership = transaction.sponsor_equity / total_initial_equity
    sponsor_exit_proceeds = net_exit_equity_value * sponsor_ownership
    interim_flows = tuple(interim_sponsor_cash_flows)
    if any(
        flow.date <= inputs.entry_date or flow.date >= exit_assumptions.exit_date
        for flow in interim_flows
    ):
        raise ReturnsModelError("Interim sponsor cash flows must fall strictly between entry and exit")
    sponsor_cash_flows = (
        SponsorCashFlow(inputs.entry_date, -transaction.sponsor_equity, "Initial sponsor equity"),
        *interim_flows,
        SponsorCashFlow(exit_assumptions.exit_date, sponsor_exit_proceeds, "Exit proceeds"),
    )
    moic, irr = calculate_sponsor_returns(sponsor_cash_flows)

    initial_net_debt = transaction.total_new_debt - transaction.minimum_cash_funded
    ebitda_growth_value = (exit_operating.ebitda - transaction.ltm_ebitda) * transaction.entry_multiple
    multiple_change_value = exit_operating.ebitda * (
        exit_assumptions.exit_multiple - transaction.entry_multiple
    )
    net_debt_reduction = initial_net_debt - exit_net_debt
    entry_fees = transaction.transaction_fees + transaction.financing_fees
    total_equity_value_creation = net_exit_equity_value - total_initial_equity
    attribution_sum = (
        ebitda_growth_value
        + multiple_change_value
        + net_debt_reduction
        - entry_fees
        - selling_costs
    )
    attribution_check = attribution_sum - total_equity_value_creation
    if abs(attribution_check) > RECONCILIATION_TOLERANCE:
        raise ReturnsModelError(f"Value-creation attribution does not reconcile: {attribution_check:.10f}")

    elapsed_years = (exit_assumptions.exit_date - inputs.entry_date).days / 365.0
    return InvestmentReturns(
        company=inputs.company,
        scenario=scenario_name,
        currency=inputs.currency,
        entry_date=inputs.entry_date,
        exit_date=exit_assumptions.exit_date,
        holding_period_years=elapsed_years,
        entry_ebitda=transaction.ltm_ebitda,
        entry_multiple=transaction.entry_multiple,
        entry_enterprise_value=transaction.entry_enterprise_value,
        initial_debt=transaction.total_new_debt,
        initial_cash=transaction.minimum_cash_funded,
        initial_net_debt=initial_net_debt,
        sponsor_equity=transaction.sponsor_equity,
        management_rollover=transaction.management_rollover,
        sponsor_ownership=sponsor_ownership,
        exit_ebitda=exit_operating.ebitda,
        exit_multiple=exit_assumptions.exit_multiple,
        exit_enterprise_value=exit_enterprise_value,
        exit_debt=exit_debt.closing_total_debt,
        exit_cash=exit_debt.closing_cash,
        exit_net_debt=exit_net_debt,
        gross_exit_equity_value=gross_exit_equity_value,
        selling_costs=selling_costs,
        net_exit_equity_value=net_exit_equity_value,
        sponsor_exit_proceeds=sponsor_exit_proceeds,
        sponsor_cash_flows=sponsor_cash_flows,
        moic=moic,
        irr=irr,
        attribution=ValueCreationAttribution(
            ebitda_growth=ebitda_growth_value,
            multiple_change=multiple_change_value,
            net_debt_reduction=net_debt_reduction,
            entry_fees=entry_fees,
            exit_costs=selling_costs,
            total_equity_value_creation=total_equity_value_creation,
            reconciliation_check=attribution_check,
        ),
    )
