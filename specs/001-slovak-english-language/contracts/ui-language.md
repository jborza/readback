# Contract: language behavior

## Setting
`READBACK_LANG=sk|en`, unset or blank means `sk`. Invalid: `ValueError` naming both accepted values.

## Python interface (`readback/i18n.py`)
| Call | Returns |
|---|---|
| `t(text, **values)` | text in the active language, placeholders filled |
| `tn(one, many, n)` | the word or phrase that goes with `n` (without the number) |
| `N_(text)` | `text` unchanged; marks a table entry for the completeness check |

Active language: the running app's setting; English outside an app. `t`, `tn` are available in templates.

## Pages
- `<html lang="sk|en">`.
- No route, form field name or URL changes.

## Formats
| | en | sk |
|---|---|---|
| Date | Dec 29, 2026 | 29. 12. 2026 |
| Week label | Dec 29 | 29. 12. |
| Number | 1.5 | 1,5 |
| Points | 1 point, 3 points | 1 bod, 3 body, 5 bodov, 1,5 bodu |
| Percent | 75% | 75 % |

## Unchanged in both languages
Command-line output, logs, CSV import column names, CSV export headers and values, stored data.

## Quiz generation
The request states the language for prompts, choices and explanations. JSON keys stay English.
