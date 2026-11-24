# Input Structure

## Purpose

The Step 2 workbook converts the baseline investment case into structured model inputs. It separates editable assumptions from formulas, constrains common input errors, and gives the future Python engine stable sheet and field identifiers.

## Workbook structure

| Sheet | Purpose |
|---|---|
| Control | Company metadata, entry and exit dates, and the active scenario selector |
| Historical | Three years of revenue, EBITDA, capex, working capital, debt, and cash |
| Operating Cases | Annual forecast drivers for downside, base, and investment cases |
| Transaction | Entry valuation and formula-driven sources and uses |
| Debt & Exit | Debt tranches, repayment policies, and scenario-specific exit assumptions |
| Data Dictionary | Input IDs, locations, types, units, permitted ranges, and definitions |

## Input conventions

- Yellow cells with blue text are editable inputs.
- Green cells contain formulas or links and should not be overwritten.
- Percentages are stored as decimal values; for example, 10% is stored as `0.10`.
- Multiples are stored as numeric values; for example, 5.0x is stored as `5.0`.
- Currency values are stored in INR crore.
- Dates are stored as typed Excel dates.
- Scenario names are limited to `Downside`, `Base`, and `Investment`.

## Validation design

The workbook applies validation to:

- scenario selection;
- historical values;
- forecast growth, margin, capex, and working-capital rates;
- entry and exit multiples;
- transaction and financing fee rates;
- leverage and debt allocation;
- interest and amortization rates;
- cash-sweep percentages; and
- debt repayment priority.
- revolver interest rate.

The transaction sheet independently calculates total sources and total uses. A non-zero sources-and-uses check is highlighted as an error.

## Formula-driven fields

The workbook calculates or links:

- LTM EBITDA;
- entry enterprise value;
- equity purchase price;
- transaction fees;
- new debt raised;
- financing fees;
- total uses;
- sponsor equity;
- sources-and-uses check;
- debt amounts by tranche;
- total debt leverage and amount;
- selected-case operating assumptions; and
- holding period.

## Interface for the Python model

The operating model should read inputs using the stable field names in the `Input ID` columns and Data Dictionary. It should not depend on formatted display strings.

The initial loader will return five logical objects:

```text
model_control
historical_financials
operating_scenarios
transaction_assumptions
debt_and_exit_assumptions
```

Each loader should validate required values, numeric types, permitted ranges, scenario completeness, and consistency between transaction leverage and debt-tranche leverage before any forecast is calculated.

## Step 2 completion criteria

- [x] Historical input structure created
- [x] Transaction input structure created
- [x] Period-specific scenario structure created
- [x] Debt and exit input structure created
- [x] Stable input identifiers documented
- [x] Excel data validation applied
- [x] Sources-and-uses check created
- [x] Selected-case formulas linked to one scenario control
- [x] Workbook visually reviewed
- [x] Formula-error scan completed

The next step is to build the five-year operating forecast and a Python loader for this workbook.
