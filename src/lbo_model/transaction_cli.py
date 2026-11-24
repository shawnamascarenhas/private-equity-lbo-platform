"""Command-line interface for entry valuation and sources and uses."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .inputs import load_model_inputs
from .sources_uses import build_sources_and_uses


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Calculate LBO entry valuation and sources and uses")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--output", type=Path, help="Optional CSV output path")
    return parser


def main() -> None:
    args = _parser().parse_args()
    result = build_sources_and_uses(load_model_inputs(args.workbook))

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "section": row["section"],
                "item": row["item"],
                "amount": round(float(row["amount"]), 6),
            }
            for row in result.rows()
        ]
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=("section", "item", "amount"))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote sources and uses to {args.output}")
        return

    print(f"Entry enterprise value: {result.entry_enterprise_value:,.1f} {result.currency}")
    print(f"Total uses:            {result.total_uses:,.1f} {result.currency}")
    print(f"Total new debt:        {result.total_new_debt:,.1f} {result.currency}")
    print(f"Sponsor equity:        {result.sponsor_equity:,.1f} {result.currency}")
    print(f"Sponsor equity share:  {result.sponsor_equity_percentage:.1%}")
    print(f"Sources / uses check:  {result.sources_uses_check:,.1f} {result.currency}")


if __name__ == "__main__":
    main()
