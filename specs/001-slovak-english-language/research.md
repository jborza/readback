# Research: Slovak and English Language

## R1. How texts are translated
- **Decision**: One module `src/readback/i18n.py`. The English text is the key: `t("Added reader {name}.", name=name)`. English returns the key; Slovak looks it up in a dictionary.
- **Rationale**: English output stays exactly as today (SC-002) and existing tests keep passing. A missing Slovak entry is found by scanning the sources for `t(...)` / `tn(...)` literals (FR-008). No dependency.
- **Alternatives**: symbolic keys with two dictionaries (every English text moves, more churn); Flask-Babel / gettext (new dependency or compiled catalogs, ruled out).
- **Rule**: `t()`/`tn()` take string literals only, so the scan sees them all. Texts held in tables (stickers, quiz statuses) are wrapped where the table is defined with a no-op marker `N_()`.

## R2. Which language is active
- **Decision**: `t()` reads the language from the running Flask app's settings; outside an app context it is English.
- **Rationale**: library messages raised in `points.py`, `books.py`, `review.py` and others are translated on web pages and stay English on the command line, with no global state and no extra parameter through every function.
- **Alternatives**: passing `lang` everywhere (wide signature changes, breaks SPEC contracts); a module global (leaks between apps in tests).
- **Exception**: quiz prompts take the language explicitly, so `readback generate` also drafts in the chosen language.
- **Accepted**: validation problems sent back to the model in the repair turn are then Slovak inside an otherwise English prompt.

## R3. Setting
- **Decision**: `READBACK_LANG` = `sk` (default) or `en`; anything else raises `ValueError` in `load_settings`, like the other settings. `Settings` gains `lang: str = "sk"`; test fixtures that build `Settings` directly set `lang="en"`.

## R4. Plurals, numbers, dates
- **Decision**: `tn(one, many, n)` returns the word or phrase for `n`. Slovak has four forms: exactly 1; 2–4; 0 and 5 or more; fraction. The fraction rule applies to the number as displayed (2.0 counts as 2).
- **Decision**: template filters in `web/app.py` format numbers (Slovak decimal comma) and dates (`29. 12. 2026`, week label `29. 12.`). Every visible number that can have a decimal goes through them; values of number inputs keep a dot, as HTML requires.
- **Alternatives**: the `locale` module (depends on OS locales that slim containers lack).

## R5. Fonts
- **Decision**: add Latin Extended subsets of Fraunces and Nunito (same weights as the current files, woff2, SIL OFL) with their own `@font-face` blocks and `unicode-range`.
- **Rationale**: the current rules cover only U+0000–00FF and a few others.
- **Open at implementation**: the two font files must be downloaded; ask the user first.

## R6. Text outside templates and Python
- `style.css` has visible English words in `content:`; take them from `data-` attributes set by the template.
- Flask's built-in 404/405/500 pages are English; register one translated error page.
- `nib.svg` has a `<title>`, but it is shown through `<img alt>`, which is translated; the file stays.

## R7. Wording
- Avoid gendered past tense when addressing the child ("Výborne, Ema!" rather than "Zvládol si to").
- Book data, names, notes, drafted quizzes and the CSV export are not translated.
- The Slovak texts need one read-through by the user, a native-speaker check no test can do.
