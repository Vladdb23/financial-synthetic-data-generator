# Financial Synthetic Data Generator

Generate fictional EUR bank transactions to test accounting software, financial analytics and BI import pipelines. The CLI runs locally. Every record is constructed from a synthetic ID, a generated date, a fictional amount and a built-in category.

## Install

Requires Python 3.9 or later. From the project directory on macOS or Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Generate a ledger

```sh
financial-synth ledger.csv --count 250 --start 2025-01-01 --end 2025-03-31 --locale eu --seed 42
financial-synth ledger-us.csv --locale us --seed 42
financial-synth messy.xlsx --count 80 --imperfect --seed 17
```

The destination suffix selects CSV or Excel. An existing output file is overwritten. By default the generator writes 100 transactions dated within calendar year 2025, using the European format. Both date boundaries are inclusive. A count of zero creates an empty ledger with headers.

Each row contains a transaction ID, posting date, direction, category and signed EUR amount. Receipts are positive and payments are negative. Records appear in posting order and several transactions can share a date. Reuse the seed, date range and count with the same generator and Python version to reproduce the ledger across export formats.

| Format | European (`eu`) | American (`us`) |
| --- | --- | --- |
| CSV delimiter | Semicolon | Comma |
| CSV amount | `1.234,56` | `1,234.56` |
| Excel format | German locale tag | US English locale tag |

CSV uses UTF-8 and ISO dates. Excel preserves numeric amounts and date cells for formulas and filtering. The spreadsheet application's regional settings can affect the displayed separators.

Use `--imperfect` to exercise importer recovery. It inserts a title and blank line before an alternate header, pads selected categories with whitespace and inserts a blank row between groups of five transactions.

## Example and tests

Recreate the included [synthetic ledger](examples/ledger.csv) and run the test suite:

```sh
financial-synth examples/ledger.csv --count 10 --seed 42
python -m pip install '.[test]'
python -m pytest -q
```

## License

[MIT](LICENSE)
