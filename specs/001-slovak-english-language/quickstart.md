# Quickstart: validate Slovak and English

## Setup
```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pytest -q
```
Expected: all tests pass, including completeness of translations.

## Slovak walk-through (default)
```bash
READBACK_DB=/tmp/readback-demo.db .venv/bin/readback import-books examples/books.example.csv
READBACK_DB=/tmp/readback-demo.db READBACK_PARENT_PIN=1234 .venv/bin/readback serve
```
At http://127.0.0.1:5057:
1. Wrong PIN, then right PIN.
2. Add a reader, add the same name again, set and clear a goal.
3. Log a finished book twice; check badges, "bod/body/bodov", date format.
4. Import a non-CSV file; open reports, books, catalog search, review and quiz screens (quiz screens need a model).
5. Open a missing page such as `/nothing`.
6. Repeat the child screens at 360 px width; check č ď ľ ň ŕ š ť ž use the same typeface.

Expected: no English anywhere except book data and the name "Readback".

## English
Restart with `READBACK_LANG=en`: screens read as before the change.

## Bad value
`READBACK_LANG=de .venv/bin/readback serve` refuses to start and names `sk`, `en`.

See [contracts/ui-language.md](contracts/ui-language.md) for expected formats.
