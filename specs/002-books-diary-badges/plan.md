# Implementation Plan: Books by Link, Reading Diary and New Badges

**Branch**: `002-books-diary-badges` | **Date**: 2026-12-29 | **Spec**: [spec.md](spec.md)

## Summary

Three additions in order: per-site importers with an editable preview; notes and a level-based diary with a small bonus and finish dates; 38 more derived badges. Additive schema v3. Decisions: [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.10+
**Primary Dependencies**: Flask 3, httpx (no new ones)
**Storage**: SQLite (schema v3); cover and picture files next to the database
**Testing**: pytest (292 pass today); no network
**Target Platform**: self-hosted server or Docker
**Project Type**: server-rendered web app with CLI
**Performance Goals**: none beyond today; badges recomputed per page view
**Constraints**: works without JavaScript; fits 360 px; pages make no external requests; Slovak and English
**Scale/Scope**: one family; about 15 new routes, 5 new tables

## Constitution Check

The constitution is still the blank template, so it sets no gates. Checked against `SPEC.md`: no new runtime dependency, no JavaScript needed, child text never reaches the model. **Pass**, before and after design.

Two `SPEC.md` rules change and must be updated with the code: the fixed repository layout, and "public pages are read only when a parent asks" now also covers three book sites.

## Project Structure

```text
specs/002-books-diary-badges/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  contracts/web-routes.md

src/readback/
  importers/__init__.py      # new: registry, BookRecord, JSON-LD helper, safe fetch
  importers/databazeknih.py martinus.py pantarhei.py
  files.py                   # new: save, check and delete covers and pictures
  diary.py                   # new: levels, notes, entries, bonus, finish dates, re-reads
  badges.py                  # new: catalog and counters (rules move out of rewards.py)
  db.py models.py books.py points.py rewards.py i18n.py
  web/app.py                 # shared setup; new routes go to the two files below
  web/books_routes.py diary_routes.py
  web/templates/             # book_preview, book_edit, book_page, diary_print, parent_diary + changes

tests/
  test_importers.py test_files.py test_diary.py test_badges.py + migration and web tests
  fixtures/pages/            # made-up pages per site
SPEC.md README.md CHANGELOG.md
```

**Structure Decision**: one package as today. `web/app.py` is already 834 lines, so new routes get their own files.

## Implementation Order

1. Schema v3, migration test, `point_events` in every points sum.
2. **Books**: shared fetch and parsing, databazeknih, preview/save/edit, covers; then martinus; then pantarhei.
3. **Diary**: finish dates and re-reads, notes, entries, pictures, bonus, print.
4. **Badges**: existing 7 moved unchanged, then the 38, then shelf and family views.
5. Documentation, version 0.3.0, Slovak and English walk-through.

Steps 3 and 4 do not wait for martinus or pantarhei.

## Risks

- **pantarhei.sk** terms have not been read; the sample page is in hand. The saved page is the owner's and stays out of git; tests use a made-up page.
- **martinus.sk** terms forbid copying content without written permission; the owner chose to import annotation and cover anyway, for private family use.
- A site layout change breaks its processor; tests with made-up pages will not notice. Manual adding stays.
- No logins and no form tokens, as today: anyone on the network can edit a diary.
