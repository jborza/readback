# Implementation Plan: Bookshelf and shelf decorations

**Branch**: `004-bookshelf` (from `003-parent-lock`) | **Date**: 2026-12-29 |
**Spec**: [spec.md](spec.md)

## Summary

Replace the finished-books list with a CSS-only wooden shelf, reuse the existing book page for
details, then add badge-unlocked decorations (one new table) and spine-out books.

## Technical Context

**Language/Version**: Python, Flask, Jinja (as in `pyproject.toml`)
**Primary Dependencies**: none new
**Storage**: SQLite; one new table, `shelf_decorations`
**Testing**: pytest (`.venv/bin/pytest -q`), plus a browser check from `quickstart.md`
**Target Platform**: self-hosted web app; phone (360 px) and desktop browsers
**Project Type**: server-rendered web app
**Performance / Scale**: a family; up to a few hundred books on one shelf. No pagination.
**Constraints**: no JavaScript, no external requests, `docs/DESIGN.md`

## Constitution Check

`.specify/memory/constitution.md` is still the empty template, so it sets no gates. The
"Rules for every phase" in `plan.md` are used instead:

| Rule | Before research | After design |
|---|---|---|
| Slovak and English | pass | pass: new texts go through `i18n.py` |
| No new dependencies, works without JavaScript | pass | pass: CSS, forms, links |
| Progress computed from history | pass | pass: unlocks come from badges; only the choice is stored |
| Database migrates in place, with a test | pass | pass: `CREATE TABLE IF NOT EXISTS`, test in `test_migration.py` |
| Name, notes, diary never sent to the model | pass | pass: no model calls |
| SPEC, README, CHANGELOG updated | pass | planned |

## Project Structure

```text
specs/004-bookshelf/          spec, plan, research, data-model, contracts/, quickstart

src/readback/bookshelf.py     NEW: finished books for the shelf, decoration list, placing
src/readback/db.py            + shelf_decorations
src/readback/i18n.py          + Slovak texts
src/readback/web/app.py       reader_home uses bookshelf; + POST /reader/<id>/shelf
src/readback/web/diary_routes.py         book_page passes finish details
src/readback/web/templates/reader.html   shelf and decoration form
src/readback/web/templates/book_page.html  annotation, points, stars, take again
src/readback/web/static/style.css        shelf styles; remove finished-list and stamp
src/readback/web/static/decor/*.svg      NEW: 8 drawings
pyproject.toml                package-data: static/decor/*.svg
tests/test_bookshelf.py       NEW
docs/DESIGN.md, SPEC.md, README.md, CHANGELOG.md
```

**Structure Decision**: the existing single package. The module is `bookshelf.py` because
`badges.shelf()` already uses the name `shelf`.

## Order of work

1. Phase 8: `bookshelf.finished()`, shelf template and styles, book page. Shippable alone.
2. Phase 9: table, decoration list and drawings, form, placing, spines.
3. Documents and the browser check.
