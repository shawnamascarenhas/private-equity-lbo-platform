# Release Notes

## Version 1.0.0

This is the first complete portfolio release of the Private Equity LBO Investment Analysis Platform.

### Financial-model features

- Three years of synthetic historical financials
- Five-year operating forecast
- Downside, base, and investment cases
- Cash-free, debt-free entry valuation
- Formula-driven sources and uses
- Senior and subordinated debt tranches
- Average-balance interest
- Mandatory amortization and cash sweeps
- Minimum cash and revolver support
- Taxes after interest
- Exit valuation and sponsor proceeds
- Dated gross IRR and MOIC
- Value-creation attribution
- Ten standard IRR and MOIC sensitivity outputs

### Application features

- Excel workbook upload
- Interactive underwriting overrides
- Investment-summary dashboard
- Operating and debt charts
- Scenario comparison
- Transaction tables
- Sensitivity heat maps

### Engineering and controls

- Modular Python calculation engine
- Typed immutable financial objects
- 46 automated pytest cases
- 23 independent validation controls
- Streamlit smoke test
- GitHub Actions workflow
- Docker packaging
- Reproducible release archive and checksum

### Baseline result

The base case produces a 2.52x gross MOIC and 20.3% gross IRR over five years. Exit net leverage falls to 1.77x. The case assumes no entry-to-exit multiple expansion.

### Known limitations

Version 1.0.0 does not model tax-loss carryforwards, PIK interest, floating-rate curves, covenants, dividend recapitalizations, purchase accounting, interim sponsor distributions, or sub-annual periods.

The company and financial data are fictional. This project is intended for education and portfolio demonstration, not investment advice.
