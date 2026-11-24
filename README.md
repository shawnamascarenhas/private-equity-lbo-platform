# Private Equity / LBO Investment Analysis Platform

A Python-based leveraged buyout platform for evaluating a private-equity investment from entry through exit. It forecasts operating performance, models debt repayment, calculates sponsor returns, runs scenarios and sensitivities, and presents the investment case in an interactive Streamlit application.

## Current status

- Step 1: baseline investment case defined in [`docs/investment_case.md`](docs/investment_case.md)
- Step 2: structured input workbook and validation rules completed in [`docs/input_structure.md`](docs/input_structure.md)
- Step 3: validated Python input loader and five-year operating forecast completed in [`docs/operating_forecast.md`](docs/operating_forecast.md)
- Step 4: entry valuation and sources-and-uses module completed in [`docs/sources_and_uses.md`](docs/sources_and_uses.md)
- Step 5: integrated debt, interest, tax, cash-sweep, and revolver schedule completed in [`docs/debt_schedule.md`](docs/debt_schedule.md)
- Step 6: exit valuation, sponsor returns, and value-creation attribution completed in [`docs/investment_returns.md`](docs/investment_returns.md)
- Step 7: scenario orchestration and fully recalculated sensitivity tables completed in [`docs/sensitivity_analysis.md`](docs/sensitivity_analysis.md)
- Step 8: integrated Streamlit application completed in [`docs/streamlit_app.md`](docs/streamlit_app.md)
- Step 9: end-to-end validation, CI, and deployment packaging completed in [`docs/model_validation.md`](docs/model_validation.md) and [`docs/deployment.md`](docs/deployment.md)
- Step 11: portfolio case study and interview materials completed in [`docs/portfolio_case_study.md`](docs/portfolio_case_study.md) and [`docs/interview_guide.md`](docs/interview_guide.md)
- Step 12: versioned release archive and checksum completed through [`scripts/build_release.sh`](scripts/build_release.sh)

Step 10—external publication—remains pending until a GitHub or hosting destination is selected.

The current Excel input template is saved in `outputs/step_02/lbo_input_template.xlsx`.

The current base-case forecast is saved in `outputs/step_03/base_case_operating_forecast.csv`.

The current transaction funding output is saved in `outputs/step_04/sources_and_uses.csv`.

The current debt schedule is saved in `outputs/step_05/base_case_debt_schedule.csv`.

The current return output is saved in `outputs/step_06/base_case_returns.csv`.

Scenario and sensitivity outputs are saved in `outputs/step_07/`.

The latest model-validation report is saved in `outputs/step_09/validation_report.json`.

Portfolio screenshots are saved in `assets/screenshots/`.

The distributable release bundle is saved in `dist/`.

## Investment result

The base case generates a **2.52x gross MOIC** and **20.3% gross IRR** over five years. Exit net leverage declines to **1.77x**, and the case assumes no entry-to-exit multiple expansion. Returns are driven by EBITDA growth and debt paydown.

## Run the operating forecast

```bash
python -m pip install -e .
lbo-forecast outputs/step_02/lbo_input_template.xlsx --scenario Base
```

To save the forecast:

```bash
lbo-forecast outputs/step_02/lbo_input_template.xlsx \
  --scenario Base \
  --output outputs/step_03/base_case_operating_forecast.csv
```

## Run tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

For a complete model and application check:

```bash
./scripts/verify_project.sh
```

The verification script automatically uses the project's `.venv` when present,
so the environment does not need to be activated first.

## Run sources and uses

```bash
lbo-sources-uses outputs/step_02/lbo_input_template.xlsx
```

## Run the debt schedule

```bash
lbo-debt-schedule outputs/step_02/lbo_input_template.xlsx --scenario Base
```

## Run investment returns

```bash
lbo-returns outputs/step_02/lbo_input_template.xlsx --scenario Base
```

## Run sensitivity analysis

```bash
lbo-sensitivities outputs/step_02/lbo_input_template.xlsx \
  --scenario Base \
  --metric irr \
  --output-dir outputs/step_07
```

Supported metrics are `irr`, `moic`, `exit_equity`, and `closing_debt`.

## Run the application

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
streamlit run app.py
```

Then open `http://localhost:8501`.

## Build a release bundle

```bash
./scripts/build_release.sh
```

## Baseline case

- Target: Meridian Consumer Packaging Pvt. Ltd. (fictional)
- Currency: INR crore
- Entry date: 31 March 2026
- Holding period: five years
- Entry valuation: 10.0x LTM EBITDA
- Initial leverage: 5.0x LTM EBITDA
- Exit date: 31 March 2031
- Base-case exit multiple: 10.0x EBITDA
- Primary return drivers: EBITDA growth and debt paydown

## Build sequence

1. Define the investment case
2. Design the input structure
3. Build the operating forecast
4. Build sources and uses
5. Build the debt schedule
6. Calculate entry valuation and sponsor returns
7. Add scenarios and sensitivity analysis
8. Build the Streamlit dashboard
9. Test, document, and deploy

> This project uses a fictional company and synthetic data for educational and portfolio purposes. It is not investment advice.
