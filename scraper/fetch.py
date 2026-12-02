"""HTTP fetching with retries and a polite delay between requests."""

import logging
import time
from collections.abc import Callable

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from scraper.parse import next_page_url, parse_listing

START_URL = "https://books.toscrape.com/index.html"
USER_AGENT = "price-scraper/1.0 (portfolio project)"
TIMEOUT = 15

log = logging.getLogger(__name__)


def _build_session(retries):
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    retry = Retry(
        total=retries,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


class Fetcher:
    """Downloads pages with a shared session and waits between requests."""

    def __init__(self, delay=1.0, retries=3, timeout=TIMEOUT, session=None):
        self.delay = delay
        self.timeout = timeout
        self.session = session or _build_session(retries)
        self._last_request = None

    def get(self, url):
        if self._last_request is not None and self.delay > 0:
            wait = self.delay - (time.monotonic() - self._last_request)
            if wait > 0:
                time.sleep(wait)
        log.info("GET %s", url)
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
        finally:
            self._last_request = time.monotonic()
        response.encoding = "utf-8"
        return response.text


def crawl(get, max_pages, start_url=START_URL):
    """Collect books from up to max_pages listing pages, following the next links.

    get is any callable that takes a URL and returns the page HTML.
    """
    books = []
    url = start_url
    for number in range(1, max_pages + 1):
        html = get(url)
        page_books = parse_listing(html, url)
        log.info("page %d: %d books", number, len(page_books))
        books.extend(page_books)
        url = next_page_url(html, url)
        if url is None:
            break
    return books
