"""Import one book from a supported site.  A new site is one module and one line."""

from __future__ import annotations

import html
import re

import httpx

from ..i18n import t
from . import databazeknih, martinus, pantarhei
from .base import PAGE_LIMIT, BookRecord, ImportError_, Processor, fetch, make_client

PROCESSORS: tuple[Processor, ...] = (
    databazeknih.PROCESSOR,
    martinus.PROCESSOR,
    pantarhei.PROCESSOR,
)


def processor_for(url: str) -> Processor:
    for processor in PROCESSORS:
        if processor.accepts(url):
            return processor
    raise ImportError_(
        t(
            "Paste the https address of a book page from: {sites}.",
            sites=", ".join(p.name for p in PROCESSORS),
        )
    )


def fetch_book(url: str, client: httpx.Client) -> tuple[Processor, BookRecord]:
    processor = processor_for(url.strip())
    body, final = fetch(client, url.strip(), processor.accepts, PAGE_LIMIT)
    return processor, processor.parse(body.decode("utf-8", "replace"), final)


def parse_saved(data: bytes) -> tuple[Processor, BookRecord]:
    """A page the parent saved.  The canonical address says which site it is."""
    if len(data) > PAGE_LIMIT:
        raise ImportError_(t("That page is too large."))
    page = data.decode("utf-8", "replace")
    link = re.search(r"<link[^>]*rel=[\"']canonical[\"'][^>]*>", page, re.I)
    href = re.search(r"href=[\"']([^\"']+)[\"']", link.group(0)) if link else None
    if href is None:
        raise ImportError_(t("That file does not look like a saved book page."))
    url = html.unescape(href.group(1)).split("?")[0]
    processor = processor_for(url)
    return processor, processor.parse(page, url)


__all__ = [
    "BookRecord",
    "ImportError_",
    "PROCESSORS",
    "fetch",
    "fetch_book",
    "make_client",
    "parse_saved",
    "processor_for",
]
