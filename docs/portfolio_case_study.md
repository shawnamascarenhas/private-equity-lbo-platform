# Portfolio Case Study

## Private Equity LBO Investment Analysis Platform

### Project objective

Build an auditable leveraged-buyout platform that translates private-equity underwriting assumptions into operating forecasts, debt schedules, sponsor returns, scenarios, and sensitivities.

The project combines financial modeling with production-oriented Python engineering. It uses an Excel input workbook for familiar analyst workflows and a Streamlit application for interactive investment analysis.

## Investment case

Meridian Consumer Packaging Pvt. Ltd. is a fictional Indian manufacturer serving consumer-staples, pharmaceutical, and personal-care customers. The synthetic transaction assumes:

- INR 84.7 crore of LTM EBITDA;
- a 10.0x entry multiple;
- 5.0x initial leverage;
- a five-year holding period;
- a 10.0x base-case exit multiple; and
- no interim sponsor distributions.

The underwriting thesis focuses on organic growth, margin improvement, disciplined reinvestment, and debt paydown. The base case deliberately assumes no multiple expansion.

## Model architecture

```text
Excel inputs
    ↓
Validated Python data classes
    ↓
Operating forecast
    ↓
Sources and uses
    ↓
Debt, interest, tax, and cash schedule
    ↓
Exit valuation and sponsor returns
    ↓
Scenarios and sensitivity analysis
    ↓
Streamlit investment dashboard
```

The financial engine is separate from the user interface. Each calculation module can be run and tested independently.

## Key modeling decisions

### Cash-free, debt-free acquisition

The equity purchase price equals enterprise value less existing debt. Existing debt is refinanced as a separate transaction use.

### Average-balance interest

Interest uses average opening and closing debt balances. Because closing debt depends on free cash flow and free cash flow depends on interest, the model solves the circular relationship using bounded iteration.

### Debt waterfall

The model applies mandatory amortization first. It then uses 75% of cash above the minimum balance to repay the revolver and term-debt tranches in priority order. Funding shortfalls draw the revolver, subject to its commitment.

### Dated sponsor returns

MOIC equals sponsor proceeds divided by initial sponsor equity. IRR uses the actual number of days between entry and exit.

### Fully recalculated sensitivities

Sensitivity cells rerun the complete model. They do not apply shortcuts to the final IRR or MOIC.

## Base-case results

| Metric | Result |
|---|---:|
| Entry enterprise value | INR 847.0 crore |
| Sponsor equity | INR 463.9 crore |
| Exit EBITDA | INR 143.8 crore |
| Exit enterprise value | INR 1,437.9 crore |
| Exit net debt | INR 254.5 crore |
| Sponsor proceeds | INR 1,169.0 crore |
| Gross MOIC | 2.52x |
| Gross IRR | 20.3% |
| Exit net leverage | 1.77x |

## Scenario results

| Scenario | MOIC | IRR |
|---|---:|---:|
| Downside | 1.09x | 1.7% |
| Base | 2.52x | 20.3% |
| Investment | 3.49x | 28.4% |

The downside case preserves invested capital but misses the return hurdle substantially. This indicates that the investment depends on operating execution even though it does not depend on multiple expansion.

## Value-creation attribution

Base-case equity value creation is approximately INR 705.1 crore:

- INR 590.9 crore from EBITDA growth;
- INR 154.0 crore from net-debt reduction;
- zero from multiple expansion;
- less INR 25.4 crore of entry fees; and
- less INR 14.4 crore of exit costs.

## Technical implementation

- Python 3.11
- openpyxl for Excel ingestion
- immutable data classes for financial inputs and outputs
- Streamlit for the application
- Plotly for charts and heat maps
- pytest for automated tests
- Docker for container packaging
- GitHub Actions for continuous integration

## Validation

The project includes:

- 46 automated pytest cases;
- 23 independent model controls;
- scenario-level debt and cash validation;
- sources-and-uses reconciliation;
- value-creation attribution reconciliation;
- sensitivity directionality tests; and
- a live Streamlit health check.

## Limitations and next improvements

Version 1 does not include:

- tax-loss carryforwards;
- PIK interest;
- floating-rate debt and interest-rate curves;
- covenant calculations;
- dividend recapitalizations;
- interim sponsor distributions;
- purchase-accounting adjustments; or
- monthly and quarterly periods.

These are deliberate scope choices. The current version emphasizes transparent core LBO mechanics rather than unnecessary complexity.

## What the project demonstrates

- Private-equity investment judgment
- LBO and capital-structure modeling
- Valuation and return analysis
- Scenario design and downside thinking
- Python software architecture
- Testing and financial-model controls
- Interactive data-product development
