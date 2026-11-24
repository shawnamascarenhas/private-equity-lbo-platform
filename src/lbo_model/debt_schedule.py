"""Debt schedule with average-balance interest, amortization, and cash sweeps."""

from __future__ import annotations

from dataclasses import dataclass

from .inputs import ModelInputs
from .operating_model import OperatingForecast, build_operating_forecast
from .sources_uses import SourcesAndUses, build_sources_and_uses


ITERATION_TOLERANCE = 1e-10
MAX_ITERATIONS = 500


class DebtScheduleError(ValueError):
    """Raised when debt cannot be serviced or the schedule cannot converge."""


@dataclass(frozen=True)
class TranchePeriod:
    name: str
    opening_balance: float
    interest_rate: float
    cash_interest: float
    mandatory_repayment: float
    optional_repayment: float
    closing_balance: float


@dataclass(frozen=True)
class DebtSchedulePeriod:
    year: int
    opening_cash: float
    opening_term_debt: float
    opening_revolver: float
    opening_total_debt: float
    cash_interest: float
    cash_taxes: float
    cash_flow_before_debt_paydown: float
    mandatory_repayment: float
    cash_available_after_mandatory: float
    optional_repayment: float
    revolver_draw: float
    revolver_repayment: float
    closing_term_debt: float
    closing_revolver: float
    closing_total_debt: float
    closing_cash: float
    closing_net_debt: float
    debt_to_ebitda: float
    net_debt_to_ebitda: float
    tranches: tuple[TranchePeriod, ...]

    def summary_row(self) -> dict[str, int | float]:
        return {
            "year": self.year,
            "opening_cash": self.opening_cash,
            "opening_total_debt": self.opening_total_debt,
            "cash_interest": self.cash_interest,
            "cash_taxes": self.cash_taxes,
            "cash_flow_before_debt_paydown": self.cash_flow_before_debt_paydown,
            "mandatory_repayment": self.mandatory_repayment,
            "optional_repayment": self.optional_repayment,
            "revolver_draw": self.revolver_draw,
            "revolver_repayment": self.revolver_repayment,
            "closing_total_debt": self.closing_total_debt,
            "closing_cash": self.closing_cash,
            "closing_net_debt": self.closing_net_debt,
            "debt_to_ebitda": self.debt_to_ebitda,
            "net_debt_to_ebitda": self.net_debt_to_ebitda,
        }


@dataclass(frozen=True)
class DebtSchedule:
    company: str
    scenario: str
    currency: str
    initial_debt: float
    periods: tuple[DebtSchedulePeriod, ...]

    @property
    def closing_debt(self) -> float:
        return self.periods[-1].closing_total_debt

    @property
    def total_debt_repayment(self) -> float:
        return self.initial_debt - self.closing_debt

    def summary_rows(self) -> list[dict[str, int | float]]:
        return [period.summary_row() for period in self.periods]


def _initial_balances(sources_uses: SourcesAndUses) -> dict[str, float]:
    return {source.name: source.amount for source in sources_uses.debt_sources}


def build_debt_schedule(
    inputs: ModelInputs,
    operating_forecast: OperatingForecast | None = None,
    sources_uses: SourcesAndUses | None = None,
    scenario: str | None = None,
) -> DebtSchedule:
    """Build the five-year debt and cash schedule.

    Average-balance interest creates a circular relationship with optional debt
    repayment. The schedule resolves it with a bounded fixed-point iteration.
    Revolver draws restore the minimum cash balance when operating cash flow is
    insufficient to fund mandatory amortization.
    """
    scenario_name = scenario or inputs.selected_scenario
    forecast = operating_forecast or build_operating_forecast(inputs, scenario_name)
    transaction = sources_uses or build_sources_and_uses(inputs)
    if forecast.scenario != scenario_name:
        raise DebtScheduleError("Operating forecast scenario does not match the debt schedule scenario")

    tranche_terms = {tranche.name: tranche for tranche in inputs.debt.tranches}
    opening_balances = _initial_balances(transaction)
    original_balances = opening_balances.copy()
    if set(opening_balances) != set(tranche_terms):
        raise DebtScheduleError("Debt sources and debt-tranche assumptions do not contain the same tranches")

    priorities = [term.cash_sweep_priority for term in tranche_terms.values()]
    if len(priorities) != len(set(priorities)):
        raise DebtScheduleError("Cash sweep priorities must be unique")

    opening_revolver = 0.0
    opening_cash = inputs.debt.minimum_cash
    periods: list[DebtSchedulePeriod] = []

    for operating_period in forecast.periods:
        mandatory = {
            name: min(opening_balances[name], original_balances[name] * term.mandatory_amortization_rate)
            for name, term in tranche_terms.items()
        }
        post_mandatory = {name: opening_balances[name] - mandatory[name] for name in opening_balances}
        mandatory_total = sum(mandatory.values())

        closing_guess = post_mandatory.copy()
        revolver_guess = opening_revolver
        closing_cash = opening_cash
        optional = {name: 0.0 for name in opening_balances}
        revolver_draw = 0.0
        revolver_repayment = 0.0

        for _ in range(MAX_ITERATIONS):
            tranche_interest = {
                name: term.cash_interest_rate * (opening_balances[name] + closing_guess[name]) / 2
                for name, term in tranche_terms.items()
            }
            revolver_interest = (
                inputs.debt.revolver_interest_rate * (opening_revolver + revolver_guess) / 2
            )
            cash_interest = sum(tranche_interest.values()) + revolver_interest
            taxable_income = max(0.0, operating_period.ebit - cash_interest)
            cash_taxes = taxable_income * inputs.cash_tax_rate
            cash_flow_before_debt_paydown = (
                operating_period.ebitda
                - cash_interest
                - cash_taxes
                - operating_period.capex
                - operating_period.change_in_nwc
            )
            cash_available_after_mandatory = (
                opening_cash
                - inputs.debt.minimum_cash
                + cash_flow_before_debt_paydown
                - mandatory_total
            )

            new_closing = post_mandatory.copy()
            new_optional = {name: 0.0 for name in opening_balances}
            new_revolver_draw = 0.0
            new_revolver_repayment = 0.0

            if cash_available_after_mandatory >= 0:
                sweep_budget = cash_available_after_mandatory * inputs.debt.cash_sweep_rate
                new_revolver_repayment = min(opening_revolver, sweep_budget)
                sweep_budget -= new_revolver_repayment
                new_revolver = opening_revolver - new_revolver_repayment
                for name in sorted(opening_balances, key=lambda item: tranche_terms[item].cash_sweep_priority):
                    repayment = min(new_closing[name], sweep_budget)
                    new_optional[name] = repayment
                    new_closing[name] -= repayment
                    sweep_budget -= repayment
                total_optional = new_revolver_repayment + sum(new_optional.values())
                new_closing_cash = opening_cash + cash_flow_before_debt_paydown - mandatory_total - total_optional
            else:
                new_revolver_draw = -cash_available_after_mandatory
                new_revolver = opening_revolver + new_revolver_draw
                if new_revolver > inputs.debt.revolver_commitment + ITERATION_TOLERANCE:
                    shortfall = new_revolver - inputs.debt.revolver_commitment
                    raise DebtScheduleError(
                        f"FY{operating_period.year} exceeds the revolver commitment by {shortfall:.2f} {inputs.currency}"
                    )
                new_closing_cash = inputs.debt.minimum_cash

            difference = max(
                [abs(new_closing[name] - closing_guess[name]) for name in closing_guess]
                + [abs(new_revolver - revolver_guess)]
            )
            closing_guess = new_closing
            revolver_guess = new_revolver
            optional = new_optional
            revolver_draw = new_revolver_draw
            revolver_repayment = new_revolver_repayment
            closing_cash = new_closing_cash
            if difference <= ITERATION_TOLERANCE:
                break
        else:
            raise DebtScheduleError(f"FY{operating_period.year} debt schedule did not converge")

        tranche_periods = tuple(
            TranchePeriod(
                name=name,
                opening_balance=opening_balances[name],
                interest_rate=tranche_terms[name].cash_interest_rate,
                cash_interest=tranche_terms[name].cash_interest_rate
                * (opening_balances[name] + closing_guess[name])
                / 2,
                mandatory_repayment=mandatory[name],
                optional_repayment=optional[name],
                closing_balance=closing_guess[name],
            )
            for name in sorted(opening_balances, key=lambda item: tranche_terms[item].cash_sweep_priority)
        )
        revolver_interest = inputs.debt.revolver_interest_rate * (opening_revolver + revolver_guess) / 2
        cash_interest = sum(tranche.cash_interest for tranche in tranche_periods) + revolver_interest
        cash_taxes = max(0.0, operating_period.ebit - cash_interest) * inputs.cash_tax_rate
        cash_flow_before_debt_paydown = (
            operating_period.ebitda
            - cash_interest
            - cash_taxes
            - operating_period.capex
            - operating_period.change_in_nwc
        )
        cash_available_after_mandatory = (
            opening_cash - inputs.debt.minimum_cash + cash_flow_before_debt_paydown - mandatory_total
        )
        closing_term_debt = sum(closing_guess.values())
        closing_total_debt = closing_term_debt + revolver_guess
        closing_net_debt = closing_total_debt - closing_cash
        if closing_cash < inputs.debt.minimum_cash - ITERATION_TOLERANCE:
            raise DebtScheduleError(f"FY{operating_period.year} closing cash falls below minimum cash")
        if any(balance < -ITERATION_TOLERANCE for balance in closing_guess.values()):
            raise DebtScheduleError(f"FY{operating_period.year} debt repayment exceeds an outstanding balance")

        periods.append(
            DebtSchedulePeriod(
                year=operating_period.year,
                opening_cash=opening_cash,
                opening_term_debt=sum(opening_balances.values()),
                opening_revolver=opening_revolver,
                opening_total_debt=sum(opening_balances.values()) + opening_revolver,
                cash_interest=cash_interest,
                cash_taxes=cash_taxes,
                cash_flow_before_debt_paydown=cash_flow_before_debt_paydown,
                mandatory_repayment=mandatory_total,
                cash_available_after_mandatory=cash_available_after_mandatory,
                optional_repayment=sum(optional.values()),
                revolver_draw=revolver_draw,
                revolver_repayment=revolver_repayment,
                closing_term_debt=closing_term_debt,
                closing_revolver=revolver_guess,
                closing_total_debt=closing_total_debt,
                closing_cash=closing_cash,
                closing_net_debt=closing_net_debt,
                debt_to_ebitda=closing_total_debt / operating_period.ebitda,
                net_debt_to_ebitda=closing_net_debt / operating_period.ebitda,
                tranches=tranche_periods,
            )
        )
        opening_balances = closing_guess
        opening_revolver = revolver_guess
        opening_cash = closing_cash

    return DebtSchedule(
        company=inputs.company,
        scenario=scenario_name,
        currency=inputs.currency,
        initial_debt=transaction.total_new_debt,
        periods=tuple(periods),
    )
