"""Write the same ledger as localized CSV or a typed Excel worksheet."""
import csv
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook

HEADERS = ("Transaction ID", "Date", "Direction", "Category", "Amount (EUR)")
ALTERNATE = (" Reference ", "Posting date", "Flow", "Category name", " EUR amount ")


def export(rows, path: Path, locale="eu", imperfect=False):
    """Use the file suffix to select the writer and optionally add import defects."""
    suffix = path.suffix.lower()
    if suffix not in (".csv", ".xlsx") or locale not in ("eu", "us"):
        raise ValueError("expected .csv or .xlsx and locale eu or us")
    excel = suffix == ".xlsx"
    header = ALTERNATE if imperfect else HEADERS

    def records():
        if imperfect:
            yield ["Synthetic ledger"]
            yield []
        yield header
        for index, row in enumerate(rows):
            if imperfect and index and index % 5 == 0:
                yield []
            category = f" {row.category} " if imperfect and index % 3 == 0 else row.category
            amount = Decimal(row.cents).scaleb(-2)
            if excel:
                yield [row.identifier, row.day, row.direction, category, amount]
            else:
                number = format(amount, ",.2f")
                if locale == "eu":
                    number = number.translate(str.maketrans(",.", ".,"))
                yield [row.identifier, row.day.isoformat(), row.direction, category, number]

    if excel:
        book = Workbook()
        sheet = book.active
        sheet.title = "Transactions"
        for record in records():
            sheet.append(record)
            if record and isinstance(record[-1], Decimal):
                sheet.cell(sheet.max_row, 5).number_format = (
                    "[$-407]#,##0.00" if locale == "eu" else "[$-409]#,##0.00"
                )
        book.save(path)
        book.close()
    else:
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter=";" if locale == "eu" else ",")
            writer.writerows(records())
