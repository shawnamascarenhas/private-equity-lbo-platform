"""Load and validate LBO model inputs from the Excel assumption workbook."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Mapping

from openpyxl import load_workbook


FORECAST_YEARS = (2027, 2028, 2029, 2030, 2031)
SCENARIOS = ("Downside", "Base", "Investment")


class InputValidationError(ValueError):
    """Raised when workbook inputs cannot support a reliable model output."""


@dataclass(frozen=True)
class HistoricalPeriod:
    year: int
    revenue: float
    revenue_growth: float | None
    ebitda: float
    ebitda_margin: float
    capex: float
    capex_rate: float
    net_working_capital: float
    nwc_rate: float
    debt: float
    cash: float


@dataclass(frozen=True)
class OperatingScenario:
    name: str
    revenue_growth: tuple[float, ...]
    ebitda_margin: tuple[float, ...]
    capex_rate: tuple[float, ...]
    nwc_rate: tuple[float, ...]


@dataclass(frozen=True)
class TransactionAssumptions:
    entry_multiple: float
    transaction_fee_rate: float
    minimum_cash: float
    initial_leverage: float
    financing_fee_rate: float
    management_rollover: float


@dataclass(frozen=True)
class DebtTranche:
    name: str
    entry_leverage: float
    cash_interest_rate: float
    mandatory_amortization_rate: float
    cash_sweep_priority: int


@dataclass(frozen=True)
class DebtAssumptions:
    tranches: tuple[DebtTranche, ...]
    cash_sweep_rate: float
    minimum_cash: float
    revolver_commitment: float
    revolver_interest_rate: float
    interest_basis: str


@dataclass(frozen=True)
class ExitAssumptions:
    exit_multiple: float
    selling_cost_rate: float
    exit_date: date
    holding_period_years: int


@dataclass(frozen=True)
class ModelInputs:
    company: str
    currency: str
    selected_scenario: str
    entry_date: date
    exit_date: date
    historical: tuple[HistoricalPeriod, ...]
    scenarios: Mapping[str, OperatingScenario]
    transaction: TransactionAssumptions
    debt: DebtAssumptions
    exit_by_scenario: Mapping[str, ExitAssumptions]
    da_rate: float
    cash_tax_rate: float

    @property
    def active_scenario(self) -> OperatingScenario:
        return self.scenarios[self.selected_scenario]

    @property
    def ltm(self) -> HistoricalPeriod:
        return self.historical[-1]


def _number(value: object, field: str, minimum: float | None = None, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputValidationError(f"{field} must be numeric; received {value!r}")
    result = float(value)
    if minimum is not None and result < minimum:
        raise InputValidationError(f"{field} must be at least {minimum}; received {result}")
    if maximum is not None and result > maximum:
        raise InputValidationError(f"{field} must not exceed {maximum}; received {result}")
    return result


def _date(value: object, field: str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raise InputValidationError(f"{field} must be an Excel date; received {value!r}")


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputValidationError(f"{field} must contain text")
    return value.strip()


def _row_numbers(sheet, row: int, start_col: int, count: int, field: str) -> tuple[float, ...]:
    return tuple(
        _number(sheet.cell(row=row, column=start_col + offset).value, f"{field} FY{FORECAST_YEARS[offset]}")
        for offset in range(count)
    )


def load_model_inputs(workbook_path: str | Path) -> ModelInputs:
    """Load the Step 2 workbook and return validated, typed model inputs."""
    path = Path(workbook_path)
    if not path.is_file():
        raise FileNotFoundError(f"Input workbook not found: {path}")

    workbook = load_workbook(path, data_only=True, read_only=True)
    required_sheets = {"Control", "Historical", "Operating Cases", "Transaction", "Debt & Exit"}
    missing_sheets = required_sheets.difference(workbook.sheetnames)
    if missing_sheets:
        raise InputValidationError(f"Missing workbook sheets: {', '.join(sorted(missing_sheets))}")

    control = workbook["Control"]
    historical_sheet = workbook["Historical"]
    operating = workbook["Operating Cases"]
    transaction_sheet = workbook["Transaction"]
    debt_exit = workbook["Debt & Exit"]

    selected_scenario = _text(control["D8"].value, "Selected scenario")
    if selected_scenario not in SCENARIOS:
        raise InputValidationError(
            f"Selected scenario must be one of {', '.join(SCENARIOS)}; received {selected_scenario!r}"
        )

    entry_date = _date(control["D9"].value, "Entry date")
    exit_date = _date(control["D10"].value, "Exit date")
    if exit_date <= entry_date:
        raise InputValidationError("Exit date must be later than entry date")

    historical: list[HistoricalPeriod] = []
    for column, year in zip((4, 5, 6), (2024, 2025, 2026), strict=True):
        growth_value = historical_sheet.cell(row=7, column=column).value
        historical.append(
            HistoricalPeriod(
                year=year,
                revenue=_number(historical_sheet.cell(row=6, column=column).value, f"FY{year} revenue", 0),
                revenue_growth=None if growth_value is None else _number(growth_value, f"FY{year} revenue growth", -1, 10),
                ebitda=_number(historical_sheet.cell(row=8, column=column).value, f"FY{year} EBITDA"),
                ebitda_margin=_number(historical_sheet.cell(row=9, column=column).value, f"FY{year} EBITDA margin", -1, 1),
                capex=_number(historical_sheet.cell(row=10, column=column).value, f"FY{year} capex", 0),
                capex_rate=_number(historical_sheet.cell(row=11, column=column).value, f"FY{year} capex rate", 0, 1),
                net_working_capital=_number(historical_sheet.cell(row=12, column=column).value, f"FY{year} NWC"),
                nwc_rate=_number(historical_sheet.cell(row=13, column=column).value, f"FY{year} NWC rate", -1, 1),
                debt=_number(historical_sheet.cell(row=14, column=column).value, f"FY{year} debt", 0),
                cash=_number(historical_sheet.cell(row=15, column=column).value, f"FY{year} cash", 0),
            )
        )

    scenario_start_rows = {"Downside": 6, "Base": 10, "Investment": 14}
    scenarios = {}
    for name, start_row in scenario_start_rows.items():
        scenarios[name] = OperatingScenario(
            name=name,
            revenue_growth=_row_numbers(operating, start_row, 4, 5, f"{name} revenue growth"),
            ebitda_margin=_row_numbers(operating, start_row + 1, 4, 5, f"{name} EBITDA margin"),
            capex_rate=_row_numbers(operating, start_row + 2, 4, 5, f"{name} capex rate"),
            nwc_rate=_row_numbers(operating, start_row + 3, 4, 5, f"{name} NWC rate"),
        )

    transaction = TransactionAssumptions(
        entry_multiple=_number(transaction_sheet["D7"].value, "Entry multiple", 0),
        transaction_fee_rate=_number(transaction_sheet["D11"].value, "Transaction fee rate", 0, 1),
        minimum_cash=_number(transaction_sheet["D13"].value, "Minimum cash", 0),
        initial_leverage=_number(transaction_sheet["D14"].value, "Initial leverage", 0),
        financing_fee_rate=_number(transaction_sheet["D16"].value, "Financing fee rate", 0, 1),
        management_rollover=_number(transaction_sheet["D19"].value, "Management rollover", 0),
    )

    tranches = tuple(
        DebtTranche(
            name=_text(debt_exit.cell(row=row, column=3).value, f"Debt tranche row {row}"),
            entry_leverage=_number(debt_exit.cell(row=row, column=4).value, "Debt tranche leverage", 0),
            cash_interest_rate=_number(debt_exit.cell(row=row, column=6).value, "Cash interest rate", 0, 1),
            mandatory_amortization_rate=_number(
                debt_exit.cell(row=row, column=7).value, "Mandatory amortization rate", 0, 1
            ),
            cash_sweep_priority=int(_number(debt_exit.cell(row=row, column=9).value, "Cash sweep priority", 1)),
        )
        for row in (7, 8)
    )
    tranche_leverage = sum(tranche.entry_leverage for tranche in tranches)
    if abs(tranche_leverage - transaction.initial_leverage) > 1e-9:
        raise InputValidationError(
            "Debt tranche leverage does not equal transaction initial leverage: "
            f"{tranche_leverage:.2f}x versus {transaction.initial_leverage:.2f}x"
        )

    debt = DebtAssumptions(
        tranches=tranches,
        cash_sweep_rate=_number(debt_exit["D13"].value, "Cash sweep rate", 0, 1),
        minimum_cash=_number(debt_exit["D14"].value, "Debt minimum cash", 0),
        revolver_commitment=_number(debt_exit["D15"].value, "Revolver commitment", 0),
        revolver_interest_rate=_number(debt_exit["D17"].value, "Revolver interest rate", 0, 1),
        interest_basis=_text(debt_exit["D16"].value, "Interest basis"),
    )
    if abs(debt.minimum_cash - transaction.minimum_cash) > 1e-9:
        raise InputValidationError("Debt and transaction minimum cash assumptions do not agree")

    exit_by_scenario = {}
    for row, name in zip((21, 22, 23), SCENARIOS, strict=True):
        workbook_name = _text(debt_exit.cell(row=row, column=3).value, f"Exit scenario row {row}")
        if workbook_name != name:
            raise InputValidationError(f"Expected exit scenario {name!r}; received {workbook_name!r}")
        scenario_exit_date = _date(debt_exit.cell(row=row, column=6).value, f"{name} exit date")
        exit_by_scenario[name] = ExitAssumptions(
            exit_multiple=_number(debt_exit.cell(row=row, column=4).value, f"{name} exit multiple", 0),
            selling_cost_rate=_number(debt_exit.cell(row=row, column=5).value, f"{name} selling cost rate", 0, 1),
            exit_date=scenario_exit_date,
            holding_period_years=int(_number(debt_exit.cell(row=row, column=7).value, f"{name} holding period", 1)),
        )
        if scenario_exit_date != exit_date:
            raise InputValidationError(f"{name} exit date does not match the Control sheet")

    da_rate = _number(operating["D29"].value, "D&A rate", 0, 1)
    cash_tax_rate = _number(operating["D30"].value, "Cash tax rate", 0, 1)

    return ModelInputs(
        company=_text(control["D6"].value, "Company"),
        currency=_text(control["D7"].value, "Currency"),
        selected_scenario=selected_scenario,
        entry_date=entry_date,
        exit_date=exit_date,
        historical=tuple(historical),
        scenarios=scenarios,
        transaction=transaction,
        debt=debt,
        exit_by_scenario=exit_by_scenario,
        da_rate=da_rate,
        cash_tax_rate=cash_tax_rate,
    )
