"""martinus.sk: JSON-LD, plus genre, year and series from the page."""

from __future__ import annotations

import re
from dataclasses import replace

from .base import BookRecord, Processor, book_from_json_ld, breadcrumbs, text_of


def _detail(page: str, label: str) -> str:
    found = re.search(rf"<dt[^>]*>\s*{label}\s*</dt>\s*<dd[^>]*>(.*?)</dd>", page, re.S)
    return text_of(found.group(1)) if found else ""


def parse(page: str, url: str) -> BookRecord:
    record = book_from_json_ld(page, url)
    trail = breadcrumbs(page)
    year = re.search(r"(\d{4})\s*$", _detail(page, "Dátum vydania"))
    return replace(
        record,
        genres=record.genres or tuple(trail[-1:]),
        year=record.year or (int(year.group(1)) if year else None),
        series=_detail(page, r"(?:\d+\. diel série|Séria)"),
    )


PROCESSOR = Processor(
    name="martinus.sk",
    hosts=("www.martinus.sk", "martinus.sk"),
    path=re.compile(r"/\d+-[^/]+(/[a-z-]+)?$"),
    image_hosts=("mrtns.sk", "www.martinus.sk"),
    parse=parse,
)
