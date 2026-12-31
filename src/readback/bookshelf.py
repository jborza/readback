"""The shelf of finished books and the decorations badges unlock."""

from __future__ import annotations

import sqlite3

from . import rewards
from .db import transaction
from .i18n import N_
from .models import Badge, local_day

# (key, badge that unlocks it, name); the drawing is static/decor/<key>.svg
DECORATIONS = (
    ("plant", "first_finish", N_("Potted plant")),
    ("globe", "explorer", N_("Globe")),
    ("magnifier", "curious", N_("Magnifying glass")),
    ("paints", "illustrator", N_("Paint pots")),
    ("quill", "first_entry", N_("Ink and quill")),
    ("lantern", "six_days", N_("Lantern")),
    ("cat", "five_books", N_("Sleeping cat")),
    ("dragon", "dragon_hoard", N_("Little dragon")),
    ("cookies", "two_books", N_("Cookie jar")),
    ("starjar", "seven_books", N_("Jar of stars")),
    ("binoculars", "fifteen_books", N_("Binoculars")),
    ("sailboat", "twenty_books", N_("Sailing boat")),
    ("telescope", "thirty_books", N_("Telescope")),
    ("wizardhat", "forty_books", N_("Wizard hat")),
    ("shield", "forty_five_books", N_("Story shield")),
    ("trophy", "sixty_books", N_("Champion's cup")),
)


def finished(
    conn: sqlite3.Connection, reader_id: int, book_id: int | None = None
) -> list[dict]:
    """Finished books, newest first; only ``book_id`` when given."""
    rows = conn.execute(
        "SELECT b.id AS book_id, b.title, b.author, b.cover, l.points, "
        "l.finished_on, l.created_at, a.correct_answers, a.total_questions, "
        "a.kind, d.smiley "
        "FROM points_ledger l "
        "JOIN books b ON b.id = l.book_id "
        "JOIN attempts a ON a.id = l.attempt_id "
        "LEFT JOIN diary_entries d "
        "ON d.reader_id = l.reader_id AND d.book_id = l.book_id "
        "WHERE l.reader_id = ? AND (? IS NULL OR l.book_id = ?) "
        "ORDER BY l.id DESC",
        (reader_id, book_id, book_id),
    ).fetchall()
    books = [
        {
            **dict(row),
            "day": row["finished_on"] or local_day(row["created_at"]),
            "stars": (
                rewards.stars(row["correct_answers"], row["total_questions"])
                if row["kind"] == "quiz"
                else 0
            ),
            "smiley": row["smiley"] or "",
            # By id, so a book keeps its pose when new ones arrive.
            "spine": row["book_id"] % 4 == 0,
        }
        for row in rows
    ]
    return sorted(books, key=lambda b: (b["day"], b["created_at"]), reverse=True)


def decorations(catalog: list[Badge], chosen: set[str]) -> list[dict]:
    """Every decoration with its badge and whether it is unlocked and chosen."""
    badges = {badge.id: badge for badge in catalog}
    return [
        {
            "key": key,
            "name": name,
            "badge": badges[badge_id],
            "unlocked": badges[badge_id].earned,
            "chosen": key in chosen,
        }
        for key, badge_id, name in DECORATIONS
    ]


def chosen(conn: sqlite3.Connection, reader_id: int) -> set[str]:
    rows = conn.execute(
        "SELECT decoration FROM shelf_decorations WHERE reader_id = ?", (reader_id,)
    )
    return {row["decoration"] for row in rows}


def save(
    conn: sqlite3.Connection, reader_id: int, keys, unlocked: set[str]
) -> None:
    """Replace the reader's choice; locked and unknown keys are dropped."""
    with transaction(conn):
        conn.execute("DELETE FROM shelf_decorations WHERE reader_id = ?", (reader_id,))
        conn.executemany(
            "INSERT INTO shelf_decorations (reader_id, decoration) VALUES (?, ?)",
            [(reader_id, key) for key in sorted(set(keys) & unlocked)],
        )


def arrange(books: list[dict], placed: list) -> list[dict]:
    """One decoration after every third book, the rest at the end."""
    waiting = list(placed)
    items: list[dict] = []
    for number, book in enumerate(books, 1):
        items.append({"book": book})
        if number % 3 == 0 and waiting:
            items.append({"decoration": waiting.pop(0)})
    return items + [{"decoration": item} for item in waiting]
