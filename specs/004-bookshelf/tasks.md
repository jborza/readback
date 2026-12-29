# Tasks: Bookshelf and shelf decorations

**Input**: `specs/004-bookshelf/` (spec, plan, research, data-model, contracts/pages.md, quickstart)

**Tests**: included; the project is test-covered and `plan.md` requires a migration test.
Run with `.venv/bin/pytest -q` (392 passed before phase 7; all must still pass).

**Rules for every task**: no new dependencies, no JavaScript, no external requests. Every new
visible text goes through `t()` / `N_()` and gets a Slovak entry in `src/readback/i18n.py`
(a test fails otherwise). Follow `docs/DESIGN.md`.

## Phase 1: Setup

- [X] T001 Create branch `004-bookshelf` from `003-parent-lock` (it holds the unmerged phases 2–4 and 7). Never commit `demo.db`.

There is no foundational phase: each story brings what it needs.

## Phase 2: User Story 1, the shelf (P1, MVP)

**Goal**: finished books stand as covers on wooden shelves; clicking one opens its details.

**Independent test**: quickstart scenarios 1–4.

- [X] T002 [US1] Write failing tests in `tests/test_bookshelf.py` (use the `client`, `web_settings`, `rows` helpers from `tests/test_web_books.py`, as `tests/test_web_diary.py` does): newest `day` first, then ledger `created_at`; correcting a finish date reorders; a re-read adds no second book; the mark is the diary smiley, else quiz stars, else nothing; a book without a cover renders its title and author; each book links to `/reader/<id>/book/<book_id>`; the count uses `tn('book','books', n)`; no books shows the empty shelf; the book page shows `books.summary`, and for a finished book points, stars and "Take it again" only if an approved quiz exists; `books.notes` (parent notes) never appears on either page.
- [X] T003 [US1] Create `src/readback/bookshelf.py` with `finished(conn, reader_id, book_id=None) -> list[dict]`, replacing the nested `passed_books` in `src/readback/web/app.py`. Query `points_ledger l` joined with `books b` and `attempts a`, LEFT JOIN `diary_entries d` on reader and book. Keys: `book_id, title, author, cover, day, created_at, points, stars, smiley`. `day` = `l.finished_on` or `models.local_day(l.created_at)`; `stars` = `rewards.stars(correct, total)` when `a.kind == 'quiz'`, else 0; `smiley` = `d.smiley` or `''`. Sort by `(day, created_at, l.id)` descending.
- [X] T004 [US1] In `src/readback/web/app.py` `reader_home`, use `bookshelf.finished`, delete `passed_books`, keep `passed_ids` and `stickers`, and drop the per-item `quiz_id` loop.
- [X] T005 [US1] In `src/readback/web/templates/reader.html` replace the `finished-list` block (keep `<h2 id="finished">`) with `<ul class="bookshelf">`: one `<li><a href=book_page>` per book. With a cover: `<img src=url_for('stored_file', kind='covers', name=cover) alt="">` plus `<span class="sr-only">` title; add the sticker emoji (`aria-hidden`) only if `stickers[id].custom`. Without: a `drawn-cover` span with visible title, author and the book's sticker (`aria-hidden`). Under it the smiley, or `★`/`☆` marked `aria-hidden` plus `sr-only` "{n} out of 3 stars". Last `<li aria-hidden="true">` holds `nib.svg` with `alt=""`. After the list, the number of books. Empty state: empty plank, Nib, and today's message and button unchanged.
- [X] T006 [US1] In `src/readback/web/static/style.css` add `.bookshelf`: `display:flex; flex-wrap:wrap; align-items:flex-end; row-gap:0`, items of one fixed height (CSS variables for row and plank height), planks as a `repeating-linear-gradient` on the list using `--leather` with a `--bark` edge. Covers 8.5rem high, `object-fit:contain; object-position:bottom`, rounded corners; at least three per shelf at 360px. Links at least 44px wide with the existing focus ring. Lift on `:hover`, `:focus-visible` and `:active` only inside `@media (prefers-reduced-motion: no-preference)`. Remove the `.finished-list` and `.stamp-finished` rules, including those in media queries, after `grep -rn` confirms no other template uses them.
- [X] T007 [US1] In `book_page` in `src/readback/web/diary_routes.py` pass `done` (first item of `bookshelf.finished(db, reader_id, book_id)`, or `None`) and `quiz_id` (approved quiz for the book via `review.list_approved`, or `None`).
- [X] T008 [US1] In `src/readback/web/templates/book_page.html` show `book.summary` under an "About the book" heading when it is not empty; when `done`, show points, stars (same accessible pattern as T005), the date with `short_date`, and a "Take it again" button to `quiz_form` when `quiz_id`.
- [X] T009 [US1] Add the new Slovak texts to `src/readback/i18n.py` ("About the book" → "O knihe", and any other new string), then run the whole test suite.

**Checkpoint**: phase 8 of `plan.md` is done and can ship.

## Phase 3: User Story 2, decorations and spines (P2)

**Goal**: badges unlock decorations the child can put on the shelf; some books stand spine-out.

**Independent test**: quickstart scenarios 5, 6 and 9. Needs US1.

- [X] T010 [US2] Add failing tests to `tests/test_bookshelf.py`: a decoration is offered only when its badge is earned and is not shown until ticked; POST saves and replaces the set; locked or unknown keys are ignored; unknown reader gives 404; a chosen decoration whose badge is lost is hidden but stays stored; `arrange` puts one decoration after every third book and leftovers at the end (also with zero books); `spine` is true exactly when `book_id % 4 == 0`.
- [X] T011 [P] [US2] Add a failing test to `tests/test_migration.py`: a database without `shelf_decorations` gains it on `init_db` and keeps its readers, books and points; deleting a reader removes their rows.
- [X] T012 [US2] In `src/readback/db.py` add to `SCHEMA` `CREATE TABLE IF NOT EXISTS shelf_decorations (reader_id INTEGER NOT NULL REFERENCES readers(id) ON DELETE CASCADE, decoration TEXT NOT NULL, PRIMARY KEY (reader_id, decoration));`, add it to `TABLES`, and mention it in the v3 history note.
- [X] T013 [P] [US2] Draw eight original SVGs in the style of `static/nib.svg` (same palette and outline, about 96×120 viewBox, bottom-aligned, no text) in `src/readback/web/static/decor/`: `plant, globe, magnifier, paints, quill, lantern, cat, dragon` (`.svg`). Add `"static/decor/*.svg"` to `package-data` in `pyproject.toml`.
- [X] T014 [US2] In `src/readback/bookshelf.py` add `DECORATIONS` as `(key, badge_id, name)`: plant/`first_finish`/N_("Potted plant"), globe/`explorer`/N_("Globe"), magnifier/`curious`/N_("Magnifying glass"), paints/`illustrator`/N_("Paint pots"), quill/`first_entry`/N_("Ink and quill"), lantern/`six_days`/N_("Lantern"), cat/`five_books`/N_("Sleeping cat"), dragon/`dragon_hoard`/N_("Little dragon"). Add `chosen(conn, reader_id) -> set`, `save(conn, reader_id, keys, unlocked)` (delete then insert `keys & unlocked` inside `db.transaction`), and `arrange(books, decorations) -> list` (pure; one decoration after every third book, rest at the end). Add `spine = book_id % 4 == 0` to the dicts from `finished`.
- [X] T015 [US2] In `src/readback/web/app.py`: in `reader_home` compute `badges_for` once, derive unlocked keys from earned badge ids, pass `shelf_items = bookshelf.arrange(passed, [chosen ∩ unlocked, in DECORATIONS order])` and the form data (unlocked, chosen; for locked ones the badge name and description). Add `POST /reader/<int:reader_id>/shelf`: `require_reader` (404), `bookshelf.save` with `request.form.getlist("decoration")` and the unlocked keys, redirect to `reader_home` with anchor `shelf`.
- [X] T016 [US2] In `src/readback/web/templates/reader.html` loop over `shelf_items`: decorations as `<li><img src=url_for('static', filename='decor/'+key+'.svg') alt=t(name)></li>`; spine books as a link showing the title vertically plus the same rating mark. Below the shelf add `<details id="shelf"><summary>` "Decorate my shelf" with a form of checkboxes (checked if chosen), a Save button, and each locked decoration as a shadow image (`alt=""`) with its name, badge name and badge description. Show it even with no books.
- [X] T017 [US2] In `src/readback/web/static/style.css` style spines (`writing-mode:vertical-rl`, at least 44px wide, same height as covers, long titles ellipsized, `--card` text on `--leather`, `--moss` or `--ember-cta` chosen by `book_id % 3`), decorations on the plank, the form (rows at least 44px high) and locked shadows (`filter:brightness(0); opacity:.25`).
- [X] T018 [US2] Add Slovak texts to `src/readback/i18n.py`: the eight names (Kvetináč s rastlinou, Glóbus, Lupa, Farbičky v kelímkoch, Atrament a brko, Lampáš, Spiaca mačka, Dráčik) and "Decorate my shelf" → "Vyzdob si poličku", plus any other new string. Run the whole test suite.

## Phase 4: Polish

- [X] T019 [P] Update `SPEC.md` (new table, `POST /reader/<id>/shelf`, reader page), `README.md` (bookshelf and decorations) and `CHANGELOG.md` (`[Unreleased]`).
- [X] T020 [P] Update `docs/DESIGN.md`: add a short bookshelf section (wood tokens, lift only without reduced motion, spines) and remove the `.stamp-finished` mentions.
- [X] T021 [P] In `plan.md` mark phases 8 and 9 done; note that the bingo trophy belongs to phase 5.
- [X] T022 Walk through `specs/004-bookshelf/quickstart.md` in a browser in `sk` and `en`, at 360px and with scripting off, using a copy of the data. Note that `docs/media/reader.png` shows the old list and needs a new screenshot.

## Dependencies

T001 → US1 (T002–T009, in order; T006 may run beside T007–T008) → US2 (T010–T018) → Polish.
Within US2: T012 before T014 → T015 → T016; T017 and T018 after T016.

## Parallel opportunities

- US1: T006 beside T007–T008.
- US2: T011 and T013 beside T010.
- Polish: T019, T020, T021.

## Strategy

Ship US1 first (that is phase 8), check it, then US2.
