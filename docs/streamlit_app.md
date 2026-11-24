# Streamlit Application

## Scope

Step 8 connects the complete LBO model to an interactive Streamlit application. The interface uses the validated Excel workbook as its default input and accepts replacement `.xlsx` workbooks with the same schema.

## Dashboard sections

### Overview

- Gross IRR and MOIC
- Sponsor equity and exit proceeds
- Exit net leverage
- Automated investment summary
- Scenario comparison
- Value-creation attribution

### Operating case

- Revenue and EBITDA chart
- Revenue growth and EBITDA margin
- Capex and working-capital investment
- Pre-debt cash flow

### Debt schedule

- Debt-paydown chart
- Net-leverage trend
- Interest and cash taxes
- Mandatory and optional repayments
- Revolver draws
- Closing cash and debt

### Transaction

- Entry uses
- Debt and equity sources
- Sources-and-uses reconciliation

### Sensitivities

- IRR or MOIC selector
- Entry multiple versus exit multiple
- Revenue growth versus exit multiple
- EBITDA margin versus exit multiple
- Initial leverage versus exit multiple
- Revenue growth versus EBITDA margin

### Inputs

- Active scenario
- Current valuation and leverage assumptions
- Operating-assumption changes
- Debt and tax policies

## Interactive controls

The sidebar allows users to change:

- operating scenario;
- entry EBITDA multiple;
- exit EBITDA multiple;
- initial leverage;
- annual revenue-growth assumptions; and
- annual EBITDA-margin assumptions.

Each control reruns the operating forecast, transaction funding, debt schedule, tax calculation, exit valuation, sponsor returns, and displayed sensitivity table.

Dashboard overrides apply only to the current application session. They do not overwrite the uploaded workbook.

## Input workbook

The app loads `outputs/step_02/lbo_input_template.xlsx` by default. Users can upload another workbook through the sidebar. The standard loader applies the same required-sheet, type, range, date, leverage-allocation, and minimum-cash validations used by the command-line model.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
streamlit run app.py
```

Open `http://localhost:8501` in a browser.

## Verification

The application was verified locally for:

- complete initial rendering;
- readable light-theme layout;
- overview metrics and investment summary;
- tab navigation;
- debt-schedule rendering;
- sensitivity heat-map rendering;
- scenario selection and automatic exit-assumption updates; and
- entry-multiple override recalculation.

The financial engine's automated pytest suite continues to pass with the dashboard dependencies installed.
