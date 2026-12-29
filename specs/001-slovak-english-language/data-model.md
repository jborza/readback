# Data Model: Slovak and English Language

No database change and no migration. Stored data is never translated (FR-009).

| Item | Where | Values / rules |
|---|---|---|
| Language | `Settings.lang` from `READBACK_LANG` | `sk` (default) or `en`; other values stop startup |
| Text | `i18n.py`, Slovak dictionary | English source → Slovak string; `{name}` placeholders must match |
| Counted word | same dictionary | English (one, many) → Slovak (1; 2–4; 0 and 5+; fraction) |
