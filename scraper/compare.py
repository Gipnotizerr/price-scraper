"""Compare current prices with an earlier Excel export."""

from openpyxl import load_workbook

from scraper.export import BASE_HEADERS

PRICE_HEADER = BASE_HEADERS[1]
URL_HEADER = BASE_HEADERS[4]


def load_previous_prices(path):
    """Read an earlier report and return a dict of product URL to price."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if "Books" not in workbook.sheetnames:
            raise ValueError(f"{path} has no Books sheet")
        rows = workbook["Books"].iter_rows(values_only=True)
        header = next(rows, None) or ()
        if URL_HEADER not in header or PRICE_HEADER not in header:
            raise ValueError(
                f"{path} is missing the {URL_HEADER!r} or {PRICE_HEADER!r} column"
            )
        url_col = header.index(URL_HEADER)
        price_col = header.index(PRICE_HEADER)

        prices = {}
        for row in rows:
            if len(row) <= max(url_col, price_col):
                continue
            url, price = row[url_col], row[price_col]
            if url and isinstance(price, (int, float)):
                prices[str(url)] = float(price)
        return prices
    finally:
        workbook.close()


def price_change(current, previous):
    return round(current - previous, 2)


def build_changes(books, previous):
    """Map product URL to price difference, for books that appear in previous."""
    return {
        book.url: price_change(book.price, previous[book.url])
        for book in books
        if book.url in previous
    }
