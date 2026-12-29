# Pages

## GET /reader/<reader_id>

Section `#finished`, heading "Books you finished":

- A list of links, one per finished book, to `/reader/<reader_id>/book/<book_id>`.
  - Cover: image with empty `alt`, the title as hidden text.
  - No cover: drawn cover with visible title and author, sticker hidden from screen readers.
  - Spine: the title written vertically.
  - Rating: the smiley, or stars with the hidden text "{n} out of 3 stars".
- Chosen decorations between the books, each with its name as `alt`.
- Nib after the last item (decorative), then the number of books.
- No books: empty plank, Nib, and today's message and button.

Below it, `<details id="shelf">` "Decorate my shelf": a form with one checkbox per unlocked
decoration and, for each locked one, its shadow, badge name and badge description.

## POST /reader/<reader_id>/shelf

Fields: `decoration` (repeated). Replaces the choice, then redirects to
`/reader/<reader_id>#finished`. Unknown reader: 404. No boxes ticked: clears the shelf of
decorations.

## GET /reader/<reader_id>/book/<book_id>

Adds: the annotation (any book that has one); for a finished book, points, stars and
"Take it again" when the book has an approved quiz.
