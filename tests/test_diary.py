"""Diary levels, the bonus, finish dates and re-reads."""

import pytest

from readback import diary, points, rewards
from readback.models import today

FULL = {
    "smiley": "😀", "difficulty": "hard", "recommend": "yes", "finished_on": "2026-03-05",
    "characters": "a", "about": "b", "liked": "c", "plot": "d", "favourite": "e",
    "moment": "f", "genre_theme": "g", "opinion": "h", "comparison": "i",
}


def only(*names):
    return {name: FULL[name] for name in names}


ALWAYS = ("smiley", "difficulty", "recommend", "finished_on")


@pytest.mark.parametrize("level,extra", [
    (2, ("characters", "about", "liked")),
    (3, ("characters", "about", "liked", "plot", "favourite", "moment")),
    (4, tuple(k for k in FULL if k not in ALWAYS)),
])
def test_complete_needs_every_field_of_the_level(conn, reader, book, level, extra):
    diary.set_level(conn, reader.id, level)
    values = only(*ALWAYS, *extra)
    for missing in values:
        diary.save_entry(conn, reader.id, book.id, {**values, missing: ""})
        assert diary.get_entry(conn, reader.id, book.id)["completed_at"] is None, missing
    awarded, _ = diary.save_entry(conn, reader.id, book.id, values)
    assert awarded == 1.0


def test_level_one_needs_the_picture_but_not_the_sentence(conn, reader, book):
    diary.set_level(conn, reader.id, 1)
    assert diary.save_entry(conn, reader.id, book.id, only(*ALWAYS))[0] == 0
    assert diary.save_entry(conn, reader.id, book.id, {}, picture="p.png")[0] == 1.0


def test_half_an_entry_persists_and_a_level_change_keeps_text(conn, reader, book):
    diary.save_entry(conn, reader.id, book.id, {"about": "kept", "smiley": "🙂"})
    diary.set_level(conn, reader.id, 1)
    diary.save_entry(conn, reader.id, book.id, {"smiley": "😐"})
    entry = diary.get_entry(conn, reader.id, book.id)
    assert (entry["about"], entry["smiley"]) == ("kept", "😐")


def test_bonus_is_once_counts_as_points_not_books_and_can_be_taken_back(conn, reader, book):
    values = only(*ALWAYS, "characters", "about", "liked")
    rewards.set_goal(conn, reader.id, 1)
    assert diary.save_entry(conn, reader.id, book.id, values)[0] == 1.0
    assert diary.save_entry(conn, reader.id, book.id, values)[0] == 0
    summary = points.reader_summary(conn, reader.id)
    assert (summary.points_total, summary.books_passed) == (1.0, 0)
    assert rewards.weekly_points(conn, reader.id)[-1]["points"] == 1.0
    assert {b.id: b for b in rewards.badges_for(conn, reader.id)}["goal_getter"].earned

    diary.revoke_bonus(conn, diary.get_entry(conn, reader.id, book.id)["id"])
    diary.set_level(conn, reader.id, 3)
    values = only(*ALWAYS, "characters", "about", "liked", "plot", "favourite", "moment")
    assert diary.save_entry(conn, reader.id, book.id, values)[0] == 0
    assert points.reader_summary(conn, reader.id).points_total == 0
    assert rewards.weekly_points(conn, reader.id)[-1]["points"] == 0


def test_amount_zero_awards_nothing(conn, reader, book):
    diary.set_bonus_amount(conn, "0")
    values = only(*ALWAYS, "characters", "about", "liked")
    assert diary.save_entry(conn, reader.id, book.id, values)[0] == 0


@pytest.mark.parametrize("amount", ["-1", "x", "nan", "1001"])
def test_bad_bonus_amounts(conn, amount):
    with pytest.raises(ValueError):
        diary.set_bonus_amount(conn, amount)


def test_a_future_date_is_refused_but_the_text_is_kept(conn, reader, book):
    _, problems = diary.save_entry(
        conn, reader.id, book.id, {"about": "kept", "finished_on": "2999-01-01"}
    )
    entry = diary.get_entry(conn, reader.id, book.id)
    assert problems and entry["about"] == "kept" and entry["finished_on"] is None


def test_finish_date_comes_from_the_log_the_diary_or_today(conn, reader, book):
    diary.save_entry(conn, reader.id, book.id, {"finished_on": "2026-02-01"})
    points.log_manual_read(conn, reader.id, book.id)
    assert diary.finish_info(conn, reader.id, book.id)["day"] == "2026-02-01"
    diary.set_finish_date(conn, reader.id, book.id, "2026-01-15")
    assert diary.get_entry(conn, reader.id, book.id)["finished_on"] == "2026-01-15"


def test_logging_without_a_date_counts_today(conn, reader, book):
    points.log_manual_read(conn, reader.id, book.id)
    assert diary.finish_info(conn, reader.id, book.id)["day"] == today()


def test_rereads(conn, reader, book):
    with pytest.raises(ValueError):
        diary.record_reread(conn, reader.id, book.id)
    points.log_manual_read(conn, reader.id, book.id, finished_on="2026-01-01")
    with pytest.raises(ValueError):
        diary.record_reread(conn, reader.id, book.id, "2026-01-01")
    diary.record_reread(conn, reader.id, book.id, "2026-02-01")
    with pytest.raises(ValueError):
        diary.record_reread(conn, reader.id, book.id, "2026-02-01")
    with pytest.raises(ValueError):
        diary.set_finish_date(conn, reader.id, book.id, "2026-02-01")
    _, problems = diary.save_entry(conn, reader.id, book.id, {"finished_on": "2026-02-01"})
    assert problems and diary.finish_info(conn, reader.id, book.id)["day"] == "2026-01-01"
    summary = points.reader_summary(conn, reader.id)
    assert (summary.points_total, summary.books_passed) == (book.points, 1)


@pytest.mark.parametrize("text,page", [("", ""), ("x", "0"), ("x", "two")])
def test_bad_notes(conn, reader, book, text, page):
    with pytest.raises(ValueError):
        diary.add_note(conn, reader.id, book.id, text, page)
