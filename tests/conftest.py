from pathlib import Path

import pytest

FIXTURE_DIR = Path(__file__).parent / "fixtures"

PAGE1_URL = "https://books.toscrape.com/index.html"
PAGE2_URL = "https://books.toscrape.com/catalogue/page-2.html"


@pytest.fixture
def page1_html():
    return (FIXTURE_DIR / "listing_page1.html").read_text(encoding="utf-8")


@pytest.fixture
def page2_html():
    return (FIXTURE_DIR / "listing_page2.html").read_text(encoding="utf-8")


@pytest.fixture
def offline_pages(page1_html, page2_html):
    """Map each listing URL to its saved HTML, as a stand-in for the live site."""
    return {PAGE1_URL: page1_html, PAGE2_URL: page2_html}
