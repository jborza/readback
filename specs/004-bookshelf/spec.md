# Feature Specification: Bookshelf and shelf decorations

**Feature**: `004-bookshelf` | **Date**: 2026-12-29 | **Status**: Draft

**Source**: `plan.md`, sections 8 and 9 (look, sketches and wording live there).

## User stories

1. **P1, shelf.** A child sees their finished books as covers on wooden shelves and opens one
   to read its details.
2. **P2, decorations.** A child who earns a badge can put its decoration on the shelf, and it
   stays there. Some books stand spine-out.

## Requirements

- **FR-001** The shelf replaces the "Books you finished" list. Newest finish date first, with the
  number of books.
- **FR-002** Each book shows its cover and a rating mark: the diary smiley, else the quiz stars,
  else nothing.
- **FR-003** A book without a cover gets a drawn one with title, author and sticker. A sticker the
  parent pinned also shows on a real cover.
- **FR-004** A cover or spine links to the book page. Its accessible name includes the title.
- **FR-005** The book page adds the annotation and, for a finished book, points, stars and
  "Take it again" (when an approved quiz exists).
- **FR-006** Before the first book there is a friendly empty shelf.
- **FR-007** Sixteen decorations, unlocked by badges (table in `data-model.md`). Locked ones show as
  a shadow with the badge that unlocks them.
- **FR-008** The child chooses the decorations with a form; Readback places them. Only the choice
  is stored.
- **FR-009** Some books stand spine-out with the title.
- **FR-010** Slovak and English, no JavaScript, usable at 360 px, no motion when the device asks
  for reduced motion, drawings are our own.

## Out of scope

Sorting options, dragging, and the bingo trophy (phase 5 adds it with its badge).

## Success criteria

- A finished book appears on the shelf, and clicking it opens its details.
- Earning a badge offers its decoration, and a chosen one stays on the shelf.
