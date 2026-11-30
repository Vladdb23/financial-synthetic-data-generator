"""Check the generator contract and read exported files as a consumer would."""
import csv
from datetime import date
from pathlib import Path

import pytest
from openpyxl import load_workbook

from financial_synthetic_data.__main__ import main
from financial_synthetic_data.export import export
from financial_synthetic_data.generator import CATEGORIES, Transaction, generate

START = date(2025, 1, 1)
END = date(2025, 1, 31)


def test_seed_and_invariants():
    rows = generate(60, START, END, 7)
    assert rows == generate(60, START, END, 7)
    assert rows != generate(60, START, END, 8)
    assert len({row.identifier for row in rows}) == len(rows) == 60
    assert {row.direction for row in rows} == set(CATEGORIES)
    assert [row.day for row in rows] == sorted(row.day for row in rows)
    for row in rows:
        assert START <= row.day <= END
        assert row.category in CATEGORIES[row.direction]
        assert row.cents != 0 and (row.cents > 0) == (row.direction == "Receipt")


@pytest.mark.parametrize("locale,delimiter,value", [
    ("eu", ";", "-1.234,56"), ("us", ",", "-1,234.56"),
])
def test_csv_amount(tmp_path, locale, delimiter, value):
    path = tmp_path / "ledger.csv"
    export([Transaction("SYN-000001", START, "Payment", "Supplies", -123456)], path, locale)
    with path.open(newline="") as stream:
        rows = list(csv.reader(stream, delimiter=delimiter))
    assert rows[1] == ["SYN-000001", "2025-01-01", "Payment", "Supplies", value]


@pytest.mark.parametrize("locale,tag", [("eu", "407"), ("us", "409")])
def test_imperfect_excel(tmp_path, locale, tag):
    path = tmp_path / "ledger.xlsx"
    main([str(path), "--count", "6", "--start", str(START), "--end", str(START),
          "--imperfect", "--seed", "7", "--locale", locale])
    book = load_workbook(path)
    sheet = book.active
    assert sheet["A1"].value == "Synthetic ledger"
    assert sheet["A2"].value is None and sheet["A3"].value == " Reference "
    assert sheet["B4"].value.date() == START
    assert sheet["D4"].value.startswith(" ")
    assert sheet["E4"].data_type == "n" and tag in sheet["E4"].number_format
    assert sheet["A9"].value is None and sheet["A10"].value == "SYN-000006"
    book.close()


@pytest.mark.parametrize("name,options", [
    ("x.csv", ["--count", "-1"]), ("x.csv", ["--end", "2024-12-31"]),
    ("x.pdf", []), ("x.csv", ["--start", "invalid"]),
])
def test_invalid_cli(tmp_path, name, options):
    with pytest.raises(SystemExit) as exc:
        main([str(tmp_path / name), *options])
    assert exc.value.code == 2 and not (tmp_path / name).exists()


def test_empty_and_example(tmp_path):
    path = tmp_path / "ledger.csv"
    main([str(path), "--count", "0"])
    assert len(path.read_text().splitlines()) == 1
    main([str(path), "--count", "10", "--seed", "42"])
    example = Path(__file__).resolve().parents[1] / "examples" / "ledger.csv"
    assert path.read_text() == example.read_text()
