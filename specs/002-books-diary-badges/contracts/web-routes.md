# Contract: new and changed routes

Server-rendered forms; no scripting. `/parent/*` stays behind the PIN.

## Parent

| Route | Input | Result |
|---|---|---|
| POST /parent/books/link | url | preview, or message with supported sites |
| POST /parent/books/page | file `page` (saved HTML) | preview or message |
| POST /parent/books/save | preview fields, points, cover name or file | book inserted or updated |
| GET, POST /parent/books/<id>/edit | book fields, cover file | book updated |
| POST /parent/reader/<id>/level | level 1–4 | level saved |
| GET /parent/diary | — | levels, bonus amount, awarded bonuses |
| POST /parent/diary/bonus | amount | amount saved (applies to later awards) |
| POST /parent/diary/<entry_id>/revoke | — | bonus taken back |

## Child

| Route | Input | Result |
|---|---|---|
| GET /reader/<id>/book/<book_id> | — | notes, diary form for the level, finish date, re-read |
| POST /reader/<id>/book/<book_id>/note | text, page | note added |
| POST /reader/<id>/book/<book_id>/diary | entry fields, file `picture` | saved, even if incomplete |
| POST /reader/<id>/book/<book_id>/finished | date | finish date corrected |
| POST /reader/<id>/book/<book_id>/reread | date | re-read recorded |
| POST /reader/<id>/manual | book_id, date (new, optional) | as today, with finish date |
| GET /reader/<id>/diary/print | — | printable diary, no navigation |

## Files and changed pages

- GET /covers/<name>, GET /pictures/<name>: only from those folders; 404 otherwise.
- Reader page: earned badges plus the 3 closest visible ones; links to each book page.
- Dashboard: family badges.
- Delete book: also removes its cover and diary pictures.

## Importer interface

```python
class Processor:  # one module per site
    name: str
    image_hosts: tuple[str, ...]
    def accepts(url: str) -> bool            # https, own host, book path
    def parse(page: str, url: str) -> BookRecord   # raises ImportError_ with a readable message

BookRecord(title, authors, isbn, cover_url, summary, genres, publisher, year, pages, series, source_url)
```
