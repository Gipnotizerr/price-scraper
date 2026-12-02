"""Build examples/sample_report.xlsx from the saved listing pages, without network access."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scraper.fetch import crawl  # noqa: E402
from scraper.export import write_report  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
PAGE1_URL = "https://books.toscrape.com/index.html"
PAGE2_URL = "https://books.toscrape.com/catalogue/page-2.html"
PAGES = {
    PAGE1_URL: FIXTURES / "listing_page1.html",
    PAGE2_URL: FIXTURES / "listing_page2.html",
}


def read_fixture(url):
    return PAGES[url].read_text(encoding="utf-8")


def main():
    books = crawl(read_fixture, max_pages=len(PAGES), start_url=PAGE1_URL)
    output = ROOT / "examples" / "sample_report.xlsx"
    write_report(books, output)
    print(f"Wrote {len(books)} books to {output}")


if __name__ == "__main__":
    main()
