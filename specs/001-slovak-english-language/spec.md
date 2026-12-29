# Feature Specification: Slovak and English Language

**Feature Branch**: `001-slovak-english-language`

**Created**: 2026-12-29

**Status**: Draft

**Input**: User description: "@plan.md slovak and english language" (section 1 of plan.md)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Child uses Readback in Slovak (Priority: P1)

A child opens Readback and sees everything in Slovak: their page, goal, badges, quizzes, results and messages, with correct diacritics, plural forms, numbers and dates.

**Why this priority**: The readers are Slovak children. Later features (diary, bingo) are written in Slovak from the start on top of this.

**Independent Test**: With the default setting, go through the dashboard, a reader page, logging a finished book, taking a quiz and seeing the result; no English interface text appears.

**Acceptance Scenarios**:

1. **Given** no language is configured, **When** any page is opened, **Then** all interface text is in Slovak and the page is marked as Slovak for browsers and screen readers.
2. **Given** a reader has 1, 3, 5 or 1.5 points, **When** the points are shown, **Then** they read "1 bod", "3 body", "5 bodov" and "1,5 bodu".
3. **Given** a book was finished on 29 December 2026, **When** the date is shown, **Then** it reads "29. 12. 2026".
4. **Given** text containing č, ď, ľ, ň, ŕ, š, ť, ž, **When** it is shown in headings or body text, **Then** those letters use the same typeface as the rest, including with no internet connection.

---

### User Story 2 - Parent manages books and quizzes in Slovak (Priority: P2)

A parent uses every parent screen (unlock, review queue, quiz editing, books, import, catalog search, goals, reports) in Slovak, including confirmations and error messages.

**Why this priority**: The parent needs it too, but can cope with English for a while; the child cannot.

**Independent Test**: Visit each parent screen and trigger each success and error message; all are in Slovak.

**Acceptance Scenarios**:

1. **Given** the language is Slovak, **When** an action fails (wrong PIN, bad import file, invalid question, quiz generation error), **Then** the message is in Slovak.
2. **Given** the language is Slovak, **When** the parent generates a quiz, **Then** the drafted questions, choices and explanations are requested in Slovak and still go to parent review.

---

### User Story 3 - Family keeps English (Priority: P3)

The person who installs Readback chooses English, and everything behaves as it does today.

**Why this priority**: Keeps the existing experience available; it already works.

**Independent Test**: Set the language to English and compare the screens with the current version.

**Acceptance Scenarios**:

1. **Given** the language is set to English, **When** any page is opened, **Then** wording and date style match the current version.
2. **Given** the language is set to English, **When** a quiz is generated, **Then** it is requested in English.

### Edge Cases

- An unsupported language value: Readback refuses to start and names the accepted values.
- Switching language on an existing installation: interface text and computed items (badges, milestones, reports) follow the new language; titles, notes, names, catalog summaries and already drafted quizzes stay as written.
- Points are fractional (for example 2.5): the number uses the local decimal mark and the matching noun form.
- Text addressing the child must not assume gender; prefer neutral wording over "čítal/a".
- The model answers in another language despite the request: parent review is the safeguard; no automatic detection.
- Messages drawn by the browser itself (such as "please fill in this field") follow the browser's language, not Readback's.
- Slovak texts are often longer than English: screens must still fit a 360 px wide phone.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST offer Slovak and English, chosen by one installation-wide setting, with Slovak as the default.
- **FR-002**: All interface text a child or parent sees MUST be shown in the chosen language: pages, titles, buttons, labels, accessibility text, confirmations, success and error messages, review validation problems, badges, milestones and reports.
- **FR-003**: Each page MUST declare its language.
- **FR-004**: Counted nouns (at least points, books, and every other counted word on screen) MUST use correct forms for each language, including Slovak forms for 1, 2–4, 0 and 5+, and fractions. In English, a count of exactly 1 takes the singular, also where the current version shows the plural ("+1 points").
- **FR-005**: Dates and decimal numbers MUST follow the chosen language; Slovak dates read "29. 12. 2026".
- **FR-006**: Both bundled typefaces MUST display all Slovak letters in every weight used, without downloading anything from the internet.
- **FR-007**: Quiz generation MUST ask for the chosen language.
- **FR-008**: A missing translation in either language MUST be caught by the automated checks before release.
- **FR-009**: Changing the language MUST NOT alter stored data.
- **FR-010**: All pages MUST keep working without JavaScript, and no new runtime dependency may be added.
- **FR-011**: Project documentation (specification, readme, changelog) MUST describe the setting and note that existing installations switch to Slovak on upgrade unless English is chosen.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: With Slovak chosen, a walk through every page and message finds 0 English interface texts; technical error details (see Assumptions) do not count.
- **SC-002**: With English chosen, every screen and message reads as in the current version, except that counts of 1 now use the singular (FR-004).
- **SC-003**: 100% of Slovak letters on screen appear in the intended typefaces.
- **SC-004**: 100% of interface texts exist in both languages.
- **SC-005**: A child can log a finished book and take a quiz in Slovak without an adult translating.

## Assumptions

- One language per installation; no per-child or per-visitor switcher.
- Command-line output, logs, and the column headers of the exported reading log stay English (operator-facing).
- Content people or catalogs provided is never machine-translated.
- Technical error details that come from the system, the network or the quiz server stay as received; the sentence around them is translated.
- Other languages (including Czech) are out of scope.
- Later plan phases add their own texts in both languages.
