---
description: "Task list: Slovak and English language"
---

# Tasks: Slovak and English Language

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/ui-language.md](contracts/ui-language.md), [quickstart.md](quickstart.md)

**Tests**: included (FR-008 requires an automated translation check).

**Format**: `[ID] [P?] [Story?] Description`. [P] = can run in parallel.

## Rules for every task that adds or changes text

- Wrap interface text in `t("English text", name=value)`; the English wording stays exactly as it is today.
- Counted words use `tn("point", "points", n)`, which returns the word only, never the number.
- Arguments of `t`/`tn`/`N_` are plain string literals (no f-strings, no `+`).
- **In the same task**, add the Slovak entry to `src/readback/i18n.py`, so `tests/test_i18n.py` stays green.
- Slovak wording: correct diacritics; no gendered past tense toward the child ("Výborne, {name}!"); never decline a name ("Polička: {name}", not a possessive).
- Do not translate book data, reader names, notes, quiz content, emoji, "Readback", "Nib".
- A task is done when `.venv/bin/pytest -q` passes. Exception: T003, T006, T009 and T020 write failing tests first; each is done when its new tests fail for the expected reason and all other tests pass.

## Phase 1: Setup

- [X] T001 Create branch `001-slovak-english-language` from `main`; run `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]' && .venv/bin/pytest -q` and note the passing test count as the baseline (no file changes)
- [X] T002 Before any code change, write a throwaway script outside the repository (scratch directory) that builds a temp database (books from `examples/books.example.csv`, one reader with a goal, one manual read, one draft and one approved quiz, one submitted attempt), requests every GET page from `src/readback/web/app.py` with the Flask test client, and saves each page's visible text plus `alt`, `aria-label`, `title` and `placeholder` values; also submit every POST route once with valid input (a count of 1 where there is a count) and once with invalid input, and save the flashed messages; keep the script and save the output as the English baseline for T025

## Phase 2: Foundational (blocks all stories)

- [X] T003 [P] Add failing tests to `tests/test_config.py`: `load_settings({}).lang == "sk"`; blank means `sk`; `en` and `sk` accepted; `de` raises `ValueError` whose message names `sk` and `en`
- [X] T004 Implement in `src/readback/config.py`: `Settings.lang: str = "sk"` (last field), read `READBACK_LANG` with `_text`, raise `ValueError` for values other than `sk`/`en`
- [X] T005 Add `lang="en"` to the `Settings(...)` built in `tests/conftest.py`, `tests/test_web.py`, `tests/test_web_rewards.py` and `tests/test_e2e.py`
- [X] T006 [P] Create `tests/test_i18n.py` (failing): (a) collect every literal argument of `t`, `tn`, `N_` from `src/readback/**/*.py` with `ast` and from `web/templates/*.html` with `jinja2.Environment().parse(...)` / `find_all(nodes.Call)`, assert each has a Slovak entry; fail on f-string or concatenated arguments; (b) `{placeholders}` in each Slovak string equal those of the English; (c) `tn` in Slovak gives bod/body/body/bodov/bodov/bodu for 1, 2, 4, 0, 5, 1.5 (2.0 counts as 2); English gives "point" only for 1; (d) outside an app context `t` returns English; inside an app with `lang="sk"` Slovak; (e) a `Markup` value is inserted unescaped while the other values are escaped
- [X] T007 Create `src/readback/i18n.py`: `SK` dict (`str -> str` for `t`; `(one, many) -> (form1, form2_4, form0_5, fraction)` for `tn`); `current_language()` returning `current_app.config["READBACK_SETTINGS"].lang` when `flask.has_app_context()`, else `"en"`; `t(text, **values)` (format placeholders only when values are given; if any value has `__html__`, use `markupsafe.escape(text).format(**values)`); `tn(one, many, n)` choosing the form from `n` rounded to one decimal; `N_(text)` returning `text`; `format_number(value)` (current `points` filter logic, decimal comma in `sk`); `format_date(datetime)` (`Dec 29, 2026` / `29. 12. 2026`); `format_day(datetime)` (`Dec 29` / `29. 12.`)
- [X] T008 In `src/readback/web/app.py`: add `t`, `tn` to `app.jinja_env.globals`; make the `short_date` and `points` filters use `format_date` and `format_number`; add filter `num` (decimal mark only, no rounding change) for other decimals; expose `lang` to templates

**Checkpoint**: tests pass; English output unchanged.

## Phase 3: User Story 1 - Child uses Readback in Slovak (P1) 🎯 MVP

**Goal**: dashboard, reader page, quiz and result are fully Slovak, and new quizzes are drafted in Slovak.

**Independent test**: with the default setting, log a finished book and take a quiz; no English interface text.

- [X] T009 [US1] Add failing tests to `tests/test_web.py` using `build_settings(tmp_path, lang="sk")`: `<html lang="sk">`; dashboard, reader page, quiz form and result show Slovak headings; 1/3/5/1.5 points read "1 bod", "3 body", "5 bodov", "1,5 bodu"; a date reads like "29. 12. 2026"; in `tests/test_quiz_generate.py`, `build_prompt(book, 3, lang="sk")` asks for Slovak, `lang="en"` for English, and JSON keys stay English; logging the same book twice flashes a Slovak message; `GET /nothing` returns a Slovak 404 page
- [X] T010 [US1] Translate `src/readback/web/templates/base.html`: `<html lang="{{ lang }}">`, title, skip link, brand subtitle, nav labels and `aria-label`, footer
- [X] T011 [US1] Translate `src/readback/web/templates/dashboard.html` (hero, ribbon counts with `tn`, reader cards, "Recently read" log, badges, image `alt`)
- [X] T012 [US1] Translate `src/readback/web/templates/reader.html`: all text and `aria-label`s, "{name}'s shelf", "by {author}", goal card, percentages as `t("{n}%", ...)` ("75 %" in Slovak), badge progress through `|num`, "Finished" stamp, manual log form
- [X] T013 [US1] Translate `src/readback/web/templates/quiz.html` and `result.html`, including `aria-label`s, "(no answer)", the screen-reader-only score lines, and every decimal (`"%.1f"|format`, `"%.2f"|format`) through `|num`
- [X] T014 [US1] Move the English words in CSS `content:` to data attributes: in `src/readback/web/static/style.css` use `content: attr(data-show)` / `attr(data-hide)` on `.answer-review > summary::after` and `attr(data-viewing)` on `.review-question:target h2::after`; set the translated attributes in `templates/result.html` (`<summary>`) and `templates/review.html` (question `<h2>`)
- [X] T015 [US1] Translate badge names and descriptions in `_evaluate` in `src/readback/rewards.py` (keep the English "Reach your {goal} point goal.", which is already correct for 1; word the Slovak so it needs no plural noun)
- [X] T016 [US1] Translate child-facing messages: flashes "Pick a book to log." and "Logged. +{points} {noun}." in `src/readback/web/app.py` (`noun=tn("point", "points", n)`, `format_number`, so English reads "+1 point"), and every `ValueError` text in `src/readback/points.py`
- [X] T017 [US1] Create `src/readback/web/templates/error.html` (extends `base.html`, link back to the dashboard) and register one handler for 404, 405 and 500 in `src/readback/web/app.py` that renders it with the right status code
- [X] T018 [US1] In `src/readback/quiz/prompts.py` add `lang: str = "en"` to `build_prompt` and add a rule that prompts, choices and explanations are written in Slovak or English while JSON keys stay as shown; pass `settings.lang` from `generate_quiz` in `src/readback/quiz/generate.py`, including the repair turn
- [X] T019 [US1] **Ask the user before downloading.** Add Latin Extended woff2 subsets of Fraunces and Nunito (SIL OFL) as `src/readback/web/static/fonts/fraunces-500-latin-ext.woff2` and `nunito-400-latin-ext.woff2`; add matching `@font-face` blocks in `static/fonts.css` for every existing weight with `unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF`; verify č ď ľ ĺ ň ŕ š ť ž in headings and body in the browser with no network. If the user declines the download, skip this task, record that SC-003 is not met, and continue

**Checkpoint**: child screens are usable in Slovak; this is the MVP.

## Phase 4: User Story 2 - Parent manages books and quizzes in Slovak (P2)

**Goal**: every parent screen and message is Slovak.

**Independent test**: visit each parent screen and trigger each success and error message.

- [X] T020 [US2] Add failing tests in `tests/test_web.py`: with `lang="sk"` check wrong PIN, duplicate reader, non-CSV import, delete without confirmation and each parent page heading
- [X] T021 [US2] Translate `src/readback/web/templates/parent.html`, `unlock.html`, `goals.html` and `reports.html` (all `tn` counts including "approved quiz", percentages, `avg_score`, `goal_progress.percent` through `|num`, `aria-label`s without declined names)
- [X] T022 [US2] Translate `src/readback/web/templates/books.html`, `ar.html` and `review.html`: quiz status badges (mark `draft/approved/rejected/archived` with `N_` instead of `|capitalize` alone), sticker option labels via `t(label)` with `STICKERS` labels and "reader's pick" marked `N_` in `src/readback/rewards.py`, `book_level` and `"%.2f"|format(book.points)` through `|num` (number input values keep a dot), placeholders, confirmations
- [X] T023 [US2] Translate every remaining flash and error string in `src/readback/web/app.py` (PIN, reader, review, import summary, generation, AR, goals, sticker, delete); "Goal set to {points} {noun}." takes `noun=tn("point", "points", n)`; where a message includes a system, network or server detail (`{type}: {exc}`), translate the sentence and pass the detail through unchanged
- [X] T024 [US2] Translate user-visible messages in `src/readback/quiz/validate.py`, `quiz/generate.py` (`QuizGenerationError` texts and the `_MalformedResponse` texts inserted into them; HTTP bodies, raw model replies and exception details pass through unchanged), `review.py`, `books.py` (import and add errors, "row {line}: {error}"), `arbookfind.py` (`ArBookFindError` texts) and `rewards.py` (goal and sticker errors); format week labels in `weekly_points` with `format_day`. Command-line output in `cli.py` stays unchanged

**Checkpoint**: no English interface text anywhere in Slovak mode.

## Phase 5: User Story 3 - Family keeps English (P3)

**Goal**: `READBACK_LANG=en` behaves as before.

**Independent test**: compare English pages with the T002 baseline.

- [X] T025 [US3] Re-run the T002 script with `lang="en"` and diff against the baseline; fix every difference in the file that causes it (expected: none, apart from the current date and singulars for a count of 1)
- [X] T026 [P] [US3] Add to `tests/test_i18n.py`: with `READBACK_LANG` unset, `readback import-books` output and a failing row's error message are English

## Phase 6: Polish

- [X] T027 [P] Update `SPEC.md`: `READBACK_LANG` row, `Settings.lang`, `build_prompt` language, new files `i18n.py`, `templates/error.html`, `tests/test_i18n.py` in the layout, and the rule that new text needs a Slovak entry
- [X] T028 [P] Update `README.md` (configuration table, how to keep English) and `CHANGELOG.md` (Unreleased: Slovak and English; **existing installations switch to Slovak unless `READBACK_LANG=en`**)
- [X] T029 Run the walk-through in `specs/001-slovak-english-language/quickstart.md` in the browser, including 360 px width; fix any English text or overflow in the affected template or `static/style.css`
- [ ] T030 Run `.venv/bin/pytest -q` and `docker build .`; confirm `git diff main` adds no dependency in `pyproject.toml`, no `<script>` in `web/templates/` and no change to `src/readback/db.py`; open a database created before the change with `lang="sk"` and `lang="en"` and confirm its rows are unchanged; then ask the user to read through the Slovak texts in `src/readback/i18n.py`

## Dependencies and order

- Phase 1 → Phase 2 → US1 → US2 → US3 → Polish.
- US2 needs `base.html` (T010) and the status/CSS work (T014) from US1. US3 needs US1 and US2 finished, since it checks that they changed nothing in English.
- Within Phase 2: T003 → T004 → T005; T006 → T007 → T008.

## Parallel opportunities

Limited: almost every translation task adds entries to `i18n.py`, so T010–T017 and T021–T024 run one at a time.

- Phase 2: T003 and T006 together.
- US1: T019 (fonts) alongside any translation task.
- Polish: T027 and T028 together.

## Implementation strategy

1. **MVP**: Phases 1–3 (T001–T019). Stop, try the child screens in Slovak.
2. Add US2, then confirm English with US3.
3. Polish and release. Parent screens are still partly English after the MVP alone.
