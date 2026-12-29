#!/usr/bin/env python3
"""CSV Quality Checker: profile a CSV file and optionally write a cleaned copy.

Zero dependencies. Reports row/column counts, missing values, duplicate
rows, inferred column types, unique-value counts, and numeric summaries.
Cleaning trims surrounding whitespace and removes exact duplicate rows.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

INTEGER_RE = re.compile(r"^[+-]?\d+$")
FLOAT_RE = re.compile(r"^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$")
BOOLEANS = {"true", "false", "yes", "no"}


def _is_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def infer_type(values: list[str]) -> str:
    """Infer a simple type from the non-empty values of one column."""
    present = [v for v in values if v != ""]
    if not present:
        return "empty"
    if all(INTEGER_RE.match(v) for v in present):
        return "integer"
    if all(FLOAT_RE.match(v) for v in present):
        return "float"
    if all(v.lower() in BOOLEANS for v in present):
        return "boolean"
    if all(_is_date(v) for v in present):
        return "date"
    return "string"


def analyze(rows: list[list[str]], header: list[str]) -> dict:
    """Build a quality report for parsed CSV rows (excluding the header)."""
    width = len(header)
    normalized = [(row + [""] * width)[:width] for row in rows]
    trimmed = [[cell.strip() for cell in row] for row in normalized]

    row_counts = Counter(tuple(row) for row in trimmed)
    duplicate_rows = sum(count - 1 for count in row_counts.values() if count > 1)
    empty_rows = sum(1 for row in trimmed if all(cell == "" for cell in row))

    columns = []
    for index, name in enumerate(header):
        values = [row[index] for row in trimmed]
        missing = sum(1 for v in values if v == "")
        col_type = infer_type(values)
        column = {
            "name": name,
            "type": col_type,
            "missing": missing,
            "missing_pct": round(100 * missing / len(values), 2) if values else 0.0,
            "unique": len({v for v in values if v != ""}),
        }
        if col_type in ("integer", "float"):
            numbers = [float(v) for v in values if v != ""]
            if numbers:
                column["min"] = min(numbers)
                column["max"] = max(numbers)
                column["mean"] = round(sum(numbers) / len(numbers), 4)
        columns.append(column)

    return {
        "rows": len(trimmed),
        "columns": width,
        "duplicate_rows": duplicate_rows,
        "empty_rows": empty_rows,
        "column_reports": columns,
    }


def clean(rows: list[list[str]], header: list[str]) -> list[list[str]]:
    """Trim whitespace, drop fully empty rows and exact duplicate rows."""
    width = len(header)
    seen: set[tuple[str, ...]] = set()
    result = []
    for row in rows:
        trimmed = tuple(cell.strip() for cell in (row + [""] * width)[:width])
        if all(cell == "" for cell in trimmed) or trimmed in seen:
            continue
        seen.add(trimmed)
        result.append(list(trimmed))
    return result


def parse_csv(text: str) -> tuple[list[str], list[list[str]]]:
    reader = csv.reader(io.StringIO(text))
    rows = [row for row in reader]
    if not rows:
        raise ValueError("CSV input is empty.")
    header = [cell.strip() or f"column_{i + 1}" for i, cell in enumerate(rows[0])]
    return header, rows[1:]


def format_report(report: dict) -> str:
    lines = [
        "CSV Quality Report",
        "==================",
        f"Rows: {report['rows']}",
        f"Columns: {report['columns']}",
        f"Duplicate rows: {report['duplicate_rows']}",
        f"Empty rows: {report['empty_rows']}",
        "",
        "Columns:",
    ]
    for col in report["column_reports"]:
        line = (
            f"- {col['name']}: type={col['type']}, "
            f"missing={col['missing']} ({col['missing_pct']}%), "
            f"unique={col['unique']}"
        )
        if "mean" in col:
            line += f", min={col['min']}, max={col['max']}, mean={col['mean']}"
        lines.append(line)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Profile a CSV file and optionally write a cleaned copy."
    )
    parser.add_argument("input", help="Path to the CSV file to check")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON")
    parser.add_argument(
        "--clean",
        metavar="OUTPUT",
        help="Also write a cleaned CSV (trimmed, de-duplicated) to OUTPUT",
    )
    args = parser.parse_args(argv)

    text = Path(args.input).read_text(encoding="utf-8-sig")
    try:
        header, rows = parse_csv(text)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    report = analyze(rows, header)
    print(json.dumps(report, indent=2) if args.json else format_report(report))

    if args.clean:
        with open(args.clean, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(clean(rows, header))
        print(f"\nCleaned CSV written to {args.clean}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
