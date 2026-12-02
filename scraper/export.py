"""Excel report writer."""

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from scraper.parse import Book

GBP_FORMAT = '"£"#,##0.00'
CHANGE_FORMAT = '+"£"#,##0.00;-"£"#,##0.00;"£"0.00'

BASE_HEADERS = ["Title", "Price (£)", "Rating", "Availability", "Product URL"]
CHANGE_HEADER = "Price change"
BOOK_COLUMN_WIDTHS = [60, 12, 9, 24, 70, 15]

HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", start_color="1F4E78")


def summarize(books):
    """Count, price range, average and number of books per rating."""
    prices = [book.price for book in books]
    ratings = {stars: 0 for stars in range(1, 6)}
    for book in books:
        if book.rating in ratings:
            ratings[book.rating] += 1
    return {
        "count": len(books),
        "average": round(sum(prices) / len(prices), 2) if prices else None,
        "min": min(prices) if prices else None,
        "max": max(prices) if prices else None,
        "ratings": ratings,
    }


def _style_header(ws, row, width):
    for cell in ws[row][:width]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _write_books_sheet(ws, books, changes):
    headers = list(BASE_HEADERS)
    if changes is not None:
        headers.append(CHANGE_HEADER)
    ws.append(headers)

    for book in books:
        row = [book.title, book.price, book.rating, book.availability, book.url]
        if changes is not None:
            change = changes.get(book.url)
            row.append("New" if change is None else change)
        ws.append(row)

    _style_header(ws, 1, len(headers))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(books) + 1}"

    for index, width in enumerate(BOOK_COLUMN_WIDTHS[: len(headers)], start=1):
        ws.column_dimensions[get_column_letter(index)].width = width

    for row in ws.iter_rows(min_row=2):
        row[1].number_format = GBP_FORMAT
        row[2].alignment = Alignment(horizontal="center")
        if changes is not None:
            row[5].number_format = CHANGE_FORMAT
            row[5].alignment = Alignment(horizontal="right")


def _write_summary_sheet(ws, books):
    stats = summarize(books)

    ws.append(["Metric", "Value"])
    _style_header(ws, 1, 2)
    ws.append(["Books", stats["count"]])
    ws.append(["Average price", stats["average"]])
    ws.append(["Lowest price", stats["min"]])
    ws.append(["Highest price", stats["max"]])
    for row in ws.iter_rows(min_row=3, max_row=5, min_col=2, max_col=2):
        row[0].number_format = GBP_FORMAT

    ws.append([])
    ws.append(["Rating", "Books"])
    _style_header(ws, 7, 2)
    for stars, count in stats["ratings"].items():
        label = f"{stars} star" if stars == 1 else f"{stars} stars"
        ws.append([label, count])

    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 14


def write_report(books, path, changes=None):
    """Write books to an .xlsx file.

    changes maps product URL to the price difference from a previous export.
    When given, a "Price change" column is added. URLs missing from the
    mapping are marked as new.
    """
    workbook = Workbook()
    books_sheet = workbook.active
    books_sheet.title = "Books"
    _write_books_sheet(books_sheet, books, changes)
    _write_summary_sheet(workbook.create_sheet("Summary"), books)
    workbook.save(path)
