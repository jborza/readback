# Data model

## New table

```sql
CREATE TABLE IF NOT EXISTS shelf_decorations (
  reader_id INTEGER NOT NULL REFERENCES readers(id) ON DELETE CASCADE,
  decoration TEXT NOT NULL,
  PRIMARY KEY (reader_id, decoration)
);
```

Added to `SCHEMA` and `TABLES` in `db.py`; an existing file gets it on the next start.

## Decoration list (code, not data)

| Key | Unlocked by badge id | Drawing |
|---|---|---|
| plant | `first_finish` | potted plant |
| globe | `explorer` | globe |
| magnifier | `curious` | magnifying glass |
| paints | `illustrator` | paint pots |
| quill | `first_entry` | ink bottle and quill |
| lantern | `six_days` | lantern |
| cat | `five_books` | sleeping cat |
| dragon | `dragon_hoard` | little dragon |
| cookies | `two_books` | cookie jar |
| starjar | `seven_books` | jar of stars |
| binoculars | `fifteen_books` | binoculars |
| sailboat | `twenty_books` | sailing boat |
| telescope | `thirty_books` | telescope |
| wizardhat | `forty_books` | wizard hat |
| shield | `forty_five_books` | story shield |
| trophy | `sixty_books` | champion's cup |

- Shown = chosen **and** currently unlocked. A badge can be lost (a book or a diary entry is
  removed); the choice stays stored and returns with the badge.
- Saving replaces the reader's whole set in one transaction. Unknown or locked keys are ignored.

## Shelf book (read only)

From `points_ledger`, joined with `books`, `attempts` and `diary_entries`:
`book_id, title, author, cover, day, points, stars, smiley, spine`.

- `day` = `finished_on`, else the local date of `created_at`. Order: `day` descending, then
  `created_at` descending.
- `stars` only for a quiz attempt; the mark is `smiley` if set, else `stars`.
- `spine` = `book_id % 4 == 0`.
- A re-read does not add a second book or change the order.
