import dataclasses

import pytest
from openpyxl import Workbook, load_workbook

from scraper.compare import build_changes, load_previous_prices, price_change
from scraper.export import CHANGE_FORMAT, write_report
from scraper.parse import parse_listing
from tests.conftest import PAGE1_URL, PAGE2_URL


@pytest.fixture
def current_books(page1_html, page2_html):
    return parse_listing(page1_html, PAGE1_URL) + parse_listing(page2_html, PAGE2_URL)


@pytest.fixture
def previous_file(tmp_path, current_books):
    """An earlier export where the first book cost 5 pounds more and the last book is missing."""
    earlier = list(current_books[:-1])
    earlier[0] = dataclasses.replace(earlier[0], price=earlier[0].price + 5)
    path = tmp_path / "previous.xlsx"
    write_report(earlier, path)
    return path


def test_price_change_is_rounded_difference():
    assert price_change(51.77, 56.77) == -5.0
    assert price_change(10.10, 9.00) == 1.1


def test_load_previous_prices_reads_url_to_price(previous_file, current_books):
    prices = load_previous_prices(previous_file)
    assert len(prices) == len(current_books) - 1
    assert prices[current_books[1].url] == current_books[1].price


def test_build_changes_skips_books_not_seen_before(previous_file, current_books):
    previous = load_previous_prices(previous_file)
    changes = build_changes(current_books, previous)
    assert changes[current_books[0].url] == -5.0
    assert current_books[-1].url not in changes
    assert changes[current_books[1].url] == 0.0


def test_comparison_export_adds_price_change_column(tmp_path, previous_file, current_books):
    previous = load_previous_prices(previous_file)
    changes = build_changes(current_books, previous)
    out = tmp_path / "compared.xlsx"
    write_report(current_books, out, changes=changes)

    ws = load_workbook(out)["Books"]
    headers = [c.value for c in ws[1]]
    assert headers[-1] == "Price change"

    assert ws["F2"].value == -5.0
    assert ws["F2"].number_format == CHANGE_FORMAT
    assert ws["F3"].value == 0.0
    assert ws.cell(row=len(current_books) + 1, column=6).value == "New"


def test_missing_columns_raise_clear_error(tmp_path):
    path = tmp_path / "other.xlsx"
    wb = Workbook()
    wb.active.title = "Books"
    wb.active.append(["Name", "Cost"])
    wb.save(path)
    with pytest.raises(ValueError, match="missing"):
        load_previous_prices(path)


def test_file_without_books_sheet_raises(tmp_path):
    path = tmp_path / "empty.xlsx"
    Workbook().save(path)
    with pytest.raises(ValueError, match="Books sheet"):
        load_previous_prices(path)
