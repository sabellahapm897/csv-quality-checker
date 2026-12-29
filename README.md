# CSV Quality Checker

Profile a CSV file in seconds: missing values, duplicate rows, inferred
column types, unique-value counts, and numeric summaries — plus an optional
cleaned copy with whitespace trimmed and duplicates removed.

**Live demo:** https://huggingface.co/spaces/sabellahapm897/csv-quality-checker
(runs entirely in your browser; your data is never uploaded)

## Why

Messy CSV exports are everywhere: blank cells, duplicated rows, numbers
stored as text, stray spaces. Before loading a file into a spreadsheet,
database, or ML pipeline, a quick quality profile tells you what you are
dealing with. This tool does that with zero dependencies.

## Usage

Requires Python 3.10+. No installation or third-party packages needed.

```bash
python3 csv_quality_checker.py examples/sample.csv
```

Output:

```text
CSV Quality Report
==================
Rows: 5
Columns: 5
Duplicate rows: 1
Empty rows: 0

Columns:
- name: type=string, missing=0 (0.0%), unique=4
- age: type=integer, missing=1 (20.0%), unique=3, min=25.0, max=41.0, mean=31.5
- city: type=string, missing=1 (20.0%), unique=3
- score: type=float, missing=1 (20.0%), unique=3, min=77.0, max=91.5, mean=87.0
- joined: type=date, missing=0 (0.0%), unique=4
```

Machine-readable report:

```bash
python3 csv_quality_checker.py examples/sample.csv --json
```

Write a cleaned copy (trimmed, exact duplicates and empty rows removed):

```bash
python3 csv_quality_checker.py examples/sample.csv --clean cleaned.csv
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## How it works

- Column types are inferred rule-based from the values present:
  `integer`, `float`, `boolean`, `date` (ISO format), `string`, or `empty`.
- A duplicate row is an exact match across all columns after trimming
  surrounding whitespace.
- This is a transparent rule-based tool, not an AI model. It does not
  impute missing values or guess at near-duplicates.

## Limitations

- The first row is treated as the header.
- Type inference is intentionally simple; mixed-format columns are
  reported as `string`.
- Very large files are loaded into memory.

## License

MIT — see [LICENSE](LICENSE).
