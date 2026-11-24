"""Command-line interface for exit valuation and sponsor returns."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .inputs import SCENARIOS, load_model_inputs
from .returns import calculate_investment_returns


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Calculate LBO exit valuation, MOIC, and IRR")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--scenario", choices=SCENARIOS, help="Override the workbook scenario")
    parser.add_argument("--output", type=Path, help="Optional CSV output path")
    return parser


def main() -> None:
    args = _parser().parse_args()
    inputs = load_model_inputs(args.workbook)
    result = calculate_investment_returns(inputs, scenario=args.scenario)
    row = result.summary_row()

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        csv_row = {
            key: round(value, 6) if isinstance(value, float) else value
            for key, value in row.items()
        }
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(csv_row))
            writer.writeheader()
            writer.writerow(csv_row)
        print(f"Wrote {result.scenario} investment returns to {args.output}")
        return

    print(f"{result.company} | {result.scenario} | {result.currency}")
    print(f"Exit enterprise value: {result.exit_enterprise_value:,.1f}")
    print(f"Exit net debt:         {result.exit_net_debt:,.1f}")
    print(f"Sponsor proceeds:      {result.sponsor_exit_proceeds:,.1f}")
    print(f"MOIC:                  {result.moic:.2f}x")
    print(f"IRR:                   {result.irr:.1%}")


if __name__ == "__main__":
    main()
