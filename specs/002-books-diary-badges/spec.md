# Feature Specification: Books by Link, Reading Diary and New Badges

**Feature Branch**: `002-books-diary-badges`

**Created**: 2026-12-29

**Status**: Draft

**Input**: User description: "2,3,4" (phases 2, 3 and 4 of `plan.md`: parent adds a book by link; reading diary and notes; new badges)

## Clarifications

### Session 2026-12-29

- Q: Which date says when a child finished a book, for badges? → A: The date the child gives (diary or when logging, not in the future); otherwise the day it was logged.
- Q: How are genres counted for the genre badges? → A: Free text, exactly as written; only capital letters are ignored.
- Q: What does reading a book again count for? → A: "Ešte raz" plus the weekly, summer, winter and family month badges; not book or page totals.
- Q: Which book sites must work before the feature is done? → A: All three: databazeknih.cz, martinus.sk and pantarhei.sk.
- Q: Who can earn the "Odporúčač" badge? → A: All levels; levels 1 and 2 get a yes/no "would I recommend it" question.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Parent adds a book by link (Priority: P1)

A parent pastes the address of a book page from a supported book shop or book database. Readback reads that one page, shows an editable preview with the cover, and the parent sets the points and saves.

**Why this priority**: The diary and many badges need good book data (cover, genres, pages, series, year).

**Independent Test**: Paste a supported book address, correct a field in the preview, save, and see the book with its cover on the shelf.

**Acceptance Scenarios**:

1. **Given** a parent on the books page, **When** they paste a supported book address, **Then** an editable preview shows the title, authors, ISBN, cover and other details found, and nothing is saved yet.
2. **Given** a preview, **When** the parent sets points and saves, **Then** the book appears on the shelf with the edited values and a link to its source.
3. **Given** an unsupported site, **When** the parent pastes its address, **Then** they see a message listing the supported sites.
4. **Given** a site that refuses automated reading, **When** the parent uploads a page they saved from their own browser, **Then** the same preview follows.
5. **Given** a book with the same ISBN is already on the shelf, **When** the parent saves, **Then** that book is updated and no second copy appears.

---

### User Story 2 - Child keeps a reading diary and notes (Priority: P2)

While reading, a child writes short notes. After or during reading, they fill in one diary entry per book, with fields that match their age level. It can be saved half-done. A parent sets each child's level and the family can print a child's diary for school.

**Why this priority**: The main new feature for the child.

**Independent Test**: Set a child's level, add a note to a book, save a partial entry, finish it later, and open the printable page. Works with books added by hand, without Story 1.

**Acceptance Scenarios**:

1. **Given** a child and a book, **When** they add a note with an optional page number, **Then** it is listed with the book and visible while writing the diary entry.
2. **Given** a partly filled entry, **When** the child saves and returns later, **Then** everything entered is still there.
3. **Given** every field of the child's level is filled, **When** the entry is saved, **Then** it is marked complete and the bonus point is added once.
4. **Given** a complete entry whose bonus was awarded, **When** it is edited and saved again, **Then** no second bonus is added.
5. **Given** a level 1 child, **When** they upload a photo of their drawing, **Then** it appears in the entry and on the printed page.
6. **Given** a child's diary, **When** someone opens the printable page and prints it, **Then** it shows the entries without navigation or controls.

---

### User Story 3 - Child collects new badges (Priority: P3)

A child sees the badges they have earned and the three they are closest to. New badges reward books, points, variety, regular habit, diary work, quizzes and surprises, and some are shared by the whole family.

**Why this priority**: Motivation on top of the other two; several badges use their data.

**Independent Test**: With prepared reading history, open a child's shelf and compare the earned and upcoming badges with the table in FR-024.

**Acceptance Scenarios**:

1. **Given** a child with 4 finished books, **When** a fifth is finished, **Then** the 5-books badge is shown as earned.
2. **Given** an earned 3-day streak badge, **When** the streak later breaks, **Then** the badge stays.
3. **Given** a surprise badge not yet earned, **When** the child views badges, **Then** it is not shown in any form.
4. **Given** every child finishes a book in the same month, **When** anyone views the family badges, **Then** the family badge is earned.
5. **Given** history recorded before this feature, **When** badges are first shown, **Then** badges already met by that history are earned.

### Edge Cases

- The page layout changed or required data is missing: a readable error, and adding a book by hand still works.
- The address redirects off the supported site, is not secure (`https`), is not a book page, or the response is too large: refused.
- A matching book already exists (same ISBN, or same title and author): the preview says so and keeps its current points and notes unless the parent changes them.
- The cover cannot be downloaded: the book can still be saved, and the parent can upload a picture.
- A saved page contains scripts: they are never run or shown.
- An uploaded picture is not an image or is too large: refused with a message, and the rest of the entry is kept.
- The parent changes a child's level: already written text is kept; completeness uses the new level; an awarded bonus stays.
- The parent deletes a book or a child: their notes, entries, pictures and bonus go too.
- Deleting data, correcting a finish date or taking back a bonus may remove a badge that depended on it. A broken streak or the passage of time does not.
- A book with unknown pages, genres, series or year does not count toward badges that need that value.
- There are no child logins, so anyone using the app can open a sibling's diary (accepted).

## Requirements *(mandatory)*

### Functional Requirements

**All three stories**

- **FR-001**: Everything a child or parent sees MUST be available in Slovak and English.
- **FR-002**: Every page MUST work with scripting disabled.
- **FR-003**: Existing data MUST be kept and upgraded in place.
- **FR-004**: A child's name, notes and diary MUST never be sent to the quiz model.

**Adding books**

- **FR-005**: Parents MUST be able to add a book by pasting its page address from databazeknih.cz, martinus.sk or pantarhei.sk.
- **FR-006**: Readback MUST fetch only that one book page (and its cover), only over `https`, only from the supported site (checked again after redirects), with a size limit.
- **FR-007**: Readback MUST NOT disguise itself to get around a site's block. Parents MUST be able to upload a saved page from any supported site instead.
- **FR-008**: Before saving, parents MUST see an editable preview: title, authors, ISBN, cover, annotation, genres, publisher, year, page count, series and points.
- **FR-009**: Books MUST store cover, genres, year, page count, series and source address, all optional. Parents MUST be able to fill or change them on books already on the shelf.
- **FR-010**: Saving a book with an ISBN already on the shelf MUST update that book.
- **FR-011**: Failures MUST show a readable message and leave manual adding usable.

**Diary and notes**

- **FR-012**: Parents MUST be able to set each child's diary level (1 to 4).
- **FR-013**: Each child MUST have at most one diary entry per book, savable when incomplete and editable later.
- **FR-014**: Entry fields MUST follow the level; each level adds to the one below. All levels have title and author (taken from the book), smiley, difficulty (easy / just right / hard), date finished, and would I recommend it to a friend (yes / no).

  | Level | Typical age | Adds |
  |---|---|---|
  | 1 | 5–7 | picture from the story, one optional sentence the parent writes down |
  | 2 | grades 2–3 | main characters, what the book is about, what I liked and did not like |
  | 3 | grades 4–5 | plot in own words, favourite character and why, strongest moment |
  | 4 | lower secondary | genre and theme, my opinion with reasons, comparison with another book or film |

- **FR-015**: An entry is complete when all fields of the child's level are filled. The picture is required only at level 1; the dictated sentence is never required.
- **FR-016**: Children MUST be able to add short notes to a book, with an optional page number.
- **FR-017**: Pictures MUST be uploads of images only, with a size limit.
- **FR-018**: Each child MUST have a print-friendly diary page.
- **FR-019**: A complete entry MUST earn a bonus once per child per book: 1 point by default. Parents MUST be able to change the amount (0 turns it off) and take a bonus back; a taken-back bonus is not re-awarded.
- **FR-020**: The bonus MUST count in totals, goals, weekly reports and point badges, and MUST NOT count as a finished book. Saving an entry does not mark the book finished.

**Badges**

- **FR-021**: The 7 existing badges MUST keep working. "Book this week" still comes and goes.
- **FR-022**: Badges MUST be derived from recorded history. Once earned, a badge stays (except as in Edge Cases). Seasonal badges can be earned again each year.
- **FR-023**: A child's shelf MUST show earned badges and the 3 closest unearned ones, never unearned surprises. Family badges are shown to the whole family.
- **FR-024**: These 38 badges MUST be added, each with a Slovak and an English name:

  | Group | Badge (Slovak name): earned when |
  |---|---|
  | Books and points | Pätka: 5 books · Štvrťstovka: 25 books · Polstovka: 50 books · Dračí poklad: 100 books · Pokladnica: 250 points · Klenotnica: 500 points |
  | Variety | Objaviteľ: 4 genres · Svetobežník: 8 genres · Do tretice: 3 books of one series · Verný čitateľ: 3 books by one author · Nový hlas: 10 different authors · Hrubá kniha: a book over 200 pages · Tehla: a book over 400 pages · 1000 strán: 1000 pages in total · Stroj času: a book published more than 30 years before it was finished |
  | Habit | Tri dni / Šesť dní / Dva týždne: a note or diary entry 3 / 6 / 14 days in a row · Celý mesiac: a book finished in each of 4 weeks in a row · Prázdninový čitateľ: 3 books in July and August · Zimný čitateľ: 3 books from December to February |
  | Diary and notes | Prvý zápis: first complete entry · Kronikár: 5 complete entries · Letopisec: 20 complete entries · Zvedavec: 10 notes · Detektív: 50 notes · Ilustrátor: 5 pictures · Odporúčač: 3 books recommended to a friend · Kritik: 10 books rated (smiley) · Výzva: finished a book marked hard |
  | Quiz | Trojitý zásah: three 100% quizzes · Nevzdávam sa: passed a quiz after failing it |
  | Surprises (hidden) | Nočná sova: a note written after 20:00 · Ranné vtáča: a note written before 8:00 · Sviatočné čítanie: a diary entry on 24–26 December · Ešte raz: a second finished reading of the same book |
  | Family | Čitateľská rodina: every child finishes a book in the same month · Rodinná knižnica: 50 books together |

- **FR-025**: No badge outside the Quiz group may require a quiz.
- **FR-026**: A finished re-read of a book MUST be recordable. It earns no points. It counts for "Ešte raz", "Celý mesiac", the summer and winter badges and "Čitateľská rodina", and not for book, page or variety totals.
- **FR-027**: Times and days used by badges MUST be local time, not universal time.
- **FR-028**: A book's finish date MUST be the date the child gives, in the diary or when logging the book, and otherwise the day it was logged. Future dates MUST be refused. A wrong date MUST be correctable. Badges that depend on finish dates use this date; reports and goals keep using the day points were earned.
- **FR-029**: Genres MUST be free text, as imported or typed. Genre badges count distinct genres, ignoring only capital letters, so different spellings or languages count separately.

### Key Entities

- **Book**: existing book, plus cover, genres, year, page count, series, source address.
- **Child (reader)**: existing profile, plus diary level.
- **Diary entry**: one per child and book; level fields, picture, completeness, bonus awarded or taken back.
- **Note**: child, book, text, optional page, time written.
- **Finished reading**: child, book, finish date, date logged; more than one per child and book is possible.
- **Badge**: name in both languages, rule, group, hidden or not. Not stored per child.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A parent adds a book from a supported page in under 1 minute, typing no more than points and page count when the page lacks them.
- **SC-002**: For each supported site's sample page, title, authors and every other field present on that page fill in correctly.
- **SC-003**: A level 1 child with a parent's help completes an entry in under 10 minutes.
- **SC-004**: No diary text entered and saved is ever lost, including half-done entries.
- **SC-005**: Each of the 45 badges is earned exactly when its rule is met, checked with prepared histories.
- **SC-006**: In Slovak mode no English text appears on any new page, and the reverse.
- **SC-007**: All existing books, points and badges are unchanged after the upgrade.

## Assumptions

- The choices marked **Default** in `plan.md` are accepted.
- A child starts at level 2 until the parent changes it.
- The bonus amount is one setting for the family.
- Bingo (phase 5) and its two badges are out of scope, as are quiz changes (phase 6) and parent lock (phase 7).
- Not included: voice recording, barcode scanning, drawing in the browser, class features, minutes or reading speed, leaderboards, parent-confirmed activity badges.
- Local time is the time zone of the machine running Readback.
- martinus.sk book pages and robots rules were checked and allow one-page reading.
- pantarhei.sk refused a test fetch, so it works from saved pages; a saved sample page has been checked, its terms have not been read. databazeknih.cz terms were only skimmed.
- martinus.sk's terms forbid copying its content without written permission. The project owner chose to import annotation and cover anyway, for the family's private use.
- The feature is not done until all three sites work (pantarhei.sk through saved pages is enough). If a site's terms or pages make that impossible, this requirement is decided again by the project owner.
