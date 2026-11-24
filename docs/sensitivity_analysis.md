# Scenario and Sensitivity Analysis

## Scope

Step 7 adds one-command scenario orchestration and five fully recalculated underwriting sensitivity tables. Each sensitivity cell reruns the operating forecast, sources and uses, debt schedule, taxes, exit valuation, and sponsor returns.

The engine can return IRR, MOIC, net exit equity value, or closing gross debt. The
dashboard formats returns as percentages or multiples and balance-sheet outputs in
INR crore.

## Scenario summary

| Scenario | Exit EBITDA | Exit net debt | MOIC | IRR |
|---|---:|---:|---:|---:|
| Downside | 102.0 | 354.2 | 1.09x | 1.7% |
| Base | 143.8 | 254.5 | 2.52x | 20.3% |
| Investment | 173.5 | 184.5 | 3.49x | 28.4% |

Figures are in INR crore except multiples and percentages.

## Standard sensitivity tables

The standard output contains 5x5 tables for:

1. Entry multiple versus exit multiple
2. Revenue-growth change versus exit multiple
3. EBITDA-margin change versus exit multiple
4. Initial leverage versus exit multiple
5. Revenue-growth change versus EBITDA-margin change

Each table can be generated for IRR, MOIC, net exit equity value, or closing debt.

## Base-case entry and exit multiple sensitivity

The following table shows IRR:

| Entry / Exit | 8.0x | 9.0x | 10.0x | 11.0x | 12.0x |
|---|---:|---:|---:|---:|---:|
| 8.0x | 24.9% | 28.7% | 32.0% | 35.1% | 37.9% |
| 9.0x | 18.5% | 22.1% | 25.3% | 28.3% | 30.9% |
| 10.0x | 13.8% | 17.2% | **20.3%** | 23.1% | 25.6% |
| 11.0x | 9.9% | 13.3% | 16.3% | 19.0% | 21.4% |
| 12.0x | 6.8% | 10.0% | 12.9% | 15.5% | 17.9% |

The center cell matches the base-case return output.

## Driver conventions

### Revenue growth

The selected change is added to every annual revenue-growth assumption in the chosen scenario. For example, a negative 2% change reduces a 10% assumption to 8%.

### EBITDA margin

The selected change is added to every annual EBITDA-margin assumption in the chosen scenario.

### Leverage

Changing total leverage scales each modeled debt tranche proportionally. The baseline 3.5x senior and 1.5x subordinated structure therefore retains its 70% / 30% allocation.

### Entry and exit multiples

Entry multiple changes recalculate enterprise value, transaction fees, total uses, and sponsor equity. Exit multiple changes recalculate exit enterprise value, selling costs, sponsor proceeds, and returns.

## Validation

Automated tests verify:

- all three scenarios run through the complete model;
- five standard 5x5 tables are produced;
- the central entry/exit cell matches the base case;
- higher exit multiples increase returns;
- higher entry multiples reduce returns;
- stronger growth and margin assumptions increase returns; and
- higher leverage increases base-case equity IRR across the tested range.

The next step is to build the Streamlit interface and connect the inputs, scenarios, transaction outputs, operating forecast, debt schedule, returns, and sensitivity tables into one application.
