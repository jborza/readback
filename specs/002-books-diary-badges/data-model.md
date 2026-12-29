# Data model (schema v3)

All changes are additive: `ALTER TABLE ... ADD COLUMN` for existing tables, `CREATE ... IF NOT EXISTS` for new ones.

## Changed tables

| Table | New column | Type / default | Rule |
|---|---|---|---|
| books | cover | TEXT `''` | generated file name |
| books | genres | TEXT `'[]'` | JSON list, free text |
| books | publisher, series, source_url | TEXT `''` | |
| books | year, pages | INTEGER null | positive |
| readers | diary_level | INTEGER `2` | 1–4 |
| points_ledger | finished_on | TEXT null (`YYYY-MM-DD`) | not in the future; null = local date of `created_at` |

The annotation uses the existing `books.summary`.

## New tables (all rows cascade with their child or book)

- **rereads**: reader_id, book_id, finished_on, logged_at. Unique (reader_id, book_id, finished_on). Only for a book already in the ledger.
- **notes**: id, reader_id, book_id, page (null, positive), text (not blank), written_at (UTC).
- **activity**: reader_id, book_id, day (local), kind (`note` or `diary`). Unique on all four.
- **diary_entries**: unique (reader_id, book_id); smiley, difficulty (`easy|right|hard`), finished_on, recommend (null/0/1), sentence, characters, about, liked, plot, favourite, moment, genre_theme, opinion, comparison, picture, completed_at, bonus_points, bonus_state (null, `awarded`, `revoked`), bonus_at, created_at, updated_at.
- **settings**: key, value. Used for `diary_bonus` (default 1, 0 or more).

## View

`point_events(reader_id, points, created_at)` = ledger rows, plus diary entries with `bonus_state = 'awarded'` (`bonus_points`, `bonus_at`).

## Required fields per level

| Level | Required (each level includes those above) |
|---|---|
| all | smiley, difficulty, finished_on, recommend |
| 1 | picture (`sentence` optional at every level) |
| 2 | characters, about, liked |
| 3 | plot, favourite, moment |
| 4 | genre_theme, opinion, comparison |

The picture is required at level 1 only. Title and author come from the book.

## State

- **Entry**: draft → complete (`completed_at` set the first time all required fields are filled).
- **Bonus**: none → awarded (on first completion, if the amount is above 0) → revoked (parent). Never awarded twice. A level change or later edit does not remove it.
- **Finish date**: saving a diary date for a finished book writes `points_ledger.finished_on`; logging or passing a quiz later copies the diary date if there is one.
