# Research

No open questions. Decisions taken from the code and `plan.md`:

## Book details page
- **Decision**: extend `/reader/<id>/book/<book_id>`.
- **Why**: it already has title, author, cover, finish date, notes and diary.
- **Rejected**: a second details page.

## Annotation
- **Decision**: `books.summary` (the importers put the description there). `books.notes` is the
  parent's and stays hidden.

## Shelf layout
- **Decision**: a wrapping flex list with fixed-height items; the planks are a
  `repeating-linear-gradient` on the list, so they span the full width however the books wrap.
  Wood uses the `--leather` and `--bark` tokens.
- **Rejected**: a border under each item (planks stop at the last book); image textures.

## Motion
- **Decision**: put the lift inside `prefers-reduced-motion: no-preference`. The existing global
  rule only shortens transitions, so the book would still jump.

## Which books stand spine-out
- **Decision**: `book_id % 4 == 0`. A book keeps its pose when new ones arrive.
- **Rejected**: by position (books would turn around after each finish); random; a stored flag.

## Placing decorations
- **Decision**: one after every third book, in catalogue order; leftovers at the end, before Nib.
- **Rejected**: stored positions.

## Storing the choice
- **Decision**: table `shelf_decorations`, deleted with the reader.
- **Rejected**: a key in `settings` (no cascade); a column on `readers` holding a list.

## Newly unlocked decorations
- **Decision**: not shown until the child picks them ("offers its decoration").

## Drawings
- **Decision**: small SVG files of our own in the palette; a locked one is the same file darkened
  with a CSS filter. `static/*.svg` in `package-data` does not reach a subfolder, so add
  `static/decor/*.svg`.
