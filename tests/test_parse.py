from bs4 import BeautifulSoup

from scraper.parse import (
    next_page_url,
    parse_listing,
    parse_price,
    parse_rating,
)
from tests.conftest import PAGE1_URL, PAGE2_URL


def test_parses_every_book_on_the_page(page1_html):
    books = parse_listing(page1_html, PAGE1_URL)
    assert len(books) == 20


def test_first_book_fields(page1_html):
    first = parse_listing(page1_html, PAGE1_URL)[0]
    assert first.title == "A Light in the Attic"
    assert first.price == 51.77
    assert first.rating == 3
    assert first.availability == "In stock (22 available)"
    assert first.url == "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"


def test_title_comes_from_attribute_not_truncated_text(page1_html):
    books = parse_listing(page1_html, PAGE1_URL)
    boys = next(b for b in books if b.title.startswith("The Boys in the Boat"))
    assert boys.title.endswith("1936 Berlin Olympics")


def test_apostrophes_in_titles_are_decoded(page1_html):
    books = parse_listing(page1_html, PAGE1_URL)
    titles = {b.title for b in books}
    assert "Shakespeare's Sonnets" in titles
    assert "Scott Pilgrim's Precious Little Life (Scott Pilgrim #1)" in titles


def test_product_urls_are_absolute_on_both_pages(page1_html, page2_html):
    for book in parse_listing(page1_html, PAGE1_URL):
        assert book.url.startswith("https://books.toscrape.com/catalogue/")
    for book in parse_listing(page2_html, PAGE2_URL):
        assert book.url.startswith("https://books.toscrape.com/catalogue/")


def test_ratings_cover_the_full_scale(page1_html):
    ratings = {b.rating for b in parse_listing(page1_html, PAGE1_URL)}
    assert ratings == {1, 2, 3, 4, 5}


def test_price_with_thousands_separator():
    assert parse_price("£1,024.50") == 1024.5
    assert parse_price("£9.99") == 9.99


def test_price_without_number_raises():
    try:
        parse_price("sold out")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_rating_from_class_names():
    tag = BeautifulSoup('<p class="star-rating Four"></p>', "lxml").p
    assert parse_rating(tag) == 4


def test_rating_missing_returns_none():
    tag = BeautifulSoup('<p class="star-rating"></p>', "lxml").p
    assert parse_rating(tag) is None
    assert parse_rating(None) is None


def test_next_link_is_resolved_on_first_page(page1_html):
    assert next_page_url(page1_html, PAGE1_URL) == PAGE2_URL


def test_last_page_has_no_next_link(page2_html):
    assert next_page_url(page2_html, PAGE2_URL) is None


def test_previous_link_is_not_mistaken_for_next(page2_html):
    assert "previous" in page2_html
    assert next_page_url(page2_html, PAGE2_URL) is None
