# Private Equity / LBO Investment Analysis Platform

[![CI](https://github.com/shawnamascarenhas/private-equity-lbo-platform/actions/workflows/test.yml/badge.svg)](https://github.com/shawnamascarenhas/private-equity-lbo-platform/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40%2B-FF4B4B?logo=streamlit&logoColor=white)
![Version](https://img.shields.io/badge/version-1.0.0-17365D)

A Python-based leveraged buyout platform for evaluating a private-equity investment from entry through exit. It forecasts operating performance, models debt repayment, calculates sponsor returns, runs scenarios and sensitivities, and presents the investment case in an interactive Streamlit application.

## Highlights

- Integrated five-year operating forecast, sources and uses, and multi-tranche debt schedule
- Average-balance interest, mandatory amortization, revolver mechanics, and cash sweeps
- Downside, base, and investment cases driven by a single scenario selector
- Gross MOIC and actual-date XIRR using a generalized sponsor cash-flow schedule
- Five two-dimensional sensitivity tables supporting IRR, MOIC, exit equity, and closing debt
- Value-creation attribution across EBITDA growth, multiple change, and deleveraging
- Interactive Streamlit dashboard plus Excel input and CSV output files
- 46 automated pytest cases, 23 financial controls, and GitHub Actions CI

![LBO dashboard overview](assets/screenshots/overview.jpg)

## Project status

Version **1.0.0** is complete, validated, published on GitHub, and ready for Streamlit deployment. See the [portfolio case study](docs/portfolio_case_study.md), [model validation](docs/model_validation.md), and [deployment guide](docs/deployment.md).

## Investment result

The base case generates a **2.52x gross MOIC** and **20.3% gross IRR** over five years. Exit net leverage declines to **1.77x**, and the case assumes no entry-to-exit multiple expansion. Returns are driven by EBITDA growth and debt paydown.

## Quick start

```bash
git clone https://github.com/shawnamascarenhas/private-equity-lbo-platform.git
cd private-equity-lbo-platform
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
streamlit run app.py
```

Open `http://localhost:8501`. Windows users can activate the environment with `.venv\Scripts\activate`.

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

The verification script automatically uses the project's `.venv` when present and
loads the local `src` package, so the environment does not need to be activated first.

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

## Key outputs

- Excel input model: [`outputs/step_02/lbo_input_template.xlsx`](outputs/step_02/lbo_input_template.xlsx)
- Operating forecast: [`outputs/step_03/base_case_operating_forecast.csv`](outputs/step_03/base_case_operating_forecast.csv)
- Sources and uses: [`outputs/step_04/sources_and_uses.csv`](outputs/step_04/sources_and_uses.csv)
- Debt schedule: [`outputs/step_05/base_case_debt_schedule.csv`](outputs/step_05/base_case_debt_schedule.csv)
- Investment returns: [`outputs/step_06/base_case_returns.csv`](outputs/step_06/base_case_returns.csv)
- Sensitivities and scenarios: [`outputs/step_07`](outputs/step_07)
- Validation report: [`outputs/step_09/validation_report.json`](outputs/step_09/validation_report.json)
- Versioned release: [`dist/lbo-investment-platform-v1.0.0.zip`](dist/lbo-investment-platform-v1.0.0.zip)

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
