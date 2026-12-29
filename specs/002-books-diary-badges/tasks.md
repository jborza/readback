# Tasks: Books by Link, Reading Diary and New Badges

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/web-routes.md](contracts/web-routes.md), [quickstart.md](quickstart.md)

**Tests**: included, because `SPEC.md` requires pytest coverage, failure paths included, for every module. Write each story's tests first and see them fail.

## Rules for every task

- Every visible text goes through `t` / `tn` / `N_` and gets its Slovak entry in `src/readback/i18n.py` in the same task (`tests/test_i18n.py` checks it).
- No new dependencies. Pages work without JavaScript, fit 360 px and make no external requests.
- Tests use `tmp_path` and fake HTTP clients; no network. Page fixtures are made up and copy only a site's structure.
- Never commit `demo.db` or the saved shop page in `examples/*.htm`.
- `.venv/bin/pytest -q` passes at the end of each phase (292 pass today).
- A task marked [P] touches different files from the other [P] tasks beside it, except for appending its own entries to `i18n.py` or the importer registry.

## Phase 1: Setup

- [X] T001 Create empty `src/readback/web/books_routes.py` and `src/readback/web/diary_routes.py`, each with `register(app, get_db)`, and call both from `create_app` in `src/readback/web/app.py`
- [X] T002 [P] Create `src/readback/importers/__init__.py` and `tests/fixtures/pages/`; in `pyproject.toml` make sure `readback.importers` is packaged

## Phase 2: Foundational (blocks all stories)

- [X] T003 Write failing tests in `tests/test_migration.py` and `tests/test_db.py`: a v2 database upgrades in place with books, points and badges unchanged; running `init_db` twice is safe; new columns and tables exist
- [X] T004 Schema v3 in `src/readback/db.py`, additive only. books: `cover TEXT NOT NULL DEFAULT ''`, `genres TEXT NOT NULL DEFAULT '[]'` (JSON list), `publisher`, `series`, `source_url` `TEXT NOT NULL DEFAULT ''`, `year INTEGER`, `pages INTEGER` (null or positive). readers: `diary_level INTEGER NOT NULL DEFAULT 2` (1–4). points_ledger: `finished_on TEXT` (`YYYY-MM-DD`, null = local date of `created_at`)
- [X] T005 In `src/readback/db.py` add the tables of `data-model.md`, all cascading with reader and book: `rereads` (unique reader, book, finished_on), `notes` (page null or positive, text not blank), `activity` (kind `note` or `diary`, unique reader, book, day, kind), `diary_entries` (unique reader, book; difficulty `easy|right|hard`; recommend null/0/1; bonus_state null, `awarded`, `revoked`), `settings` (key, value); add them to `TABLES`
- [X] T006 In `src/readback/db.py` create view `point_events(reader_id, points, created_at)`: ledger rows plus diary entries with `bonus_state='awarded'` (`bonus_points`, `bonus_at`)
- [X] T007 Read `point_events` in every points sum (not in book counts) in `src/readback/points.py`, `src/readback/rewards.py` and `src/readback/web/app.py`; add a test in `tests/test_points.py` that an awarded bonus counts in totals, goal and weekly report but not in books finished, and a revoked one counts nowhere
- [X] T008 Add the new columns to `Book` and `diary_level` to `Reader` in `src/readback/models.py`, and load them in `src/readback/books.py`
- [X] T009 Write `tests/test_files.py`, then `src/readback/files.py`: save, check and delete files in `covers/` and `pictures/` beside the database; generated names only; type from the first bytes (JPEG, PNG, WebP, GIF); picture 8 MB, cover 5 MB; reject names not matching the generated pattern
- [X] T010 In `src/readback/web/app.py` set `MAX_CONTENT_LENGTH` to 25 MB with a readable 413 page, and add `GET /covers/<name>` and `GET /pictures/<name>` (404 for anything else); tests in `tests/test_web.py`

**Checkpoint**: existing app behaves as before on an upgraded database.

## Phase 3: User Story 1 - Parent adds a book by link (P1) 🎯 MVP

**Goal**: paste an address (or upload a saved page), check the preview, save.

**Independent test**: paste a supported address, correct a field, save, see the book with its cover.

### Tests

- [X] T011 [P] [US1] In `tests/test_importers.py`: fetch refuses `http`, other hosts, non-book paths, off-site redirects (more than 3 hops) and pages over 3 MB
- [X] T012 [US1] Made-up pages `tests/fixtures/pages/databazeknih.html`, `martinus.html`, `pantarhei.html` following `research.md`, with parse tests in `tests/test_importers.py` for every field each page has
- [X] T013 [P] [US1] In `tests/test_web.py`: preview saves nothing; save inserts; same ISBN (with or without hyphens) or same title and author (ignoring case, including `Č`) updates and keeps points and notes unless changed; unsupported site lists the three sites; failed cover still saves; edit changes the new fields

### Implementation

- [X] T014 [US1] In `src/readback/importers/__init__.py`: `BookRecord`, `ImportError_`, registry, JSON-LD `Book` helper (`@type` may be a list), and safe fetch with `httpx` (manual redirects, each hop checked before the request, streamed caps, user agent `readback/<version>`)
- [X] T015 [US1] `src/readback/importers/databazeknih.py`: path `/prehled-knihy/…`; series and the full annotation from the HTML; page count left empty
- [X] T016 [US1] In `src/readback/books.py` add `save_imported_book` (upsert by ISBN with hyphens and spaces removed, else title and author compared with `casefold()`) and `update_book_details`; tests in `tests/test_books.py`
- [X] T017 [US1] In `src/readback/web/books_routes.py`: `POST /parent/books/link`, `/parent/books/page` (parse only; site taken from `<link rel="canonical">` and checked like a pasted link) and `/parent/books/save`; download the cover at preview time from the processor's image hosts; accept an uploaded cover
- [X] T018 [US1] `src/readback/web/templates/book_preview.html` (title, authors, ISBN, cover, annotation, genres, publisher, year, pages, series, points; says when it will update an existing book) and the link and saved-page forms in `templates/books.html`
- [X] T019 [US1] `GET, POST /parent/books/<id>/edit` in `src/readback/web/books_routes.py` with `templates/book_edit.html`; show covers on the parent books list
- [X] T020 [US1] Delete the book's cover file when a book is removed, in `src/readback/web/app.py`
- [X] T021 [P] [US1] `src/readback/importers/martinus.py`: image host `mrtns.sk`; genre from `BreadcrumbList`, year and series from the HTML; register it
- [X] T022 [P] [US1] `src/readback/importers/pantarhei.py`: path `/<digits>-<slug>`; ISBN from `gtin`; author `neuvedený` means empty; genre is the last breadcrumb before the title; ignore `og:url`; register it
- [X] T023 [US1] Check the three parsers against real pages by hand (paste databazeknih and martinus; upload the owner's saved pantarhei file) and record the result in `specs/002-books-diary-badges/quickstart.md`

**Checkpoint**: US1 works on its own.

## Phase 4: User Story 2 - Reading diary and notes (P2)

**Goal**: notes, one diary entry per book by level, bonus, finish dates, re-reads, printing.

**Independent test**: set a level, add a note, save half an entry, finish it later, open the print page. Needs no US1.

### Tests

- [X] T024 [P] [US2] In `tests/test_diary.py`: required fields per level (table in `data-model.md`); half-filled entries persist; bonus awarded once, not again after edit, revoke or level change; amount 0 awards nothing
- [X] T025 [US2] In `tests/test_diary.py` and `tests/test_manual.py`: finish date from diary or log, else today; future date refused; re-read only for a finished book, never on the first finish date, once per date, no points
- [X] T026 [P] [US2] In `tests/test_web.py`: book page, note, diary, picture upload (non-image or over 8 MB keeps the typed text), print page has no navigation, diary and notes text never appears in the quiz prompt

### Implementation

- [X] T027 [US2] `src/readback/diary.py`: notes with `activity` rows, levels, save entry (incomplete allowed), completeness (all of the level's fields; picture only at level 1; `sentence` never), bonus from setting `diary_bonus` (default 1, 0 or more), revoke
- [X] T028 [US2] In `src/readback/diary.py` and `src/readback/points.py`: finish dates (`points_ledger.finished_on`, copied from a diary date when logging or passing a quiz, updated when the diary date changes, never in the future) and `record_reread`
- [X] T029 [US2] Child routes in `src/readback/web/diary_routes.py` per `contracts/web-routes.md`: book page, note, diary, finished, reread, print; add the optional date to `POST /reader/<id>/manual` in `src/readback/web/app.py`
- [X] T030 [US2] `src/readback/web/templates/book_page.html` (notes visible beside the form for the child's level) and links to it, plus the date field, in `templates/reader.html`
- [X] T031 [US2] `src/readback/web/templates/diary_print.html` and print styles in `src/readback/web/static/style.css`
- [X] T032 [US2] Parent routes (level, bonus amount, revoke) in `src/readback/web/diary_routes.py` with `templates/parent_diary.html`, linked from `templates/parent.html`
- [X] T033 [US2] Delete diary pictures when a book is removed (`src/readback/web/app.py`) and when a picture is replaced (`src/readback/diary.py`)

**Checkpoint**: US2 works on its own.

## Phase 5: User Story 3 - New badges (P3)

**Goal**: 38 new badges; earned plus 3 closest on the shelf; family badges.

**Independent test**: prepared history, compare the shelf with FR-024. Needs Phase 2; diary and note badges need US2's writers, and variety badges are only useful with book data (US1 or the edit page).

### Tests

- [X] T034 [US3] In `tests/test_badges.py`: for each of the 45 badges a history just below and just at its rule, by inserting rows directly
- [X] T035 [US3] In `tests/test_badges.py`: streaks and week runs stay after breaking; summer and winter (December with the following January–February) count per season and can repeat; hours and days in local time (set `TZ`); hidden badges absent until earned; re-reads count only for the badges in FR-026; family month needs at least two children existing by that month

### Implementation

- [X] T036 [US3] Add `group`, `hidden` and `times` to `Badge` in `src/readback/models.py`; create `src/readback/badges.py` and move the existing 7 rules there unchanged, with `rewards.badges_for` delegating (existing `tests/test_rewards.py` stays green; "this week" uses the finish date)
- [X] T037 [US3] Books, points and variety badges in `src/readback/badges.py`: genres compared with `casefold()`, the whole author field is one author, pages and genres missing do not count, "Stroj času" is finish year minus publication year over 30
- [X] T038 [US3] Habit, diary, quiz and surprise badges in `src/readback/badges.py`: longest-ever runs, ISO weeks, note after 20:00 or before 8:00 local, diary activity on 24–26 December
- [X] T039 [US3] Family badges `family_badges(conn)` in `src/readback/badges.py`: "Čitateľská rodina" and "Rodinná knižnica" (50 finished books together)
- [X] T040 [US3] Show earned plus the 3 closest visible badges in `templates/reader.html` and `templates/reports.html`, family badges in `templates/dashboard.html`, styles in `static/style.css`; tests in `tests/test_web_rewards.py`

**Checkpoint**: all three stories work.

## Phase 6: Polish

- [X] T041 [P] Update `SPEC.md` (layout, data model, routes, which sites are read and when) and `README.md` (new features, `TZ` for Docker, where covers and pictures are kept and backed up)
- [X] T042 [P] Add 0.3.0 to `CHANGELOG.md` and bump the version in `pyproject.toml` and `src/readback/__init__.py`
- [ ] T043 Run every scenario in `quickstart.md` on a copy of a database, in `sk` and `en`, at 360 px with scripting off, and in Docker with `TZ` set; confirm `docker build` serves `/healthz`

## Dependencies

```text
Setup → Foundational → US1 ─┐
                     → US2 ─┼→ US3 → Polish
                            ┘
```

- US1 and US2 are independent. Both touch `web/app.py`, `i18n.py` and `tests/test_web.py`, so parallel work there needs merging.
- US3 comes last: it uses US2's diary and notes and US1's book data.
- Inside US1: T014 before T015, T021, T022; T016 before T017; T017 before T018.
- Inside US2: T027 and T028 before T029; T029 before T030–T032.

## Parallel examples

- **US1**: T011 and T013 together; T012 follows T011 in the same test file. After T014, T021 and T022 can run together.
- **US2**: T026 beside T024; T025 shares `test_diary.py` with T024.
- **US3**: no [P] tasks; the work is mostly in one module.
- **Polish**: T041 and T042.

## Implementation strategy

1. **MVP**: Phases 1–3 up to T020 (databazeknih only). Usable, but the feature is not done until all three sites work.
2. Add T021–T023.
3. Add US2, then US3, checking each story's independent test.
4. Polish.
