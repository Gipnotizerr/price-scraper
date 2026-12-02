from scraper.fetch import crawl
from tests.conftest import PAGE1_URL, PAGE2_URL


def _stub(pages):
    requested = []

    def get(url):
        requested.append(url)
        return pages[url]

    get.requested = requested
    return get


def test_follows_next_links_until_the_last_page(offline_pages):
    get = _stub(offline_pages)
    books = crawl(get, max_pages=5, start_url=PAGE1_URL)
    assert len(books) == 30
    assert get.requested == [PAGE1_URL, PAGE2_URL]


def test_stops_at_max_pages(offline_pages):
    get = _stub(offline_pages)
    books = crawl(get, max_pages=1, start_url=PAGE1_URL)
    assert len(books) == 20
    assert get.requested == [PAGE1_URL]
