"""What every site processor shares: the book record, parsing and fetching.

Addresses come from a parent's paste box, so every hop is checked against the
processor's own hosts and paths before it is requested.
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urljoin, urlsplit

import httpx

from .. import __version__
from ..i18n import t

PAGE_LIMIT = 3 * 1024 * 1024
MAX_REDIRECTS = 3


class ImportError_(ValueError):
    """A readable reason why a page or address could not be imported."""


@dataclass(frozen=True)
class BookRecord:
    title: str
    authors: tuple[str, ...] = ()
    isbn: str = ""
    cover_url: str = ""
    summary: str = ""
    genres: tuple[str, ...] = ()
    publisher: str = ""
    year: int | None = None
    pages: int | None = None
    series: str = ""
    source_url: str = ""


@dataclass(frozen=True)
class Processor:
    name: str
    hosts: tuple[str, ...]
    path: re.Pattern
    image_hosts: tuple[str, ...]
    parse: Callable[[str, str], BookRecord]

    def accepts(self, url: str) -> bool:
        return _https_on(url, self.hosts) and bool(self.path.match(urlsplit(url).path))

    def accepts_image(self, url: str) -> bool:
        return _https_on(url, self.image_hosts)


def _https_on(url: str, hosts: tuple[str, ...]) -> bool:
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    return (
        parts.scheme == "https"
        and parts.hostname in hosts
        and port in (None, 443)
        and "@" not in parts.netloc
    )


def make_client() -> httpx.Client:
    # An honest name: a site that blocks us stays blocked.
    return httpx.Client(timeout=15, headers={"User-Agent": f"readback/{__version__}"})


def fetch(
    client: httpx.Client, url: str, allowed: Callable[[str], bool], limit: int
) -> tuple[bytes, str]:
    """GET ``url`` following redirects by hand; return (body, final address)."""
    for _ in range(MAX_REDIRECTS + 1):
        if not allowed(url):
            raise ImportError_(t("That address is not a book page Readback can read."))
        try:
            with client.stream("GET", url, follow_redirects=False) as response:
                if response.is_redirect:
                    url = urljoin(url, response.headers.get("location", ""))
                    continue
                if response.status_code != 200:
                    raise ImportError_(
                        t("The site answered with error {code}.", code=response.status_code)
                    )
                body = bytearray()
                for chunk in response.iter_bytes():
                    body += chunk
                    if len(body) > limit:
                        raise ImportError_(t("That page is too large."))
                return bytes(body), url
        except (httpx.HTTPError, httpx.InvalidURL):
            raise ImportError_(t("The site could not be reached.")) from None
    raise ImportError_(t("The site redirected too many times."))


def text_of(fragment: str) -> str:
    """Plain text from a piece of HTML, keeping line breaks."""
    text = re.sub(r"(?i)<br\s*/?>|</p>", "\n", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def _json_ld(page: str):
    for block in re.findall(
        r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.S | re.I
    ):
        try:
            data = json.loads(block, strict=False)
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict):
                yield item


def _types(item: dict) -> list:
    kind = item.get("@type")
    return kind if isinstance(kind, list) else [kind]


def _names(value: object) -> tuple[str, ...]:
    """Names from a schema.org value: a string, an object or a list of either."""
    items = value if isinstance(value, list) else [value]
    names = []
    for item in items:
        name = item.get("name") if isinstance(item, dict) else item
        if isinstance(name, str) and name.strip():
            names.append(html.unescape(name.strip()))
    return tuple(names)


def _positive(value: object) -> int | None:
    text = str(value or "").strip()
    return int(text) if text.isdecimal() and 0 < int(text) < 100_000 else None


def breadcrumbs(page: str) -> list[str]:
    for item in _json_ld(page):
        if "BreadcrumbList" in _types(item):
            names = []
            for element in item.get("itemListElement") or []:
                if isinstance(element, dict):
                    found = _names(element) or _names(element.get("item"))
                    names.extend(found[:1])
            return names
    return []


def book_from_json_ld(page: str, url: str) -> BookRecord:
    """The schema.org ``Book`` block every supported site publishes."""
    for item in _json_ld(page):
        if "Book" not in _types(item):
            continue
        titles = _names(item.get("name"))
        if not titles:
            break
        image = item.get("image")
        image = image[0] if isinstance(image, list) and image else image
        date = str(item.get("datePublished") or "")
        return BookRecord(
            title=titles[0],
            authors=_names(item.get("author")),
            isbn=str(item.get("isbn") or item.get("gtin") or "").strip(),
            cover_url=image if isinstance(image, str) else "",
            summary=text_of(str(item.get("description") or "")),
            genres=_names(item.get("genre")),
            publisher=", ".join(_names(item.get("publisher"))),
            year=_positive(date[:4]),
            pages=_positive(item.get("numberOfPages")),
            source_url=url,
        )
    raise ImportError_(t("No book details were found on that page."))
