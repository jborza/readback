"""The badge catalog and the history each rule reads.

Badges are derived, never stored.  Streaks and week runs count the longest run
ever, so an earned badge does not disappear when the run breaks.
"""

from __future__ import annotations

import json
import sqlite3
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from .i18n import N_, badge_name, format_number, t
from .models import Badge, Goal, local_day

# (id, group, icon, name, description, target, metric)
CATALOG = (
    ("first_finish", "books", "🌱", N_("First finish"), N_("Finish your first book."), 1, "books"),
    ("two_books", "books", "🍪", N_("One more, please!"), N_("Finish 2 books."), 2, "books"),
    ("bookworm", "books", "🐛", N_("Bookworm"), N_("Finish 3 books."), 3, "books"),
    ("five_books", "books", "🏅", N_("High five"), N_("Finish 5 books."), 5, "books"),
    ("seven_books", "books", "✨", N_("Book spark"), N_("Finish 7 books."), 7, "books"),
    ("shelf_hunter", "books", "📚", N_("Shelf hunter"), N_("Finish 10 books."), 10, "books"),
    ("fifteen_books", "books", "🏹", N_("Story hunter"), N_("Finish 15 books."), 15, "books"),
    ("twenty_books", "books", "⛵", N_("Book traveller"), N_("Finish 20 books."), 20, "books"),
    ("quarter_hundred", "books", "🎖️", N_("Quarter hundred"), N_("Finish 25 books."), 25, "books"),
    ("thirty_books", "books", "🔭", N_("World scout"), N_("Finish 30 books."), 30, "books"),
    ("thirty_five_books", "books", "🧺", N_("Story collector"), N_("Finish 35 books."), 35, "books"),
    ("forty_books", "books", "🪄", N_("Book wizard"), N_("Finish 40 books."), 40, "books"),
    ("forty_five_books", "books", "🛡️", N_("Story guardian"), N_("Finish 45 books."), 45, "books"),
    ("half_hundred", "books", "👑", N_("Half hundred"), N_("Finish 50 books."), 50, "books"),
    ("sixty_books", "books", "🥇", N_("Book champion"), N_("Finish 60 books."), 60, "books"),
    ("seventy_books", "books", "🏛️", N_("Library guardian"), N_("Finish 70 books."), 70, "books"),
    ("eighty_books", "books", "🌍", N_("World ruler"), N_("Finish 80 books."), 80, "books"),
    ("ninety_books", "books", "🎓", N_("Grand master"), N_("Finish 90 books."), 90, "books"),
    ("dragon_hoard", "books", "🐉", N_("Dragon hoard"), N_("Finish 100 books."), 100, "books"),
    ("century", "books", "💯", N_("Century club"), N_("Earn 100 points."), 100, "points"),
    ("week_warrior", "books", "🚀", N_("Week warrior"), N_("Finish a book this week."), 1, "this_week"),
    ("perfect_page", "quiz", "⭐", N_("Perfect page"), N_("Score 100% on a quiz."), 1, "perfect"),
    ("treasury", "books", "💰", N_("Treasury"), N_("Earn 250 points."), 250, "points"),
    ("jewel_vault", "books", "💎", N_("Jewel vault"), N_("Earn 500 points."), 500, "points"),
    ("explorer", "variety", "🗺️", N_("Explorer"), N_("Finish books from 4 genres."), 4, "genres"),
    ("globetrotter", "variety", "🧭", N_("Globetrotter"), N_("Finish books from 8 genres."), 8, "genres"),
    ("trilogy", "variety", "🔁", N_("Three in a row"), N_("Finish 3 books of one series."), 3, "series"),
    ("loyal_reader", "variety", "✒️", N_("Loyal reader"), N_("Finish 3 books by one author."), 3, "same_author"),
    ("new_voices", "variety", "🆕", N_("New voices"), N_("Finish books by 10 different authors."), 10, "authors"),
    ("thick_book", "variety", "📏", N_("Thick book"), N_("Finish a book over 200 pages."), 201, "max_pages"),
    ("brick", "variety", "🧱", N_("Brick"), N_("Finish a book over 400 pages."), 401, "max_pages"),
    ("thousand_pages", "variety", "📄", N_("1000 pages"), N_("Read 1000 pages in total."), 1000, "pages"),
    ("time_machine", "variety", "🕰️", N_("Time machine"), N_("Finish a book published more than 30 years ago."), 1, "old_books"),
    ("three_days", "habit", "🌿", N_("Three days"), N_("Write a note or diary entry 3 days in a row."), 3, "streak"),
    ("six_days", "habit", "🔥", N_("Six days"), N_("Write a note or diary entry 6 days in a row."), 6, "streak"),
    ("two_weeks", "habit", "⚡", N_("Two weeks"), N_("Write a note or diary entry 14 days in a row."), 14, "streak"),
    ("whole_month", "habit", "📅", N_("Whole month"), N_("Finish a book in each of 4 weeks in a row."), 4, "week_run"),
    ("summer_reader", "habit", "🏖️", N_("Summer reader"), N_("Finish 3 books in July and August."), 3, "summer"),
    ("winter_reader", "habit", "❄️", N_("Winter reader"), N_("Finish 3 books from December to February."), 3, "winter"),
    ("first_entry", "diary", "✍️", N_("First entry"), N_("Complete your first diary entry."), 1, "complete"),
    ("chronicler", "diary", "📓", N_("Chronicler"), N_("Complete 5 diary entries."), 5, "complete"),
    ("annalist", "diary", "🗃️", N_("Annalist"), N_("Complete 20 diary entries."), 20, "complete"),
    ("curious", "diary", "💭", N_("Curious mind"), N_("Write 10 notes."), 10, "notes"),
    ("detective", "diary", "🔍", N_("Detective"), N_("Write 50 notes."), 50, "notes"),
    ("illustrator", "diary", "🎨", N_("Illustrator"), N_("Add 5 pictures."), 5, "pictures"),
    ("recommender", "diary", "🤝", N_("Recommender"), N_("Recommend 3 books to a friend."), 3, "recommended"),
    ("critic", "diary", "⚖️", N_("Critic"), N_("Rate 10 books."), 10, "rated"),
    ("challenge", "diary", "🧗", N_("Challenge"), N_("Finish a book you marked as hard."), 1, "hard"),
    ("hat_trick", "quiz", "🎯", N_("Hat trick"), N_("Score 100% on three quizzes."), 3, "perfect"),
    ("never_give_up", "quiz", "💪", N_("Never give up"), N_("Pass a quiz after failing it."), 1, "comeback"),
    ("night_owl", "surprise", "🦉", N_("Night owl"), N_("Write a note after 8 pm."), 1, "late_notes"),
    ("early_bird", "surprise", "🐓", N_("Early bird"), N_("Write a note before 8 am."), 1, "early_notes"),
    ("holiday_reading", "surprise", "🎄", N_("Holiday reading"), N_("Write in your diary on 24–26 December."), 1, "holiday"),
    ("once_more", "surprise", "🔂", N_("Once more"), N_("Finish a book a second time."), 1, "rereads"),
)

#: Badges that can be earned again each year.
_SEASONAL = {"summer_reader": "summer_years", "winter_reader": "winter_years"}


def _longest_run(days: set[date], step: int) -> int:
    best = run = 0
    previous = None
    for day in sorted(days):
        run = run + 1 if previous and (day - previous).days == step else 1
        best = max(best, run)
        previous = day
    return best


def _largest(values) -> int:
    return max(Counter(values).values(), default=0)


def finished_books(conn: sqlite3.Connection, reader_id: int) -> list[dict]:
    """Each finished book once, with the date it counts for."""
    rows = conn.execute(
        "SELECT l.book_id, l.finished_on, l.created_at, b.author, b.series, "
        "b.genres, b.pages, b.year FROM points_ledger l "
        "JOIN books b ON b.id = l.book_id WHERE l.reader_id = ?",
        (reader_id,),
    ).fetchall()
    return [
        {**dict(row), "day": row["finished_on"] or local_day(row["created_at"])}
        for row in rows
    ]


def reading_days(conn: sqlite3.Connection, reader_id: int) -> list[date]:
    """The date of every finished reading, re-reads included."""
    days = [book["day"] for book in finished_books(conn, reader_id)]
    days += [
        row["finished_on"]
        for row in conn.execute(
            "SELECT finished_on FROM rereads WHERE reader_id = ?", (reader_id,)
        )
    ]
    return [date.fromisoformat(day) for day in days]


def _metrics(conn: sqlite3.Connection, reader_id: int, today: date) -> dict:
    books = finished_books(conn, reader_id)
    readings = reading_days(conn, reader_id)
    one = (reader_id,)

    def scalar(sql: str):
        return conn.execute(sql, one).fetchone()[0] or 0

    genres = {g.casefold() for b in books for g in json.loads(b["genres"] or "[]")}
    # The author field is one author, as written.
    authors = [b["author"].casefold() for b in books if b["author"]]
    pages = [b["pages"] for b in books if b["pages"]]

    summers, winters = Counter(), Counter()
    for day in readings:
        if day.month in (7, 8):
            summers[day.year] += 1
        elif day.month in (12, 1, 2):
            winters[day.year if day.month == 12 else day.year - 1] += 1

    activity = conn.execute(
        "SELECT day, kind FROM activity WHERE reader_id = ?", one
    ).fetchall()
    active = {date.fromisoformat(row["day"]) for row in activity}
    holiday = any(
        row["kind"] == "diary" and "12-24" <= row["day"][5:] <= "12-26"
        for row in activity
    )
    hours = [
        datetime.fromisoformat(row["written_at"]).astimezone().hour
        for row in conn.execute("SELECT written_at FROM notes WHERE reader_id = ?", one)
    ]

    return {
        "books": len(books),
        "points": float(scalar("SELECT SUM(points) FROM point_events WHERE reader_id = ?")),
        "this_week": sum(
            date.fromisoformat(b["day"]) >= today - timedelta(days=7) for b in books
        ),
        "genres": len(genres),
        "series": _largest(b["series"].casefold() for b in books if b["series"]),
        "same_author": _largest(authors),
        "authors": len(set(authors)),
        "max_pages": max(pages, default=0),
        "pages": sum(pages),
        "old_books": sum(
            bool(b["year"]) and int(b["day"][:4]) - b["year"] > 30 for b in books
        ),
        "streak": _longest_run(active, 1),
        "week_run": _longest_run({d - timedelta(days=d.weekday()) for d in readings}, 7),
        "summer": max(summers.values(), default=0),
        "winter": max(winters.values(), default=0),
        "summer_years": sum(n >= 3 for n in summers.values()),
        "winter_years": sum(n >= 3 for n in winters.values()),
        "complete": scalar(
            "SELECT COUNT(*) FROM diary_entries WHERE reader_id = ? AND completed_at IS NOT NULL"
        ),
        "notes": len(hours),
        "pictures": scalar(
            "SELECT COUNT(*) FROM diary_entries WHERE reader_id = ? AND picture != ''"
        ),
        "recommended": scalar(
            "SELECT COUNT(*) FROM diary_entries WHERE reader_id = ? AND recommend = 1"
        ),
        "rated": scalar(
            "SELECT COUNT(*) FROM diary_entries WHERE reader_id = ? AND smiley != ''"
        ),
        "hard": scalar(
            "SELECT COUNT(*) FROM diary_entries d JOIN points_ledger l "
            "ON l.reader_id = d.reader_id AND l.book_id = d.book_id "
            "WHERE d.reader_id = ? AND d.difficulty = 'hard'"
        ),
        "perfect": scalar(
            "SELECT COUNT(*) FROM attempts WHERE reader_id = ? "
            "AND submitted_at IS NOT NULL AND score >= 1.0"
        ),
        "comeback": scalar(
            "SELECT COUNT(*) FROM attempts a JOIN attempts b "
            "ON a.reader_id = b.reader_id AND a.quiz_id = b.quiz_id "
            "AND a.submitted_at < b.submitted_at "
            "WHERE a.reader_id = ? AND a.passed = 0 AND b.passed = 1"
        ),
        "late_notes": sum(hour >= 20 for hour in hours),
        "early_notes": sum(hour < 8 for hour in hours),
        "holiday": int(holiday),
        "rereads": scalar("SELECT COUNT(*) FROM rereads WHERE reader_id = ?"),
    }


def evaluate(
    conn: sqlite3.Connection,
    reader_id: int,
    *,
    goal: Goal | None = None,
    now: datetime | None = None,
) -> list[Badge]:
    """Every personal badge, earned first, then in catalog order."""
    today = (now or datetime.now()).astimezone().date()
    values = _metrics(conn, reader_id, today)
    row = conn.execute(
        "SELECT badge_names FROM readers WHERE id = ?", (reader_id,)
    ).fetchone()
    form = row["badge_names"] if row else ""
    catalog = [
        Badge(
            id=badge_id,
            name=badge_name(name, form),
            description=t(description),
            icon=icon,
            earned=values[metric] >= target,
            progress=min(values[metric], target),
            target=target,
            group=group,
            hidden=group == "surprise",
            times=values[_SEASONAL[badge_id]] if badge_id in _SEASONAL else 0,
        )
        for badge_id, group, icon, name, description, target, metric in CATALOG
    ]
    if goal is not None:
        catalog.insert(
            19,
            Badge(
                id="goal_getter",
                name=t("Goal getter"),
                description=t("Reach your {goal} point goal.", goal=format_number(goal.target)),
                icon="🏁",
                earned=values["points"] >= goal.target,
                progress=min(values["points"], goal.target),
                target=goal.target,
                group="books",
            ),
        )
    return sorted(catalog, key=lambda badge: not badge.earned)


def shelf(catalog: list[Badge]) -> list[Badge]:
    """What a shelf shows: everything earned, then the 3 closest visible ones."""
    open_badges = [b for b in catalog if not b.earned and not b.hidden]
    closest = sorted(open_badges, key=lambda b: -(b.progress / b.target))[:3]
    return [b for b in catalog if b.earned] + closest


def family_badges(conn: sqlite3.Connection) -> list[Badge]:
    """Badges the whole family shares."""
    readers = conn.execute("SELECT id, created_at FROM readers").fetchall()
    months: dict[str, set[int]] = defaultdict(set)
    for reader in readers:
        for day in reading_days(conn, reader["id"]):
            months[day.isoformat()[:7]].add(reader["id"])

    together = False
    for month, finished in months.items():
        # Only children already added by then, so a new child cannot undo it.
        members = {r["id"] for r in readers if local_day(r["created_at"])[:7] <= month}
        together = together or (len(members) >= 2 and members <= finished)

    total = conn.execute("SELECT COUNT(*) FROM points_ledger").fetchone()[0]
    return [
        Badge(
            id="reading_family",
            name=t("Reading family"),
            description=t("Every child finishes a book in the same month."),
            icon="👨‍👩‍👧",
            earned=together,
            progress=int(together),
            target=1,
            group="family",
        ),
        Badge(
            id="family_library",
            name=t("Family library"),
            description=t("Finish 50 books together."),
            icon="🏰",
            earned=total >= 50,
            progress=min(total, 50),
            target=50,
            group="family",
        ),
    ]
