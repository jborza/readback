# Changelog

All notable changes to Readback. The format follows Keep a Changelog and the
project uses semantic versioning.

## [Unreleased]

### Added

- **Database backups** in `backup/` beside the database: the last 5 days and
  4 weeks, plus covers and pictures.
- **Lock button** in the parent area when a PIN is set.
- **Bookshelf** on the reader page: covers with a smiley or stars, drawn covers
  for books without one, and some books spine-out.
- **Shelf decorations** unlocked by badges, chosen by the child.
- **12 more book-count badges** (2, 7, 15, 20, 30, 35, 40, 45, 60, 70, 80 and 90
  books), and boy or girl Slovak badge names, set per child in the parent area.
- **8 more shelf decorations**, unlocked by the new book-count badges.

### Changed

- The book-count badges have new Slovak names, and every badge has its own emoji.
- The bookshelf replaces the "Books you finished" list. Points, date and "Take it
  again" are on the book's page, which also shows the annotation.
- After 5 wrong PINs, further guesses are refused for 5 minutes.
- Changing the PIN locks open sessions. Browsers unlocked before this upgrade
  have to enter the PIN once more.

### Fixed

- A PIN guess with non-ASCII characters no longer causes a server error.

## [0.3.0] — 2026-12-29

### Added

- **Add a book by link** from databazeknih.cz and martinus.sk, or from a saved
  page (needed for pantarhei.sk). A preview is shown before anything is saved.
  Books now keep a cover, genres, publisher, year, page count, series and source.
- **Reading diary and notes**, with four age levels, pictures, a printable page,
  and a small points bonus (1 by default) for a complete entry.
- **Finish dates and re-reads.** A child can say when a book was finished.
- **38 new badges**, two of them shared by the whole family. A shelf now shows
  earned badges and the three closest ones.
- **Slovak and English.** `READBACK_LANG=sk|en` sets the language of pages,
  messages, badges and drafted quizzes. Command-line output and the CSV export
  stay English.
- A translated page for "not found" and server errors.

### Changed

- **Existing installations switch to Slovak on upgrade** unless
  `READBACK_LANG=en` is set.
- English counts of one now use the singular ("+1 point").

## [0.2.0] — 2026-11-22

The rewards and catalog release: the loop that keeps a reader coming back, and
the Accelerated Reader lookup that makes a shelf easy to fill.

### Added

- **AR catalog lookup.** Search Accelerated Reader BookFind from `/parent/ar` or
  `readback ar-search`, and copy a result onto the shelf with `readback ar-add`.
  Copies the AR quiz number, ATOS level, interest level, point value, and
  catalog summary. No AR quiz content is copied; questions are still generated
  locally and reviewed. An unreadable page raises `ArBookFindError` instead of
  silently returning nothing.
- **Stars.** 0–3 per attempt (3 at 90%, 2 at 70%, 1 for a pass), shown on the
  result card and the finished-book list.
- **Reading goals.** A per-reader points target with 25-point milestones, a
  progress bar on the shelf, a nudge after each quiz, and a Goal getter badge.
- **Badges.** First finish, Bookworm, Shelf hunter, Century club, Week warrior,
  Perfect page, and Goal getter. Derived from history on every render, never
  stored, so a rule change cannot leave a stale trophy behind.
- **Book stickers.** Pin an emoji to a book from the books page; unassigned books
  fall back to a deterministic emoji.
- **Reports.** `/parent/reports` with five weeks of points per reader, average
  quiz score, badge progress, and recent reading events.
- **Books without a quiz.** A reader can log a finished book from their shelf.
  It writes one ledger row (points once per book), counts as a book finished,
  and exports with an empty `quiz_id`.
- **Book removal** from the books page, behind an explicit confirmation
  checkbox, cascading to quizzes, questions, attempts, and ledger rows.
- New columns on `books` (`quiz_no`, `book_level`, `interest_level`, `summary`,
  `source`), new `goals` and `book_stickers` tables, and `attempts.kind` plus a
  nullable `attempts.quiz_id` so a reading event can exist without a quiz.

### Changed

- `recent_attempts` and the CSV export join books through the attempt, so a
  manual read appears beside quiz attempts.
- The demo seeder now ships three goals, three stickers, and a manual read.

### Migration

- `init_db` upgrades a 0.1.x database in place: it adds the catalog columns and
  rewards tables, then rebuilds `attempts` (foreign keys off for the copy) so
  answers and ledger rows survive. `tests/test_migration.py` proves it against a
  real 0.1.0 schema, including `PRAGMA foreign_key_check`.

## [0.1.0] — 2026-10-19

First release: CSV book import, model-generated draft quizzes, a parent review
gate with structural validation, a points ledger awarded once per reader and
book, CSV export, a server-rendered reader shelf and parent area, Docker image,
and 185 tests.
