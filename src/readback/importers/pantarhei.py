"""pantarhei.sk: JSON-LD.  The shop blocks fetching, so pages arrive as files."""

from __future__ import annotations

import re
from dataclasses import replace

from .base import BookRecord, Processor, book_from_json_ld, breadcrumbs


def parse(page: str, url: str) -> BookRecord:
    record = book_from_json_ld(page, url)
    # The last crumb is the book itself; the one before it is its category.
    trail = breadcrumbs(page)
    if not trail:
        trail = [
            name.strip()
            for name in re.findall(
                r'class="breadcrumb-item[^"]*">.*?itemprop="name">(.*?)</span>', page, re.S
            )
        ]
    return replace(
        record,
        authors=tuple(a for a in record.authors if a.casefold() != "neuvedený"),
        genres=record.genres or tuple(trail[-2:-1]),
    )


PROCESSOR = Processor(
    name="pantarhei.sk",
    hosts=("www.pantarhei.sk", "pantarhei.sk"),
    path=re.compile(r"/\d+-[^/]+$"),
    image_hosts=("www.pantarhei.sk", "pantarhei.sk"),
    parse=parse,
)
