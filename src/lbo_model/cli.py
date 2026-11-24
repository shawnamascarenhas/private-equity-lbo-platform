"""Command-line interface for generating the operating forecast."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .inputs import SCENARIOS, load_model_inputs
from .operating_model import build_operating_forecast


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a five-year LBO operating forecast")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--scenario", choices=SCENARIOS, help="Override the workbook scenario")
    parser.add_argument("--output", type=Path, help="Optional CSV output path")
    return parser


def main() -> None:
    args = _parser().parse_args()
    inputs = load_model_inputs(args.workbook)
    forecast = build_operating_forecast(inputs, args.scenario)
    records = forecast.to_records()

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        csv_records = [
            {key: round(value, 6) if isinstance(value, float) else value for key, value in record.items()}
            for record in records
        ]
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(csv_records[0]))
            writer.writeheader()
            writer.writerows(csv_records)
        print(f"Wrote {forecast.scenario} forecast to {args.output}")
        return

    print(f"{forecast.company} | {forecast.scenario} | {forecast.currency}")
    print("Year  Revenue  EBITDA  EBITDA margin  Pre-debt cash flow")
    for period in forecast.periods:
        print(
            f"{period.year}  {period.revenue:7.1f}  {period.ebitda:6.1f}  "
            f"{period.ebitda_margin:12.1%}  {period.pre_debt_cash_flow:18.1f}"
        )


if __name__ == "__main__":
    main()
