"""Every badge just below and just at its rule, from rows inserted directly."""

import json
import time
from datetime import date, timedelta
from itertools import count

import pytest
from flask import Flask

from readback import badges
from readback.config import load_settings
from readback.db import transaction

_ids = count(1000)


@pytest.fixture(autouse=True)
def bratislava(monkeypatch):
    monkeypatch.setenv("TZ", "Europe/Bratislava")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def insert(conn, table, **values):
    names = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    with transaction(conn):
        return conn.execute(
            f"INSERT INTO {table} ({names}) VALUES ({marks})", tuple(values.values())
        ).lastrowid


def new_book(conn, **fields):
    n = next(_ids)
    fields.setdefault("title", f"B{n}")
    fields["genres"] = json.dumps(fields.get("genres", []))
    return insert(conn, "books", created_at="x", **fields)


def finish(conn, reader_id, book_id=None, day="2026-03-04", points=0.0):
    book_id = book_id or new_book(conn)
    attempt = insert(
        conn, "attempts", reader_id=reader_id, book_id=book_id, kind="manual", started_at="x"
    )
    insert(
        conn, "points_ledger", reader_id=reader_id, book_id=book_id, attempt_id=attempt,
        points=points, finished_on=day, created_at="2026-03-04T10:00:00+00:00",
    )
    return book_id


def entry(conn, reader_id, book_id=None, **fields):
    insert(
        conn, "diary_entries", reader_id=reader_id, book_id=book_id or new_book(conn),
        created_at="x", updated_at="x", **fields,
    )


def note(conn, reader_id, stamp="2026-03-04T11:00:00+00:00"):
    insert(conn, "notes", reader_id=reader_id, book_id=new_book(conn), text="n", written_at=stamp)


def active(conn, reader_id, day, kind="note"):
    insert(conn, "activity", reader_id=reader_id, book_id=new_book(conn), day=day, kind=kind)


def quiz_try(conn, reader_id, passed, score, at, quiz_id=None):
    book = new_book(conn)
    quiz_id = quiz_id or insert(conn, "quizzes", book_id=book, created_at="x")
    insert(
        conn, "attempts", reader_id=reader_id, book_id=book, quiz_id=quiz_id,
        kind="quiz", started_at=at, submitted_at=at, passed=passed, score=score,
    )
    return quiz_id


def get(conn, reader_id, badge_id):
    return {b.id: b for b in badges.evaluate(conn, reader_id)}[badge_id]


def days(start, how_many, step=1):
    first = date.fromisoformat(start)
    return [(first + timedelta(days=i * step)).isoformat() for i in range(how_many)]


# Each case adds one "unit" of history; the badge appears with the last one.
def books(n, **book):
    return n, lambda c, r, i: finish(c, r, new_book(c, **book))


CASES = {
    "first_finish": books(1),
    "bookworm": books(3),
    "shelf_hunter": books(10),
    "five_books": books(5),
    "quarter_hundred": books(25),
    "half_hundred": books(50),
    "dragon_hoard": books(100),
    "two_books": books(2),
    "seven_books": books(7),
    "fifteen_books": books(15),
    "twenty_books": books(20),
    "thirty_books": books(30),
    "thirty_five_books": books(35),
    "forty_books": books(40),
    "forty_five_books": books(45),
    "sixty_books": books(60),
    "seventy_books": books(70),
    "eighty_books": books(80),
    "ninety_books": books(90),
    "century": (4, lambda c, r, i: finish(c, r, points=25)),
    "treasury": (5, lambda c, r, i: finish(c, r, points=50)),
    "jewel_vault": (5, lambda c, r, i: finish(c, r, points=100)),
    "week_warrior": (1, lambda c, r, i: finish(c, r, day=date.today().isoformat())),
    "explorer": (4, lambda c, r, i: finish(c, r, new_book(c, genres=[f"g{i}"]))),
    "globetrotter": (8, lambda c, r, i: finish(c, r, new_book(c, genres=[f"g{i}"]))),
    "trilogy": books(3, series="S"),
    "loyal_reader": books(3, author="A"),
    "new_voices": (10, lambda c, r, i: finish(c, r, new_book(c, author=f"a{i}"))),
    "thick_book": (2, lambda c, r, i: finish(c, r, new_book(c, pages=200 + i))),
    "brick": (2, lambda c, r, i: finish(c, r, new_book(c, pages=400 + i))),
    "thousand_pages": books(4, pages=250),
    "time_machine": (2, lambda c, r, i: finish(c, r, new_book(c, year=1996 - i))),
    "three_days": (3, lambda c, r, i: active(c, r, days("2026-03-01", 3)[i])),
    "six_days": (6, lambda c, r, i: active(c, r, days("2026-03-01", 6)[i])),
    "two_weeks": (14, lambda c, r, i: active(c, r, days("2026-03-01", 14)[i])),
    "whole_month": (4, lambda c, r, i: finish(c, r, day=days("2026-03-02", 4, 7)[i])),
    "summer_reader": (3, lambda c, r, i: finish(c, r, day=["2025-07-01", "2025-08-31", "2025-07-15"][i])),
    "winter_reader": (3, lambda c, r, i: finish(c, r, day=["2025-12-01", "2026-01-15", "2026-02-28"][i])),
    "first_entry": (1, lambda c, r, i: entry(c, r, completed_at="x")),
    "chronicler": (5, lambda c, r, i: entry(c, r, completed_at="x")),
    "annalist": (20, lambda c, r, i: entry(c, r, completed_at="x")),
    "curious": (10, lambda c, r, i: note(c, r)),
    "detective": (50, lambda c, r, i: note(c, r)),
    "illustrator": (5, lambda c, r, i: entry(c, r, picture="p")),
    "recommender": (3, lambda c, r, i: entry(c, r, recommend=1)),
    "critic": (10, lambda c, r, i: entry(c, r, smiley="🙂")),
    "challenge": (1, lambda c, r, i: entry(c, r, finish(c, r), difficulty="hard")),
    "perfect_page": (1, lambda c, r, i: quiz_try(c, r, 1, 1.0, "2026-01-01")),
    "hat_trick": (3, lambda c, r, i: quiz_try(c, r, 1, 1.0, "2026-01-01")),
    # 20:00 and 07:59 in Bratislava (UTC+1 in March).
    "night_owl": (1, lambda c, r, i: note(c, r, "2026-03-04T19:00:00+00:00")),
    "early_bird": (1, lambda c, r, i: note(c, r, "2026-03-04T06:59:00+00:00")),
    "holiday_reading": (1, lambda c, r, i: active(c, r, "2026-12-24", "diary")),
}


@pytest.mark.parametrize("badge_id", sorted(CASES))
def test_earned_exactly_at_its_rule(conn, reader, badge_id):
    needed, add = CASES[badge_id]
    for i in range(needed - 1):
        add(conn, reader.id, i)
    assert not get(conn, reader.id, badge_id).earned
    add(conn, reader.id, needed - 1)
    assert get(conn, reader.id, badge_id).earned


def test_never_give_up_needs_a_pass_after_a_fail(conn, reader):
    quiz = quiz_try(conn, reader.id, 1, 0.9, "2026-01-01")
    quiz_try(conn, reader.id, 0, 0.1, "2026-01-02", quiz)
    assert not get(conn, reader.id, "never_give_up").earned
    quiz_try(conn, reader.id, 1, 0.9, "2026-01-03", quiz)
    assert get(conn, reader.id, "never_give_up").earned


def test_daytime_notes_earn_no_surprise_and_surprises_stay_hidden(conn, reader):
    note(conn, reader.id, "2026-03-04T18:59:00+00:00")  # 19:59
    note(conn, reader.id, "2026-03-04T07:00:00+00:00")  # 08:00
    catalog = badges.evaluate(conn, reader.id)
    assert not any(b.earned for b in catalog if b.hidden)
    assert not any(b.hidden for b in badges.shelf(catalog))
    assert len(badges.shelf(catalog)) == 3


def test_a_streak_stays_after_it_breaks(conn, reader):
    for day in days("2026-01-01", 3) + ["2026-05-05"]:
        active(conn, reader.id, day)
    assert get(conn, reader.id, "three_days").earned


def test_a_season_can_be_earned_again(conn, reader):
    for year in (2024, 2025):
        for day in ("07-01", "07-02", "07-03"):
            finish(conn, reader.id, day=f"{year}-{day}")
    assert get(conn, reader.id, "summer_reader").times == 2


def test_rereads_count_for_habits_only(conn, reader):
    book = finish(conn, reader.id, new_book(conn, pages=900, series="S"), day="2025-07-01")
    assert not get(conn, reader.id, "once_more").earned
    for day in ("2025-07-08", "2025-07-15", "2025-07-22"):
        insert(conn, "rereads", reader_id=reader.id, book_id=book, finished_on=day, logged_at="x")
    for badge_id in ("once_more", "summer_reader", "whole_month"):
        assert get(conn, reader.id, badge_id).earned, badge_id
    assert get(conn, reader.id, "bookworm").progress == 1
    assert get(conn, reader.id, "thousand_pages").progress == 900


def family(conn):
    return {b.id: b.earned for b in badges.family_badges(conn)}


def test_family_month_needs_two_children_and_survives_a_new_one(conn):
    ada = insert(conn, "readers", name="Ada", created_at="2026-01-01T12:00:00+00:00")
    finish(conn, ada, day="2026-03-01")
    assert not family(conn)["reading_family"]
    bea = insert(conn, "readers", name="Bea", created_at="2026-01-01T12:00:00+00:00")
    assert not family(conn)["reading_family"]
    finish(conn, bea, day="2026-03-30")
    insert(conn, "readers", name="Cy", created_at="2026-06-01T12:00:00+00:00")
    assert family(conn)["reading_family"]


def test_family_library_counts_fifty_books_together(conn, reader):
    for _ in range(49):
        finish(conn, reader.id)
    assert not family(conn)["family_library"]
    finish(conn, reader.id)
    assert family(conn)["family_library"]


def test_badge_names_follow_the_readers_choice(conn, reader):
    app = Flask(__name__)
    app.config["READBACK_SETTINGS"] = load_settings({"READBACK_LANG": "sk"})
    with app.app_context():
        assert get(conn, reader.id, "first_finish").name == "Prebudenie knihomoľa / Prebudenie knihomoľky"
        assert get(conn, reader.id, "two_books").name == "Ešte jednu, prosím!"
        conn.execute("UPDATE readers SET badge_names = 'girl'")
        assert get(conn, reader.id, "first_finish").name == "Prebudenie knihomoľky"


def test_every_badge_has_its_own_emoji(conn):
    icons = [entry[2] for entry in badges.CATALOG] + ["🏁"]
    icons += [b.icon for b in badges.family_badges(conn)]
    assert len(icons) == len(set(icons))


def test_all_57_badges_exist(conn, reader):
    ids = {entry[0] for entry in badges.CATALOG} | {"goal_getter"}
    ids |= {b.id for b in badges.family_badges(conn)}
    assert len(ids) == 57
    assert set(CASES) | {"never_give_up", "once_more"} == {e[0] for e in badges.CATALOG}
