# Model Validation

Run the complete check from the project directory with
`./scripts/verify_project.sh`. The script automatically selects `.venv/bin/python`
when the local virtual environment exists and uses the same interpreter for
compilation, tests, model controls, and the Streamlit health check.

## Scope

Step 9 adds end-to-end controls that run across the input workbook, transaction funding, operating cases, debt schedules, returns, and sensitivity tables.

## Automated test coverage

The test suite covers:

- workbook parsing and input validation;
- historical and scenario data;
- operating-forecast calculations;
- sources-and-uses reconciliation;
- debt roll-forwards and average-balance interest;
- cash taxes after interest;
- mandatory amortization, cash sweeps, and revolver activity;
- exit valuation, MOIC, and dated IRR;
- value-creation attribution;
- scenario ordering;
- sensitivity dimensions, directionality, and center points; and
- complete downside, base, and investment-case execution.

## Validation report

Run:

```bash
python scripts/validate_model.py \
  outputs/step_02/lbo_input_template.xlsx \
  --output outputs/step_09/validation_report.json
```

The report checks:

- sources equal uses;
- debt allocation equals transaction leverage;
- annual debt roll-forwards reconcile in every scenario;
- minimum cash is preserved;
- debt balances remain non-negative;
- returns are finite;
- value-creation attribution reconciles;
- base-case IRR and MOIC meet underwriting hurdles;
- downside MOIC preserves capital;
- base-case exit leverage is below 3.0x; and
- IRR and MOIC sensitivity center points equal the base case.

Any failed check produces a non-zero process exit code.

## One-command verification

After activating the virtual environment:

```bash
./scripts/verify_project.sh
```

This command compiles the Python files, runs the full test suite, creates the validation report, starts Streamlit, checks its health endpoint, and shuts it down.
