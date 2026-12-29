# Implementation Plan: Slovak and English Language

**Branch**: `001-slovak-english-language` | **Date**: 2026-12-29 | **Spec**: [spec.md](spec.md)

## Summary

One installation setting, `READBACK_LANG=sk|en` (default `sk`). A small `i18n.py` translates texts keyed by their English wording, so English stays as it is today. Web pages, flash and error messages, badges and quiz prompts use it; filters format numbers and dates; Latin Extended font subsets are added. Decisions: [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.10+
**Primary Dependencies**: Flask 3, httpx (no new ones)
**Storage**: SQLite, unchanged
**Testing**: pytest; no network
**Target Platform**: self-hosted server or Docker
**Project Type**: server-rendered web app with CLI
**Performance Goals**: none beyond today (a dictionary lookup per text)
**Constraints**: works without JavaScript; fits 360 px; no external requests from pages
**Scale/Scope**: 12 templates, about 25 routes, a few hundred texts

## Constitution Check

The constitution is still the blank template, so it sets no gates. Checked instead against the rules in `SPEC.md` and `plan.md`: no new runtime dependency, pages work without JavaScript, no schema change, documentation updated. **Pass**, before and after design.

## Project Structure

```text
specs/001-slovak-english-language/
  plan.md  research.md  data-model.md  quickstart.md  contracts/ui-language.md

src/readback/
  i18n.py                 # new: t, tn, N_, current language, Slovak texts, number/date formats
  config.py               # READBACK_LANG, Settings.lang
  rewards.py              # badges, sticker labels, week labels
  points.py books.py review.py arbookfind.py
  quiz/validate.py quiz/generate.py   # messages
  quiz/prompts.py         # language of the drafted quiz
  web/app.py              # messages, filters, template globals, error page
  web/templates/*.html    # all texts; new error.html
  web/static/style.css fonts.css fonts/*latin-ext*.woff2

tests/
  test_i18n.py            # new: completeness, plurals, formats
  conftest.py test_web.py test_web_rewards.py test_e2e.py   # lang="en"; Slovak checks
  test_config.py test_quiz_generate.py
SPEC.md README.md CHANGELOG.md
```

**Structure Decision**: keep the existing single package; one new module.

## Implementation Order

1. Setting and `i18n.py` with plural, number and date formats, plus tests.
2. Templates, filters, CSS words, error page (child screens first, then parent).
3. Messages and badges in Python; quiz prompt language.
4. Fonts.
5. Completeness test, Slovak page walk-through, documentation.

The completeness test is what makes steps 2 and 3 safe: every wrapped literal without a Slovak entry fails it. It cannot see a text that was never wrapped, so a Slovak walk-through of every page is also required ([quickstart.md](quickstart.md)).

## Risks

- A missed, unwrapped text shows English. Mitigation: walk-through.
- Slovak wording and grammar need the user's read-through.
- Font download needs the user's permission.
- `SPEC.md` calls its repository layout fixed; this adds `i18n.py`, `error.html` and `test_i18n.py`, so the layout section is updated too.

## Complexity Tracking

None.
