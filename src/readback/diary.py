"""Notes, the diary entry per child and book, finish dates and the bonus."""

from __future__ import annotations

import sqlite3

from .db import transaction
from .i18n import N_, t
from .models import local_day, today, utc_now
from .points import parse_date

SMILEYS = ("😀", "🙂", "😐", "🙁")
DIFFICULTIES = (("easy", N_("Easy")), ("right", N_("Just right")), ("hard", N_("Hard")))

#: (column, label, first level that shows it)
TEXT_FIELDS = (
    ("sentence", N_("One sentence (a grown-up can write it down)"), 1),
    ("characters", N_("Main characters"), 2),
    ("about", N_("What the book is about"), 2),
    ("liked", N_("What I liked and did not like"), 2),
    ("plot", N_("The story in my own words"), 3),
    ("favourite", N_("My favourite character and why"), 3),
    ("moment", N_("The strongest moment"), 3),
    ("genre_theme", N_("Genre and theme"), 4),
    ("opinion", N_("My opinion, with reasons"), 4),
    ("comparison", N_("How it compares with another book or film"), 4),
)
_ALWAYS = ("smiley", "difficulty", "finished_on", "recommend")


def fields_for(level: int) -> list[tuple[str, str]]:
    return [(name, label) for name, label, first in TEXT_FIELDS if first <= level]


def is_complete(entry: dict, level: int) -> bool:
    required = list(_ALWAYS) + [n for n, _ in fields_for(level) if n != "sentence"]
    if level == 1:
        required.append("picture")
    return all(entry.get(name) not in (None, "") for name in required)


def level_of(conn: sqlite3.Connection, reader_id: int) -> int:
    row = conn.execute(
        "SELECT diary_level FROM readers WHERE id = ?", (reader_id,)
    ).fetchone()
    if row is None:
        raise ValueError(t("reader {id} not found", id=reader_id))
    return int(row["diary_level"])


def set_level(conn: sqlite3.Connection, reader_id: int, level: int | None) -> None:
    if level not in (1, 2, 3, 4):
        raise ValueError(t("A diary level is 1 to 4."))
    with transaction(conn):
        conn.execute("UPDATE readers SET diary_level = ? WHERE id = ?", (level, reader_id))


def _activity(conn, reader_id: int, book_id: int, kind: str, day: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO activity (reader_id, book_id, day, kind) VALUES (?, ?, ?, ?)",
        (reader_id, book_id, day, kind),
    )


def add_note(
    conn: sqlite3.Connection,
    reader_id: int,
    book_id: int,
    text: str,
    page: str = "",
    *,
    now: str | None = None,
) -> None:
    text = (text or "").strip()
    if not text:
        raise ValueError(t("Write something in the note first."))
    page = (page or "").strip()
    if page and not (page.isdecimal() and 0 < int(page) < 100_000):
        raise ValueError(t("A page number is a whole number above zero."))
    stamp = now or utc_now()
    with transaction(conn):
        conn.execute(
            "INSERT INTO notes (reader_id, book_id, page, text, written_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (reader_id, book_id, int(page) if page else None, text, stamp),
        )
        _activity(conn, reader_id, book_id, "note", local_day(stamp))


def notes_for(conn: sqlite3.Connection, reader_id: int, book_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT page, text, written_at FROM notes WHERE reader_id = ? AND book_id = ? "
        "ORDER BY written_at, id",
        (reader_id, book_id),
    )
    return [dict(row) for row in rows]


def get_entry(conn: sqlite3.Connection, reader_id: int, book_id: int) -> dict | None:
    row = conn.execute(
        "SELECT * FROM diary_entries WHERE reader_id = ? AND book_id = ?",
        (reader_id, book_id),
    ).fetchone()
    return dict(row) if row is not None else None


def bonus_amount(conn: sqlite3.Connection) -> float:
    row = conn.execute("SELECT value FROM settings WHERE key = 'diary_bonus'").fetchone()
    return float(row["value"]) if row is not None else 1.0


def set_bonus_amount(conn: sqlite3.Connection, amount: str) -> None:
    try:
        value = float(str(amount).replace(",", "."))
    except ValueError:
        value = -1.0
    if not 0 <= value <= 1000:
        raise ValueError(t("The bonus is a number from 0 to 1000."))
    with transaction(conn):
        conn.execute(
            "INSERT INTO settings (key, value) VALUES ('diary_bonus', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (str(value),),
        )


def save_entry(
    conn: sqlite3.Connection,
    reader_id: int,
    book_id: int,
    values: dict,
    *,
    picture: str | None = None,
) -> tuple[float, list[str]]:
    """Save what was entered, complete or not.

    Only the keys present in ``values`` change, so text written at a higher
    level survives a level change.  A bad value is reported and left out; the
    rest is still saved.  Returns (bonus awarded now, problems).
    """
    level = level_of(conn, reader_id)
    changes: dict[str, object] = {}
    problems: list[str] = []
    for name, _, _ in TEXT_FIELDS:
        if name in values:
            changes[name] = str(values[name]).strip()
    if "smiley" in values:
        changes["smiley"] = values["smiley"] if values["smiley"] in SMILEYS else ""
    if "difficulty" in values:
        known = dict(DIFFICULTIES)
        changes["difficulty"] = values["difficulty"] if values["difficulty"] in known else ""
    if "recommend" in values:
        changes["recommend"] = {"yes": 1, "no": 0}.get(values["recommend"])
    if "finished_on" in values:
        try:
            day = parse_date(values["finished_on"])
            if day in finish_info(conn, reader_id, book_id)["rereads"]:
                raise ValueError(t("That date is already recorded."))
            changes["finished_on"] = day
        except ValueError as exc:
            problems.append(str(exc))
    if picture:
        changes["picture"] = picture

    stamp = utc_now()
    awarded = 0.0
    with transaction(conn):
        conn.execute(
            "INSERT OR IGNORE INTO diary_entries (reader_id, book_id, created_at, updated_at) "
            "VALUES (?, ?, ?, ?)",
            (reader_id, book_id, stamp, stamp),
        )
        changes["updated_at"] = stamp
        # Column names come from the fixed lists above, never from the request.
        assignments = ", ".join(f"{name} = ?" for name in changes)
        conn.execute(
            f"UPDATE diary_entries SET {assignments} WHERE reader_id = ? AND book_id = ?",
            (*changes.values(), reader_id, book_id),
        )
        _activity(conn, reader_id, book_id, "diary", today())
        if changes.get("finished_on"):
            conn.execute(
                "UPDATE points_ledger SET finished_on = ? WHERE reader_id = ? AND book_id = ?",
                (changes["finished_on"], reader_id, book_id),
            )
        entry = get_entry(conn, reader_id, book_id)
        assert entry is not None
        if entry["completed_at"] is None and is_complete(entry, level):
            conn.execute(
                "UPDATE diary_entries SET completed_at = ? WHERE id = ?", (stamp, entry["id"])
            )
            amount = bonus_amount(conn)
            if entry["bonus_state"] is None and amount > 0:
                conn.execute(
                    "UPDATE diary_entries SET bonus_points = ?, bonus_state = 'awarded', "
                    "bonus_at = ? WHERE id = ?",
                    (amount, stamp, entry["id"]),
                )
                awarded = amount
    return awarded, problems


def revoke_bonus(conn: sqlite3.Connection, entry_id: int) -> None:
    with transaction(conn):
        conn.execute(
            "UPDATE diary_entries SET bonus_state = 'revoked' "
            "WHERE id = ? AND bonus_state = 'awarded'",
            (entry_id,),
        )


def awarded_bonuses(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT d.id, d.bonus_points, d.bonus_at, r.name AS reader_name, b.title "
        "FROM diary_entries d JOIN readers r ON r.id = d.reader_id "
        "JOIN books b ON b.id = d.book_id WHERE d.bonus_state = 'awarded' "
        "ORDER BY d.bonus_at DESC"
    )
    return [dict(row) for row in rows]


def finish_info(conn: sqlite3.Connection, reader_id: int, book_id: int) -> dict:
    row = conn.execute(
        "SELECT finished_on, created_at FROM points_ledger WHERE reader_id = ? AND book_id = ?",
        (reader_id, book_id),
    ).fetchone()
    rereads = [
        r["finished_on"]
        for r in conn.execute(
            "SELECT finished_on FROM rereads WHERE reader_id = ? AND book_id = ? "
            "ORDER BY finished_on",
            (reader_id, book_id),
        )
    ]
    day = (row["finished_on"] or local_day(row["created_at"])) if row else None
    return {"finished": row is not None, "day": day, "rereads": rereads}


def set_finish_date(
    conn: sqlite3.Connection, reader_id: int, book_id: int, value: str
) -> None:
    """Correct the date a finished book counts for."""
    day = parse_date(value)
    info = finish_info(conn, reader_id, book_id)
    if not info["finished"] or day is None:
        raise ValueError(t("Pick the date you finished this book."))
    if day in info["rereads"]:
        raise ValueError(t("That date is already recorded."))
    with transaction(conn):
        for table in ("points_ledger", "diary_entries"):
            conn.execute(
                f"UPDATE {table} SET finished_on = ? WHERE reader_id = ? AND book_id = ?",
                (day, reader_id, book_id),
            )


def record_reread(
    conn: sqlite3.Connection, reader_id: int, book_id: int, value: str = ""
) -> None:
    """Another finished reading of a finished book.  It earns no points."""
    day = parse_date(value) or today()
    info = finish_info(conn, reader_id, book_id)
    if not info["finished"]:
        raise ValueError(t("Finish the book once before reading it again."))
    if day == info["day"] or day in info["rereads"]:
        raise ValueError(t("That date is already recorded."))
    with transaction(conn):
        conn.execute(
            "INSERT INTO rereads (reader_id, book_id, finished_on, logged_at) VALUES (?, ?, ?, ?)",
            (reader_id, book_id, day, utc_now()),
        )


def diary_for(conn: sqlite3.Connection, reader_id: int) -> list[dict]:
    """Every entry of one child with its book, for printing."""
    rows = conn.execute(
        "SELECT d.*, b.title, b.author FROM diary_entries d "
        "JOIN books b ON b.id = d.book_id WHERE d.reader_id = ? "
        "ORDER BY COALESCE(d.finished_on, d.created_at), d.id",
        (reader_id,),
    )
    return [dict(row) for row in rows]
