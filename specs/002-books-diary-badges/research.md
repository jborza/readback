# Research: Books by Link, Reading Diary and New Badges

## Site checks (2026-12-29, honest `readback/0.2` user agent)

| Site | robots.txt | Sample page | Terms |
|---|---|---|---|
| databazeknih.cz | book pages allowed | 200; JSON-LD `Book`: name, author[], isbn (hyphenated), image, description (cut short), datePublished, publisher, genre[]. Series and full annotation only in the HTML; no page count found | `/podminky-uziti` skimmed by keyword: no clause about automated reading found. Not a legal review |
| martinus.sk | book pages allowed | 200; JSON-LD `["Product","Book"]`: name, author[], isbn, image (host `mrtns.sk`), description, numberOfPages, publisher. Publication date, series and genre only in the HTML (genre via `BreadcrumbList`) | **The terms page footer forbids any use of site content, especially copying texts and images, without written permission** |
| pantarhei.sk | book pages allowed | not fetched; checked from a page the owner saved (fields below) | **not read**: the terms page also answered 403 |

**Decided by the project owner (2026-12-29)**: martinus.sk is imported as specified, annotation and cover included, for the family's private use. Its terms wording above stands.

**pantarhei.sk saved page** (`/719695-doba-ladova-nove-dobrodruzstva`):

- JSON-LD `["Product","Book"]`: name, author, gtin (use as ISBN; there is no `isbn` key), image (same host), description, publisher (one object), datePublished, numberOfPages.
- An author named `neuvedený` means no author.
- Genre: the last category in the `BreadcrumbList` before the title. No series on this book.
- Address and site come from `<link rel="canonical">`; `og:url` carries tracking parameters and is not used.
- A preorder can have a publication date in the future; the parent can edit the year.

**Still open**: pantarhei.sk terms have not been read (the page refused the request).

## Decisions

### Fetching
- **Decision**: `httpx`, redirects followed by hand (at most 3), each hop checked for `https` and the processor's host and path before it is requested; body streamed with a cap (page 3 MB, image 5 MB); user agent `readback/<version>`.
- **Rationale**: the address is user input. A fixed host list closes the fetch-anything hole.
- **Cover hosts**: each processor lists its image hosts (`mrtns.sk` for martinus). This is how FR-006 "from the supported site" is read.

### Parsing
- **Decision**: standard library (`json`, `html.parser`, `re`). A shared JSON-LD helper; each processor adds what its site lacks.
- **Rejected**: BeautifulSoup (new dependency).

### Preview
- **Decision**: the cover is downloaded at preview time and shown from Readback; the preview form carries its generated file name, which save accepts only if it matches the generated pattern and exists.
- **Rationale**: pages make no external requests and need no scripting.
- **Limit**: an abandoned preview leaves one unused cover file.

### Saved pages
- Parsed only, never stored or shown. The site is chosen from the page's canonical address, which must pass the same checks as a pasted link.

### Files
- **Decision**: `covers/` and `pictures/` next to the database; generated names; type decided by the first bytes (JPEG, PNG, WebP, GIF); no resizing.
- Limits: picture 8 MB, checked per field so the typed text is kept. Request cap 25 MB.

### Matching books
- ISBNs compared with hyphens and spaces removed; titles and authors compared with Python `casefold()`, because SQLite `lower()` leaves `Č` unchanged.

### Finish dates and re-reads
- **Decision**: `points_ledger.finished_on` (empty means the local date the row was logged) and a `rereads` table. Book totals keep reading the ledger unchanged.
- One re-read per child, book and date, and never on the first finish date.
- **Rejected**: one table for all readings (two records of the first finish, plus a backfill).

### Bonus points
- **Decision**: stored on the diary entry; a `point_events` view unites ledger points and awarded bonuses. Every points sum reads the view; every book count reads the ledger.

### Badges
- **Decision**: new `badges.py` with the catalog as a table; still derived, never stored.
- Streaks and week runs take the longest ever, so they stay earned. Weeks are ISO weeks.
- Habit days come from an `activity` table (one row per child, book, day, kind), because an entry's `updated_at` keeps only the last day.
- "Every child" means every child added to Readback by the end of that month, at least two. A child added later does not undo the badge.
- Summer is July–August of one year; winter is December–February of one season.
- "Stroj času": finish year minus publication year is over 30.
- The author field is one author, as written. A two-author book counts as one distinct "author".

### Local time
- `datetime.astimezone()`, the machine's zone. Docker users set `TZ`; document it and check it in the container.
