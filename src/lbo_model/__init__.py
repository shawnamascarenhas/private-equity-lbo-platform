"""Core calculation engine for the LBO investment platform."""

from .inputs import InputValidationError, ModelInputs, load_model_inputs
from .debt_schedule import DebtSchedule, DebtScheduleError, build_debt_schedule
from .operating_model import ForecastPeriod, OperatingForecast, build_operating_forecast
from .sources_uses import SourcesAndUses, TransactionModelError, build_sources_and_uses
from .returns import (
    InvestmentReturns,
    ReturnsModelError,
    SponsorCashFlow,
    calculate_investment_returns,
    calculate_sponsor_returns,
)
from .sensitivity import (
    SensitivityTable,
    apply_underwriting_overrides,
    build_standard_sensitivities,
    run_scenarios,
)

__all__ = [
    "ForecastPeriod",
    "DebtSchedule",
    "DebtScheduleError",
    "InputValidationError",
    "ModelInputs",
    "OperatingForecast",
    "InvestmentReturns",
    "SponsorCashFlow",
    "SourcesAndUses",
    "SensitivityTable",
    "TransactionModelError",
    "ReturnsModelError",
    "build_operating_forecast",
    "build_debt_schedule",
    "build_sources_and_uses",
    "calculate_investment_returns",
    "calculate_sponsor_returns",
    "build_standard_sensitivities",
    "apply_underwriting_overrides",
    "run_scenarios",
    "load_model_inputs",
]
