"""Five-year operating forecast for the LBO model."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .inputs import FORECAST_YEARS, ModelInputs


@dataclass(frozen=True)
class ForecastPeriod:
    year: int
    revenue_growth: float
    revenue: float
    ebitda_margin: float
    ebitda: float
    da_rate: float
    depreciation_and_amortization: float
    ebit: float
    cash_tax_rate: float
    cash_taxes_before_interest: float
    capex_rate: float
    capex: float
    nwc_rate: float
    net_working_capital: float
    change_in_nwc: float
    pre_debt_cash_flow: float

    def to_dict(self) -> dict[str, int | float]:
        return asdict(self)


@dataclass(frozen=True)
class OperatingForecast:
    company: str
    scenario: str
    currency: str
    periods: tuple[ForecastPeriod, ...]

    def to_records(self) -> list[dict[str, int | float]]:
        return [period.to_dict() for period in self.periods]


def build_operating_forecast(inputs: ModelInputs, scenario: str | None = None) -> OperatingForecast:
    """Forecast operations before debt interest and debt repayment.

    Cash taxes are provisionally calculated on positive EBIT. Step 5 will replace
    this line with taxes after debt interest when the debt schedule is integrated.
    """
    scenario_name = scenario or inputs.selected_scenario
    if scenario_name not in inputs.scenarios:
        raise ValueError(f"Unknown scenario: {scenario_name}")

    assumptions = inputs.scenarios[scenario_name]
    prior_revenue = inputs.ltm.revenue
    prior_nwc = inputs.ltm.net_working_capital
    periods: list[ForecastPeriod] = []

    for index, year in enumerate(FORECAST_YEARS):
        revenue_growth = assumptions.revenue_growth[index]
        revenue = prior_revenue * (1 + revenue_growth)
        ebitda_margin = assumptions.ebitda_margin[index]
        ebitda = revenue * ebitda_margin
        depreciation_and_amortization = revenue * inputs.da_rate
        ebit = ebitda - depreciation_and_amortization
        cash_taxes = max(0.0, ebit * inputs.cash_tax_rate)
        capex = revenue * assumptions.capex_rate[index]
        net_working_capital = revenue * assumptions.nwc_rate[index]
        change_in_nwc = net_working_capital - prior_nwc
        pre_debt_cash_flow = ebitda - cash_taxes - capex - change_in_nwc

        periods.append(
            ForecastPeriod(
                year=year,
                revenue_growth=revenue_growth,
                revenue=revenue,
                ebitda_margin=ebitda_margin,
                ebitda=ebitda,
                da_rate=inputs.da_rate,
                depreciation_and_amortization=depreciation_and_amortization,
                ebit=ebit,
                cash_tax_rate=inputs.cash_tax_rate,
                cash_taxes_before_interest=cash_taxes,
                capex_rate=assumptions.capex_rate[index],
                capex=capex,
                nwc_rate=assumptions.nwc_rate[index],
                net_working_capital=net_working_capital,
                change_in_nwc=change_in_nwc,
                pre_debt_cash_flow=pre_debt_cash_flow,
            )
        )
        prior_revenue = revenue
        prior_nwc = net_working_capital

    return OperatingForecast(
        company=inputs.company,
        scenario=scenario_name,
        currency=inputs.currency,
        periods=tuple(periods),
    )
