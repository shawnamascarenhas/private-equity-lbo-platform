# Investment Returns

## Scope

Step 6 calculates exit valuation, sponsor proceeds, MOIC, dated IRR, and value-creation attribution for each operating scenario.

## Exit equity bridge

```text
Exit EBITDA × Exit multiple
= Exit enterprise value
− Closing debt
+ Closing cash
= Gross exit equity value
− Selling costs
= Net exit equity value
```

Selling costs are calculated as a percentage of exit enterprise value.

If management rollover is present, sponsor ownership equals sponsor equity divided by total invested equity. Sponsor proceeds equal net exit equity value multiplied by sponsor ownership.

## Return calculations

```text
MOIC = Total sponsor distributions ÷ Total sponsor contributions
IRR = XIRR of all dated sponsor cash flows
```

The return engine stores an explicit schedule of dated sponsor contributions and
distributions. The base case contains the initial equity contribution and exit
proceeds. Optional interim cash flows can represent dividend recapitalizations,
additional equity contributions, partial exits, or management distributions.

## Scenario results

| Scenario | Exit EV | Exit net debt | Sponsor proceeds | MOIC | IRR |
|---|---:|---:|---:|---:|---:|
| Downside | 867.1 | 354.2 | 504.3 | 1.09x | 1.7% |
| Base | 1,437.9 | 254.5 | 1,169.0 | 2.52x | 20.3% |
| Investment | 1,821.3 | 184.5 | 1,618.6 | 3.49x | 28.4% |

Figures are in INR crore except multiples and percentages.

## Base-case value creation

| Driver | INR crore |
|---|---:|
| EBITDA growth at the entry multiple | 590.9 |
| Multiple change | 0.0 |
| Net-debt reduction | 154.0 |
| Less: entry transaction and financing fees | (25.4) |
| Less: exit selling costs | (14.4) |
| **Total equity value creation** | **705.1** |

The base case assumes the same 10.0x entry and exit multiple. Returns therefore come from EBITDA growth and deleveraging rather than multiple expansion.

## Attribution formulas

```text
EBITDA growth value = (Exit EBITDA − Entry EBITDA) × Entry multiple
Multiple change value = Exit EBITDA × (Exit multiple − Entry multiple)
Net-debt reduction = Entry net debt − Exit net debt
```

The attribution reconciles to the increase from total initial equity to net exit equity after subtracting entry fees and exit costs.

## Controls

The module checks:

- operating, debt, and return scenarios agree;
- exit assumptions exist for the selected scenario;
- total initial equity and sponsor equity support valid returns;
- exit equity value is not negative;
- sponsor cash flows include both contributions and distributions;
- interim sponsor cash flows fall strictly inside the holding period;
- the dated cash-flow schedule produces a solvable XIRR; and
- value-creation attribution reconciles to total equity value creation.

The next step is to add scenario orchestration and sensitivity analysis across entry multiple, exit multiple, operating performance, and leverage.
