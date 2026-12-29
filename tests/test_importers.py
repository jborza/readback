"""Site processors and the guarded fetch.  Pages are made up; no network."""

from pathlib import Path

import httpx
import pytest

from readback import importers
from readback.importers import ImportError_

PAGES = Path(__file__).parent / "fixtures" / "pages"
DB_URL = "https://www.databazeknih.cz/prehled-knihy/vymyslena-1"
MT_URL = "https://www.martinus.sk/123-vymyslena/kniha"


def client_for(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def serving(name):
    body = (PAGES / f"{name}.html").read_bytes()
    return client_for(lambda request: httpx.Response(200, content=body))


@pytest.mark.parametrize("url", [
    "http://www.databazeknih.cz/prehled-knihy/x",
    "https://example.com/prehled-knihy/x",
    "https://www.databazeknih.cz/autori/x",
    "https://www.databazeknih.cz@example.com/prehled-knihy/x",
    "https://www.databazeknih.cz:8443/prehled-knihy/x",
    "file:///etc/passwd",
])
def test_refuses_other_addresses_without_fetching(url):
    def never(request):
        raise AssertionError("fetched " + str(request.url))

    with pytest.raises(ImportError_):
        importers.fetch_book(url, client_for(never))


def test_offsite_redirect_is_not_followed():
    seen = []

    def handler(request):
        seen.append(request.url.host)
        return httpx.Response(302, headers={"location": "https://127.0.0.1/x"})

    with pytest.raises(ImportError_):
        importers.fetch_book(DB_URL, client_for(handler))
    assert seen == ["www.databazeknih.cz"]


@pytest.mark.parametrize("response", [
    httpx.Response(302, headers={"location": DB_URL}),
    httpx.Response(403),
    httpx.Response(200, content=b"x" * (3 * 1024 * 1024 + 1)),
    httpx.Response(200, content=b"<html>no book here</html>"),
])
def test_bad_answers_are_readable_errors(response):
    with pytest.raises(ImportError_):
        importers.fetch_book(DB_URL, client_for(lambda request: response))


def test_databazeknih_fields():
    _, book = importers.fetch_book(DB_URL, serving("databazeknih"))
    assert book.title == "Vymyslené zvieratá"
    assert book.authors == ("Eva Nováková", "Ján Malý")
    assert book.isbn == "978-80-000-0001-1"
    assert book.summary == "Dlhý popis knihy, ktorý pokračuje."
    assert (book.year, book.pages, book.series) == (2020, None, "Vymyslená séria")
    assert book.genres == ("Pro děti", "Dobrodružné")
    assert book.publisher == "Skúšobné"


def test_martinus_fields():
    processor, book = importers.fetch_book(MT_URL, serving("martinus"))
    assert (book.year, book.pages, book.series) == (2024, 360, "Vymyslená séria")
    assert book.genres == ("Fantasy",)
    assert processor.accepts_image(book.cover_url)


def test_pantarhei_saved_page():
    processor, book = importers.parse_saved((PAGES / "pantarhei.html").read_bytes())
    assert processor.name == "pantarhei.sk"
    assert book.authors == ()
    assert book.isbn == "9788000000035"
    assert book.genres == ("Rozprávky",)
    assert (book.year, book.pages) == (2027, 48)
    assert book.source_url == "https://www.pantarhei.sk/123-vymyslena-kniha"


@pytest.mark.parametrize("data", [
    b"<html></html>",
    b'<link rel="canonical" href="https://example.com/1-x">',
])
def test_saved_page_must_come_from_a_supported_site(data):
    with pytest.raises(ImportError_):
        importers.parse_saved(data)
