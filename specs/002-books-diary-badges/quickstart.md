# Quickstart: checking the feature

## Setup

```bash
.venv/bin/pytest -q
```

Work on a **copy** of an existing database, never the original:

```bash
cp demo.db /tmp/readback-check.db
```

```bash
READBACK_DB=/tmp/readback-check.db .venv/bin/readback serve
```

## Scenarios

1. **Upgrade**: note each child's points and badges before upgrading; they are the same after.
2. **Link**: paste a databazeknih and a martinus book address on the books page; check every field in the preview, save, see the cover. Paste the same book again: no second copy.
3. **Refusals**: an `http` address, another site and a non-book page each show a message.
4. **Saved page**: upload a saved pantarhei page; the same preview appears.
5. **Diary**: set level 1, save smiley only, reload (still there), finish all fields with a picture: one bonus point. Save again: no second point. Take it back as parent.
6. **Print**: open the print page and check the print preview.
7. **Badges**: log 5 books; "Pätka" appears. Surprise badges are invisible until earned.
8. **Dates**: log a book with an August date; it counts for summer. A future date is refused.
9. **Languages**: repeat the new pages with `READBACK_LANG=en`; no mixed language. Check at 360 px with scripting off.
10. **Docker**: with `TZ=Europe/Bratislava`, a note written after 20:00 local earns "Nočná sova".

Automated tests never touch the network; importer tests parse small made-up pages that copy only the structure of each site.

## Results, 2026-12-29

- Automated tests pass (`.venv/bin/pytest -q`).
- On a copy of `demo.db`, in Slovak: a live databazeknih.cz link and a live martinus.sk link, and the owner's saved pantarhei.sk page, all previewed and saved with covers.
- Note, level 2 diary entry, bonus point, print page, shelf and family badges checked in the browser; no sideways scrolling at 360 px on the pages checked.
- Not checked: scripting turned off, an English walk-through by eye, Docker (not installed on this machine), a level 1 picture on a phone.
