# Quickstart: checking the bookshelf

```bash
.venv/bin/pytest -q
```

Run the app as in `README.md` with a copy of your data, once with `READBACK_LANG=sk` and once
with `en`.

| # | Do | Expect |
|---|---|---|
| 1 | Open a child with no finished book | Empty shelf, Nib, a way to get a book |
| 2 | Finish a book with a cover and one without | Both on the shelf, newest first, "2 books" |
| 3 | Give one a smiley in the diary | The smiley replaces the stars |
| 4 | Click each book | Its page: annotation, date, points, stars, take again |
| 5 | Open "Decorate my shelf" | The plant is offered; the rest are shadows with badge names |
| 6 | Tick the plant, save, reload | The plant stays; unticking removes it |
| 7 | 360 px wide, JavaScript off | No sideways scroll; everything works |
| 8 | Tab through the shelf; turn on reduced motion | Visible focus; books do not move |
| 9 | Start the app on a database from before this change | It starts; data intact |
