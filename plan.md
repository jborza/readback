# Readback po slovensky: plan

Status: **draft for review.** Nothing here is built yet. Lines marked **Default** are
choices made for you; change any of them before work starts.

## Goal

A child reads a book, keeps a Slovak reading diary (čitateľský denník) with notes,
collects badges and fills a reading bingo. A parent adds books by pasting a link.
Quizzes are a bonus, drafted by a local model.

## Rules for every phase

- Everything the child or parent sees is available in Slovak (default) and English.
- No new runtime dependencies (SPEC.md: Flask + httpx only). Pages work without JavaScript.
- Badges and bingo progress are computed from history, like badges today.
- Database changes migrate an existing file in place (schema v3), with a test.
- A child's name, notes and diary are never sent to the model.
- SPEC.md, README.md and CHANGELOG.md are updated with each phase.

## Order

| # | Phase | Why here |
|---|---|---|
| 1 | Slovak and English | Most important; later screens are then written in Slovak from the start |
| 2 | Add book by link | Diary and bingo need good book data |
| 3 | Diary and notes | Main new feature for the child |
| 4 | Badges | Uses diary data |
| 5 | Bingo | Uses book data and finished books |
| 6 | Quizzes per book | Least important; needs an experiment first |
| 7 | Parent lock | Small and independent; can be done at any time |

## 1. Slovak and English

Decided: Slovak, with English kept as an option.

**Default:** one setting for the whole installation, `READBACK_LANG=sk|en` (default
`sk`), no per-child switcher. No translation library: one `i18n.py` with a
dictionary of texts and a `t()` helper used by templates and Python. A test fails
if a text has no Slovak version. Every later phase adds both languages.

- Templates, `<html lang>` set from the setting, flash and error messages (`web/app.py`), badge and
  milestone texts (`rewards.py`), review validation messages.
- **Fonts:** the bundled Fraunces and Nunito files cover only basic Latin (see
  `static/fonts.css`). Letters such as č, ď, ľ, š, ť, ž would fall back to another
  font. Add the Latin Extended subsets.
- Dates as `29. 12. 2026` in Slovak (today: English month names).
- Plurals need a helper: 1 bod, 2–4 body, 0 and 5+ bodov; same for kniha/knihy/kníh.
- Quiz prompt asks for the chosen language (`quiz/prompts.py`).
- Existing tests run with `en`; add Slovak checks.

Done when: with `sk` no English is left on any page, with `en` it reads as today, and
diacritics render in the bundled fonts.

## 2. Parent adds a book by link

Example: `https://www.databazeknih.cz/prehled-knihy/zvireci-agenti-novi-kamaradi-462723`

Decided: several book sites are supported, each with its own processor. First
databazeknih.cz, martinus.sk and pantarhei.sk.

Flow: parent pastes the link in `/parent/books` → Readback picks the processor by the
link's address → it fetches that one page →
shows an editable preview with the cover → parent sets points and saves.

### Processors

One module per site in `importers/`, plus a short registry. Each processor declares
which addresses it accepts and turns a fetched page into the same book record.
Fetching, address checks, size limit, cover download, preview and saving are shared,
so adding a site means one new file, one registry line and one saved test page.

A shared helper reads schema.org `Book` data (JSON-LD); a processor adds only what its
site does differently. A link to an unsupported site gets a message listing the
supported ones.

### databazeknih.cz

The page has a schema.org `Book` block (JSON-LD), checked on the example:

| Field | Source |
|---|---|
| Title, authors | JSON-LD `name`, `author` |
| ISBN | JSON-LD `isbn` |
| Cover | JSON-LD `image`, downloaded and stored next to the database |
| Annotation | JSON-LD `description` is cut to 300 characters; take the longer text from the page, or the parent pastes it. Czech on this page |
| Genres, publisher, publication date | JSON-LD |
| Page count | Not in that block or the main page text; parent types it |
| Series | Visible on the page, not in JSON-LD; optional |

New book fields: `cover`, `genres`, `year`, `pages`, `series` (optional), `source_url`.

### martinus.sk

**Not checked yet.** Before writing its processor: look at a sample book page for the
available fields, and read `robots.txt` and the terms of use. A Slovak annotation and
page count would be useful if present.

### pantarhei.sk

Example: `https://www.pantarhei.sk/719695-doba-ladova-nove-dobrodruzstva`

**The site blocks automated requests.** A test fetch of this page was refused by its
Cloudflare protection (HTTP 403, "you have been blocked"), so Readback would likely be
refused too. `robots.txt` does not forbid book pages, but Readback will not disguise
itself as a browser to get around the block. The page's fields are therefore unchecked.

So this processor works from a **saved page**: the parent opens the book in their own
browser, saves it (Save page as, HTML only) and uploads the file in `/parent/books`.
The same preview follows. Size limit; scripts in the file are never run or shown.
The cover may be refused as well; then the parent uploads a picture of it.

Before building: save the example page once and check which fields it holds, and read
the site's terms of use. Asking the shop for permission or a data feed is the other
option.

The upload path is shared, so it also works for any supported site that starts
blocking requests.

### All sites

Safety and behaviour:
- Each processor accepts only `https` book pages on its own site (for databazeknih:
  `/prehled-knihy/…`), checked again after redirects, so the form cannot be used to
  fetch other addresses. Limit response size.
- One page per click, no crawling. databazeknih's `robots.txt` does not forbid book
  pages; its terms of use have **not** been read. Check both for every new site.
- If the page layout changes, show a readable error and leave the manual form usable.
- A book with the same ISBN is updated, not duplicated.
- Tests parse a small saved example per site; no network.

Other sites or a library catalogue can be added later the same way.

## 3. Čitateľský denník and notes

Modelled on [Čtenda](https://ctenda.cz) (emoji rating, difficulty, favourite
character, best moment, shelf for parent and school) and the age guide you pasted.

The parent picks a diary level for each child; no birth dates. Decided: the children
span all ages, so **all four levels are built**.

| Level | Fields (child writes) |
|---|---|
| 1 (5–7, predškoláci, 1. ročník) | Názov, obrázok z príbehu, smajlík. Parent helps with autor and one dictated sentence |
| 2 (2.–3. ročník) | + hlavné postavy, o čom je kniha (2–3 vety), čo sa mi páčilo / nepáčilo |
| 3 (4.–5. ročník) | + dej vlastnými slovami, obľúbená postava a prečo, najsilnejší moment, odporučil/a by som ju kamarátovi |
| 4 (2. stupeň) | + žáner a téma, môj názor s odôvodnením, porovnanie s inou knihou alebo filmom |

- **One diary entry per child per book**, can be saved half-done and finished later.
  All levels also get: smiley, difficulty (ľahká / akurát / ťažká), date finished.
- **Notes (poznámky):** short entries while reading, with optional page number.
  Listed with the book and visible while writing the diary entry.
- **Picture (level 1):** photo or scan upload, images only, size-limited.
  **Default:** no drawing canvas (would need JavaScript).
- **Print:** a print-friendly page per child, to bring to school (print to PDF).
- Saving an entry does not replace "finished": the book's points still come from quiz
  or manual log.
- Decided: a **complete** entry (all fields of the child's level) earns a small bonus,
  once per child per book. **Default:** 1 point, the parent can change it (0 turns it
  off) and can take a bonus back. The bonus is stored with the diary entry, not in the
  points ledger, so it does not count as another finished book. Totals, goals, weekly
  reports and point badges include it.

**Default:** not in the first version: voice recording, barcode scanning, class features.

Note: there are no child logins, so anyone using the app can open a sibling's diary.

## 4. New badges

Today there are 7: first finish, 3 books, 10 books, 100 points, a book this week, a 100%
quiz and reaching the goal. These add 40. Names are suggestions; each gets an English one.

Ideas borrowed from: [Čtenda](https://ctenda.cz) (a sash of badges and a dragon that
grows), [Beanstack](https://beanstack.com/features/reading-motivation-gamification)
(hidden achievements, shared goals, activity badges) and
[Microsoft Reading Coach](https://support.microsoft.com/en-us/education/learning-accelerators/earning-badges-and-unlocking-story-elements-with-reading-coach)
(3, 5 and 10 day streaks).

**Books and points**

| Badge | Earned when |
|---|---|
| 🏅 Pätka | 5 books |
| 🎖️ Štvrťstovka | 25 books |
| 👑 Polstovka | 50 books |
| 🐉 Dračí poklad | 100 books |
| 💰 Pokladnica | 250 points |
| 💎 Klenotnica | 500 points |

**Variety** (needs book data from phase 2)

| Badge | Earned when |
|---|---|
| 🗺️ Objaviteľ | 4 genres |
| 🧭 Svetobežník | 8 genres |
| 🔁 Do tretice | 3 books of one series |
| ✒️ Verný čitateľ | 3 books by one author |
| 🆕 Nový hlas | 10 different authors |
| 📏 Hrubá kniha | a book over 200 pages |
| 🧱 Tehla | a book over 400 pages |
| 📄 1000 strán | 1000 pages in total |
| 🕰️ Stroj času | a book published more than 30 years ago |

**Habit**

| Badge | Earned when |
|---|---|
| 🌱 Tri dni | a note or diary entry 3 days in a row |
| 🔥 Šesť dní | 6 days in a row |
| ⚡ Dva týždne | 14 days in a row |
| 📅 Celý mesiac | a book finished in each of 4 weeks in a row |
| 🏖️ Prázdninový čitateľ | 3 books in July and August |
| ❄️ Zimný čitateľ | 3 books from December to February |

**Diary and notes** (phase 3)

| Badge | Earned when |
|---|---|
| ✍️ Prvý zápis | first complete entry |
| 📓 Kronikár | 5 entries |
| 📚 Letopisec | 20 entries |
| 💭 Zvedavec | 10 notes |
| 🔍 Detektív | 50 notes |
| 🎨 Ilustrátor | 5 pictures added |
| 🤝 Odporúčač | 3 books recommended to a friend |
| ⚖️ Kritik | 10 books rated |
| 🧗 Výzva | finished a book marked "ťažká" |

**Quiz** (never required for any other badge)

| Badge | Earned when |
|---|---|
| 🎯 Trojitý zásah | three 100% quizzes |
| 💪 Nevzdávam sa | passed a quiz after failing it |

**Bingo** (phase 5)

| Badge | Earned when |
|---|---|
| 🎱 Bingo! | first line |
| 🌟 Plná karta | a whole card |

**Surprises** (hidden until earned)

| Badge | Earned when |
|---|---|
| 🦉 Nočná sova | a note written after 20:00 |
| 🐓 Ranné vtáča | a note written before 8:00 |
| 🎄 Sviatočné čítanie | a diary entry on 24–26 December |
| 🔂 Ešte raz | a second finished reading of the same book |

**Together** (shown to the whole family)

| Badge | Earned when |
|---|---|
| 👨‍👩‍👧 Čitateľská rodina | every child finishes a book in the same month |
| 🏰 Rodinná knižnica | 50 books together |

How it works:
- The child's shelf shows earned badges and the next 3 closest ones, not all of them.
- **Default:** an earned badge stays earned, so a broken streak takes nothing away.
  "Book this week" stays the one badge that comes and goes, as today.
- Seasonal badges can be earned again each year.
- "Ešte raz" needs re-reads to be recorded; today a book is logged once per child.
- Hours and night/morning badges use local time (stored times are UTC).

Not included: minutes read or reading speed (nothing measures them), and leaderboards
between siblings of different ages.

Later idea: activity badges the parent confirms (read aloud to someone, visited the
library). These would be the one kind that is stored instead of computed.

## 5. Čitateľské bingo

- Decided: one card per child. It is 4×4. Each square is a task, for example: *kniha o zvieratách,
  kniha od slovenského autora, kniha s modrou obálkou, prvý diel série, kniha staršia
  ako tvoji rodičia, čítal/a si nahlas niekomu.*
- The child taps a square and picks one of their finished books. One book fills one
  square per card. **Default:** the child decides whether the book fits; the parent can
  undo a square. No automatic matching.
- A full row, column or diagonal is a bingo; a full card gets its own celebration.
- Tasks come from a built-in list of about 40 (Slovak and English), picked at random per card. The
  parent can swap a task or write their own, and start a new card.

Storage: `bingo_cards(reader, created)` and `bingo_squares(card, position, task, book)`.

## 6. Quizzes per book with a local Qwen 3.5 9B

Connecting it needs no code. Any OpenAI-compatible server works:

```bash
export READBACK_LLM_BASE_URL=http://<host>:11434/v1
export READBACK_LLM_MODEL=<model name your server lists>
export READBACK_LLM_TIMEOUT=300
```

**The problem is not the connection, it is what the model knows.** Today the prompt
holds title, author, grade, points and parent notes, and asks for facts from the
story. A 9B model most likely has never seen a book like *Zvířecí agenti*, so it
would invent plausible questions. The annotation alone covers only the setup.

Decided: a quiz is generated only from **source text the parent provides**, either
or both of:

1. **Summary or pasted pages** in a "Podklady pre kvíz" field per book. The
   annotation is added automatically.
2. **The entire book text**, uploaded as `.epub` or `.txt` from a copy you own.

- The prompt says: ask only about what is in this text, answer in the chosen language.
- Too little text → fewer questions, or a message asking for more.
- Parent review before the child sees it stays as it is.

**Whole books do not fit in one request**, and some servers silently cut off what does
not fit. So a full book is processed in parts:

1. Extract chapters; drop front and back matter (copyright, dedication, contents).
2. Pick the question count by length: 5 (short book), 10 (chapter book), 20 (long novel).
3. Cut the book, in order, into that many equal segments. **Default:** send at most
   about 6,000 tokens per segment; from a longer segment take one stretch of that size.
4. One call per segment, one question each, about a concrete event or action (not theme
   or author intent), with wrong answers built from names and things in that excerpt.
5. The model also returns `source_quote`, the sentence that proves the answer. Readback
   checks that it really occurs in the segment and retries once, else drops the
   question. This catches invented quotes, not wrong answers.
6. A last pass removes duplicate questions and simplifies wording for the age. Its
   output is checked again, since it can introduce mistakes.
7. The parent reviews every question and sees its quote beside it.

Temperature drops from 0.4 to 0.2 for quizzes. Ask for a JSON schema where the server
supports it, keeping today's fallback where it does not. Generation runs in the
background and the page shows progress. A short summary stays a single call.

- EPUB is read with the standard library (zip + HTML parser), with a size limit.
  No PDF and no DRM-protected files.
- The text is stored next to your database, is never shown to the child, and goes only
  to the model address you configure. With a remote address it leaves your network.
- SPEC.md lists "no book text ingestion" as a non-goal, and README.md says book text is
  never sent. Both change in this phase.

First experiment, before building: run 3 books (one Slovak, one Czech annotation,
one well-known classic) and check the Slovak grammar and whether answers are true. Include one whole book, to
see how long it takes.
Run the same books through Gemma 4 E4B as well; switching is only a setting, so keep
whichever writes better Slovak. If neither is good enough, try a larger model. Also check whether your server lets you
turn off "thinking" output for this model; it slows generation.

## 7. Parent lock

Today an unlocked browser stays unlocked, and PIN guesses are unlimited.

- **Lock button** in the parent area, shown when `READBACK_PARENT_PIN` is set. It
  forgets the unlock in that browser.
- **Attempt limit. Default:** after 5 wrong PINs, wait 5 minutes. Counted by the server
  for the whole installation, so clearing cookies does not reset it. A restart does.
  A child can therefore also lock the parent out for those 5 minutes.
- **Changing the PIN locks open sessions.** The unlock remembers which PIN it was made
  with and is ignored after a change.
- Both texts in Slovak and English; tests for lock, limit and PIN change.

Done when: after "Lock", `/parent` asks for the PIN again, and a sixth guess is refused.
