# Operating Forecast

## Scope

Step 3 adds a validated Python loader and a five-year operating forecast for FY2027E through FY2031E.

The model calculates:

- revenue;
- EBITDA and EBITDA margin;
- depreciation and amortization;
- EBIT;
- provisional cash taxes before debt interest;
- capex;
- net working capital;
- change in net working capital; and
- pre-debt cash flow.

## Calculation sequence

For each forecast year:

```text
Revenue = Prior-year revenue × (1 + Revenue growth)
EBITDA = Revenue × EBITDA margin
D&A = Revenue × D&A rate
EBIT = EBITDA − D&A
Provisional cash taxes = MAX(0, EBIT × Cash tax rate)
Capex = Revenue × Capex rate
NWC = Revenue × NWC rate
Change in NWC = Current-year NWC − Prior-year NWC
Pre-debt cash flow = EBITDA − Provisional cash taxes − Capex − Change in NWC
```

## Tax convention

The standalone operating forecast calculates taxes on positive EBIT before interest. The integrated debt schedule replaces this provisional amount with cash taxes after deductible debt interest.

Tax losses carried forward are not modeled in version 1.

## Workbook loader

The loader converts Excel inputs into typed, immutable Python data classes. It validates:

- required worksheets;
- required text, numeric, and date values;
- scenario names;
- entry and exit date order;
- rate boundaries;
- debt-tranche leverage against transaction leverage;
- minimum cash consistency; and
- exit assumptions for every scenario.

Operating assumptions are read directly from the selected scenario block. The loader does not rely on cached selected-case formulas, so changing the scenario control remains reliable across spreadsheet engines.

## Base-case output

| INR crore | FY2027E | FY2028E | FY2029E | FY2030E | FY2031E |
|---|---:|---:|---:|---:|---:|
| Revenue | 582.1 | 634.5 | 685.3 | 733.2 | 777.2 |
| EBITDA | 96.0 | 107.9 | 119.9 | 132.0 | 143.8 |
| EBITDA margin | 16.5% | 17.0% | 17.5% | 18.0% | 18.5% |
| Pre-debt cash flow | 45.6 | 53.4 | 61.6 | 69.4 | 77.3 |

## Validation coverage

Automated tests verify:

- workbook controls and historical values load correctly;
- common forecast assumptions load correctly;
- debt allocations reconcile;
- five forecast periods are produced;
- first-year calculations agree with independent expected values;
- downside, base, and investment cases rank logically; and
- EBIT and pre-debt cash-flow identities reconcile in every year.

The next step is to build a standalone sources-and-uses module and connect it to the validated transaction assumptions.
