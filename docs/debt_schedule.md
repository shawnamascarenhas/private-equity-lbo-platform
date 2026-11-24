# Debt Schedule

## Scope

Step 5 integrates the operating forecast and transaction funding into a five-year debt schedule. It calculates interest, taxes after interest, mandatory amortization, optional cash sweeps, revolver activity, closing cash, and leverage.

## Cash-flow waterfall

For each forecast year:

```text
EBITDA
− Cash interest
− Cash taxes after interest
− Capex
− Increase in net working capital
= Cash flow before debt paydown

Cash flow before debt paydown
+ Opening cash above minimum cash
− Mandatory amortization
= Cash available after mandatory amortization
```

If this amount is positive, the model applies the cash-sweep percentage. It repays the revolver first and then repays term-debt tranches in their specified priority order.

If this amount is negative, the model draws the revolver until the minimum cash balance is restored. It raises an error when the required draw exceeds the revolver commitment.

## Interest and circularity

Cash interest is based on average opening and closing debt:

```text
Cash interest = Interest rate × (Opening debt + Closing debt) ÷ 2
```

Closing debt depends on free cash flow, while free cash flow depends on interest. The model resolves this circular relationship using bounded fixed-point iteration with a convergence tolerance. It raises an error rather than returning a partial schedule if convergence fails.

## Taxes

```text
Taxable income = MAX(0, EBIT − Cash interest)
Cash taxes = Taxable income × Cash tax rate
```

This captures the current-period interest tax shield. Tax-loss carryforwards remain outside version 1.

## Base-case schedule

| INR crore | FY2027E | FY2028E | FY2029E | FY2030E | FY2031E |
|---|---:|---:|---:|---:|---:|
| Cash interest | 45.6 | 44.1 | 41.8 | 38.5 | 34.3 |
| Mandatory repayment | 14.8 | 14.8 | 14.8 | 14.8 | 14.8 |
| Optional debt repayment* | 0.0 | 4.1 | 12.6 | 22.4 | 33.2 |
| Closing total debt | 412.1 | 393.2 | 365.8 | 328.6 | 280.5 |
| Closing net leverage | 4.13x | 3.49x | 2.89x | 2.32x | 1.77x |

\*Includes revolver repayment where applicable.

FY2027 cash flow is INR 3.44 crore below mandatory amortization, so the revolver funds the shortfall. It is fully repaid in FY2028. The base case repays INR 143.0 crore of total debt by exit.

## Controls

The module checks:

- operating and debt-schedule scenarios agree;
- debt sources match modeled tranches;
- cash-sweep priorities are unique;
- debt repayment never exceeds an outstanding balance;
- closing cash remains at or above minimum cash;
- revolver draws remain within the commitment;
- annual debt roll-forwards reconcile; and
- iterative calculations converge.

The next step is to calculate exit valuation, sponsor proceeds, MOIC, IRR, and value-creation attribution.
