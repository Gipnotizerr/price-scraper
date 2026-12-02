import pytest
from openpyxl import load_workbook

from scraper.export import GBP_FORMAT, summarize, write_report
from scraper.parse import parse_listing
from tests.conftest import PAGE1_URL, PAGE2_URL


@pytest.fixture
def books(page1_html, page2_html):
    return parse_listing(page1_html, PAGE1_URL) + parse_listing(page2_html, PAGE2_URL)


@pytest.fixture
def report(tmp_path, books):
    path = tmp_path / "report.xlsx"
    write_report(books, path)
    return load_workbook(path)


def test_books_sheet_headers(report):
    ws = report["Books"]
    assert [c.value for c in ws[1]] == [
        "Title",
        "Price (£)",
        "Rating",
        "Availability",
        "Product URL",
    ]


def test_header_row_is_bold_with_fill(report):
    header = report["Books"]["A1"]
    assert header.font.bold is True
    assert header.fill.fill_type == "solid"


def test_top_row_frozen_and_autofilter_set(report, books):
    ws = report["Books"]
    assert ws.freeze_panes == "A2"
    assert ws.auto_filter.ref == f"A1:E{len(books) + 1}"


def test_values_round_trip(report, books):
    ws = report["Books"]
    first = books[0]
    assert ws["A2"].value == first.title
    assert ws["B2"].value == first.price
    assert ws["C2"].value == first.rating
    assert ws["D2"].value == first.availability
    assert ws["E2"].value == first.url


def test_price_is_number_with_pound_format(report):
    cell = report["Books"]["B2"]
    assert isinstance(cell.value, float)
    assert cell.number_format == GBP_FORMAT
    assert "£" in cell.number_format


def test_rating_is_integer(report, books):
    ws = report["Books"]
    for row, book in enumerate(books, start=2):
        assert ws.cell(row=row, column=3).value == book.rating
        assert isinstance(ws.cell(row=row, column=3).value, int)


def test_column_widths_are_set(report):
    ws = report["Books"]
    assert ws.column_dimensions["A"].width == 60
    assert ws.column_dimensions["E"].width == 70


def test_no_change_column_without_comparison(report):
    headers = [c.value for c in report["Books"][1]]
    assert "Price change" not in headers


def test_summary_sheet_values(report, books):
    ws = report["Summary"]
    values = {ws.cell(row=r, column=1).value: ws.cell(row=r, column=2).value for r in range(2, 6)}
    prices = [b.price for b in books]
    assert values["Books"] == 30
    assert values["Average price"] == round(sum(prices) / len(prices), 2)
    assert values["Lowest price"] == min(prices)
    assert values["Highest price"] == max(prices)


def test_summary_counts_per_rating(report, books):
    ws = report["Summary"]
    counts = {}
    for row in range(8, 13):
        counts[ws.cell(row=row, column=1).value] = ws.cell(row=row, column=2).value
    assert sum(counts.values()) == len(books)
    assert counts["1 star"] == sum(1 for b in books if b.rating == 1)
    assert counts["5 stars"] == sum(1 for b in books if b.rating == 5)


def test_summarize_handles_empty_list():
    stats = summarize([])
    assert stats["count"] == 0
    assert stats["average"] is None
    assert stats["ratings"] == {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
