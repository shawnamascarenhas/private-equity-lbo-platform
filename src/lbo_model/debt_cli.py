"""Command-line interface for the integrated debt schedule."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .debt_schedule import build_debt_schedule
from .inputs import SCENARIOS, load_model_inputs


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate the five-year LBO debt schedule")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--scenario", choices=SCENARIOS, help="Override the workbook scenario")
    parser.add_argument("--output", type=Path, help="Optional CSV output path")
    return parser


def main() -> None:
    args = _parser().parse_args()
    inputs = load_model_inputs(args.workbook)
    schedule = build_debt_schedule(inputs, scenario=args.scenario)
    rows = schedule.summary_rows()

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        csv_rows = [
            {key: round(value, 6) if isinstance(value, float) else value for key, value in row.items()}
            for row in rows
        ]
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(csv_rows[0]))
            writer.writeheader()
            writer.writerows(csv_rows)
        print(f"Wrote {schedule.scenario} debt schedule to {args.output}")
        return

    print(f"{schedule.company} | {schedule.scenario} | {schedule.currency}")
    print("Year  Interest  Mandatory  Optional  Closing debt  Net leverage")
    for period in schedule.periods:
        print(
            f"{period.year}  {period.cash_interest:8.1f}  {period.mandatory_repayment:9.1f}  "
            f"{period.optional_repayment + period.revolver_repayment:8.1f}  "
            f"{period.closing_total_debt:12.1f}  {period.net_debt_to_ebitda:11.2f}x"
        )


if __name__ == "__main__":
    main()
