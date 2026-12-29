"""databazeknih.cz: JSON-LD, plus series and the full annotation from the page."""

from __future__ import annotations

import re
from dataclasses import replace

from .base import BookRecord, Processor, book_from_json_ld, text_of


def parse(page: str, url: str) -> BookRecord:
    record = book_from_json_ld(page, url)
    series = re.search(r"""href=['"]/serie/[^>]*>(.*?)</a>""", page, re.S)
    about = re.search(r"""<p class=['"]new2 odtop['"]>(.*?)</p>""", page, re.S)
    if about:
        full = re.sub(r"""<a [^>]*show_hide_more.*?</a>""", "", about.group(1), flags=re.S)
        record = replace(record, summary=text_of(full))
    if series:
        record = replace(record, series=text_of(series.group(1)))
    return record


PROCESSOR = Processor(
    name="databazeknih.cz",
    hosts=("www.databazeknih.cz", "databazeknih.cz"),
    path=re.compile(r"/prehled-knihy/[^/]+"),
    image_hosts=("www.databazeknih.cz", "databazeknih.cz"),
    parse=parse,
)
