"""Command-line interface for scenario and sensitivity outputs."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

from .inputs import SCENARIOS, load_model_inputs
from .sensitivity import build_standard_sensitivities, run_scenarios


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate LBO scenario and sensitivity tables")
    parser.add_argument("workbook", type=Path, help="Path to the LBO input workbook")
    parser.add_argument("--scenario", choices=SCENARIOS, default="Base", help="Sensitivity case")
    parser.add_argument(
        "--metric",
        choices=("irr", "moic", "exit_equity", "closing_debt"),
        default="irr",
        help="Sensitivity output",
    )
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for CSV outputs")
    return parser


def main() -> None:
    args = _parser().parse_args()
    inputs = load_model_inputs(args.workbook)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    scenarios = run_scenarios(inputs)
    scenario_path = args.output_dir / "scenario_summary.csv"
    with scenario_path.open("w", newline="", encoding="utf-8") as handle:
        fieldnames = ("scenario", "exit_ebitda", "exit_multiple", "exit_net_debt", "sponsor_proceeds", "moic", "irr")
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for scenario in SCENARIOS:
            result = scenarios[scenario]
            writer.writerow(
                {
                    "scenario": scenario,
                    "exit_ebitda": round(result.exit_ebitda, 6),
                    "exit_multiple": round(result.exit_multiple, 6),
                    "exit_net_debt": round(result.exit_net_debt, 6),
                    "sponsor_proceeds": round(result.sponsor_exit_proceeds, 6),
                    "moic": round(result.moic, 6),
                    "irr": round(result.irr, 6),
                }
            )

    tables = build_standard_sensitivities(inputs, args.scenario, args.metric)
    for table in tables:
        path = args.output_dir / f"{_slug(table.name)}_{table.metric}.csv"
        records = table.records()
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(
                {
                    key: round(value, 6) if isinstance(value, float) else value
                    for key, value in record.items()
                }
                for record in records
            )
    print(f"Wrote scenario summary and {len(tables)} sensitivity tables to {args.output_dir}")


if __name__ == "__main__":
    main()
