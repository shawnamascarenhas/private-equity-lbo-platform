# Sources and Uses

## Scope

Step 4 calculates entry valuation, acquisition uses, financing sources, and the sponsor's initial equity contribution.

The module derives every amount from validated workbook inputs. It does not depend on cached transaction formulas in Excel.

## Transaction convention

The acquisition is modeled on a cash-free, debt-free basis:

```text
Entry enterprise value = LTM EBITDA × Entry multiple
Equity purchase price = Entry enterprise value − Existing debt
```

Existing debt is deducted when calculating the equity purchase price and then included as a separate refinancing use. These two amounts therefore recombine to enterprise value in total uses.

## Uses

```text
Equity purchase price
+ Existing debt refinanced
+ Transaction fees
+ Minimum cash funded
+ Financing fees
= Total uses
```

Transaction fees are calculated as a percentage of entry enterprise value. Financing fees are calculated as a percentage of new debt.

## Sources

```text
Senior term loan
+ Subordinated debt
+ Management rollover
+ Sponsor equity
= Total sources
```

Debt funding is calculated separately for each tranche using its entry leverage. Sponsor equity is the balancing source.

## Base transaction

| INR crore | Amount |
|---|---:|
| Entry enterprise value | 847.0 |
| Equity purchase price | 737.0 |
| Existing debt refinanced | 110.0 |
| Transaction fees | 16.9 |
| Minimum cash funded | 15.0 |
| Financing fees | 8.5 |
| **Total uses** | **887.4** |
| Senior term loan | 296.5 |
| Subordinated debt | 127.1 |
| Management rollover | 0.0 |
| Sponsor equity | 463.9 |
| **Total sources** | **887.4** |

Sponsor equity represents 52.3% of total transaction funding.

## Controls

The module rejects a transaction when:

- entry enterprise value is below existing debt;
- debt-tranche funding differs from total transaction leverage;
- debt and management rollover would produce negative sponsor equity; or
- total sources and total uses differ by more than the reconciliation tolerance.

Automated tests verify the valuation bridge, individual uses, tranche funding, sponsor-equity calculation, reconciliation, and entry-multiple sensitivity.

The next step is to build the five-year debt schedule, calculate interest after repayment, and integrate cash taxes with the capital structure.
