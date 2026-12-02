"""Parsing helpers for books.toscrape.com listing pages."""

import re
from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

_PRICE_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


@dataclass(frozen=True)
class Book:
    title: str
    price: float
    rating: int | None
    availability: str
    url: str


def parse_price(text):
    """Turn a price such as '£1,024.50' into a float."""
    match = _PRICE_RE.search(text)
    if match is None:
        raise ValueError(f"no price found in {text!r}")
    return float(match.group().replace(",", ""))


def parse_rating(tag):
    """Read the star rating from a <p class="star-rating Three"> tag."""
    if tag is None:
        return None
    for css_class in tag.get("class", []):
        if css_class in RATINGS:
            return RATINGS[css_class]
    return None


def parse_availability(tag):
    if tag is None:
        return ""
    return " ".join(tag.get_text().split())


def parse_listing(html, base_url):
    """Return every book on a listing page. Links are resolved against base_url."""
    soup = BeautifulSoup(html, "lxml")
    books = []
    for pod in soup.select("article.product_pod"):
        link = pod.select_one("h3 a")
        books.append(
            Book(
                title=link["title"].strip(),
                price=parse_price(pod.select_one("p.price_color").get_text()),
                rating=parse_rating(pod.select_one("p.star-rating")),
                availability=parse_availability(pod.select_one("p.availability")),
                url=urljoin(base_url, link["href"]),
            )
        )
    return books


def next_page_url(html, base_url):
    """Return the absolute URL of the next listing page, or None on the last page."""
    soup = BeautifulSoup(html, "lxml")
    next_link = soup.select_one("li.next a")
    if next_link is None or not next_link.get("href"):
        return None
    return urljoin(base_url, next_link["href"])
