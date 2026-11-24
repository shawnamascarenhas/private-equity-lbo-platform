# Interview Guide

## 90-second project explanation

I built a Python-based LBO underwriting platform around a fictional Indian packaging company. The model begins with an Excel assumption workbook, validates the inputs, forecasts five years of operating performance, and calculates sources and uses. It then models two debt tranches, average-balance interest, taxes after interest, mandatory amortization, cash sweeps, and revolver draws.

At exit, the platform calculates sponsor proceeds, MOIC, dated IRR, and value-creation attribution. It also runs downside, base, and investment cases and produces fully recalculated sensitivity tables. I separated the financial engine from the Streamlit interface so every calculation could be tested independently.

The base case produces a 2.52x gross MOIC and 20.3% gross IRR without multiple expansion. Most value creation comes from EBITDA growth, followed by debt paydown. The downside case preserves capital at 1.09x but produces only a 1.7% IRR, highlighting the importance of operating execution.

## What was technically difficult?

The hardest part was the circular relationship between interest expense, taxes, free cash flow, debt repayment, and closing debt. I calculated interest on average balances and solved the circularity with bounded fixed-point iteration. I also added explicit convergence, minimum-cash, debt-balance, and revolver-limit controls.

## Why use Excel inputs with a Python engine?

Excel is familiar to finance professionals and makes assumptions easy to review. Python provides stronger validation, modular calculations, repeatable scenarios, automated testing, and an interactive application. The combination preserves an analyst-friendly workflow without putting the entire model in fragile spreadsheet formulas.

## What drives the base-case return?

The base case assumes a 10.0x entry and exit multiple, so there is no multiple-expansion benefit. Approximately INR 590.9 crore of value comes from EBITDA growth and INR 154.0 crore comes from net-debt reduction. Entry and exit costs reduce value creation by about INR 39.8 crore.

## What does the downside case show?

The downside case falls to 1.09x MOIC and 1.7% IRR. Capital is preserved, but the return is far below the hurdle. The result shows that the deal is exposed to lower growth, margin pressure, weaker deleveraging, and multiple contraction.

## Why calculate sensitivities by rerunning the model?

Changing growth, margins, leverage, or valuation affects several linked schedules. Adjusting only the final return would ignore changes in fees, sponsor equity, interest, taxes, debt paydown, and exit proceeds. Each sensitivity cell therefore reruns the entire model.

## What would you add next?

The most useful extensions would be floating-rate debt, covenant testing, tax-loss carryforwards, dividend recapitalizations, and interim sponsor cash flows. For a more detailed underwriting case, I would add customer-level revenue drivers and operational initiatives rather than simply increasing the model's mechanical complexity.

## Resume bullets

- Built a Python and Streamlit LBO underwriting platform covering five-year operating forecasts, sources and uses, multi-tranche debt schedules, cash sweeps, exit valuation, MOIC, IRR, and value-creation attribution.
- Developed downside, base, and investment cases plus fully recalculated 5x5 sensitivities for valuation, growth, margins, and leverage; base case generated 2.52x MOIC and 20.3% gross IRR without multiple expansion.
- Implemented 46 automated pytest cases and 23 model controls covering debt roll-forwards, minimum cash, revolver capacity, return attribution, scenario execution, and sensitivity consistency.

## Likely follow-up questions

### Why is the FY2027 revolver drawn?

First-year cash flow after interest and taxes is slightly below mandatory amortization. The model draws INR 3.44 crore to preserve minimum cash and repays it in FY2028.

### Why is the downside IRR so low if MOIC remains above 1.0x?

A 1.09x return over five years represents very limited annual compounding. Capital preservation alone is insufficient for a private-equity return hurdle.

### Does higher leverage always improve returns?

No. It improves equity returns only while the lower equity contribution outweighs higher interest, reduced cash flow, refinancing risk, and potential distress. The tested base-case range is monotonic, but the model does not assume that relationship holds indefinitely.

### Is the output investment advice?

No. The company and data are fictional, and the platform is an educational portfolio project.
