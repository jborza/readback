"""Daily and weekly copies of the database, and of the pictures beside it."""

from __future__ import annotations

import shutil
import sqlite3
from datetime import date, timedelta

from readback import backup, diary, files
from readback.db import connect
from readback.web import app as web_app

START = date(2026, 12, 29)
PNG = b"\x89PNG\r\n\x1a\n"


def names(folder):
    return sorted(path.name for path in folder.iterdir())


def test_eight_days_of_use(settings, monkeypatch):
    day = START
    monkeypatch.setattr(web_app, "today", lambda: day.isoformat())
    client = web_app.create_app(settings).test_client()
    for offset in range(8):
        day = START + timedelta(days=offset)
        client.get("/")
        client.get("/")

    root = settings.db_path.parent / "backup"
    assert names(root / "daily") == [
        f"settings-{START + timedelta(days=n)}.db" for n in range(3, 8)
    ]
    assert names(root / "weekly") == ["settings-2026-W53.db", "settings-2027-W01.db"]


def test_restored_copy_has_the_books_and_diary(conn, book, reader, tmp_path):
    db_path = tmp_path / "readback-test.db"
    diary.save_entry(conn, reader.id, book.id, {"characters": "Bilbo"})
    picture = files.save(db_path, "pictures", PNG)

    backup.run(db_path, START)
    conn.execute("DELETE FROM books")
    conn.commit()
    files.delete(db_path, "pictures", picture)
    backup.run(db_path, START)  # same day: the good copy stays

    restored = tmp_path / "restored.db"
    shutil.copy(tmp_path / "backup/daily/readback-test-2026-12-29.db", restored)
    copy = connect(restored)
    assert [r["title"] for r in copy.execute("SELECT title FROM books")] == ["The Hobbit"]
    assert diary.get_entry(copy, reader.id, book.id)["characters"] == "Bilbo"
    copy.close()
    assert (tmp_path / "backup/pictures" / picture).read_bytes() == PNG


def test_old_copies_go_and_other_files_stay(settings):
    root = settings.db_path.parent / "backup"
    (root / "weekly").mkdir(parents=True)
    others = ["other-2020-W01.db", "settings-2020-W01.db.bak", "notes.txt"]
    for name in others:
        (root / "weekly" / name).write_text("mine")

    for week in range(6):
        backup.run(settings.db_path, START + timedelta(weeks=week))

    assert names(root / "weekly") == sorted(
        others + [f"settings-2027-W{week:02d}.db" for week in range(2, 6)]
    )


def test_damaged_database_does_not_push_out_good_copies(settings):
    backup.run(settings.db_path, START)
    settings.db_path.write_bytes(b"not a database" * 100)
    daily = settings.db_path.parent / "backup/daily"

    try:
        backup.run(settings.db_path, START + timedelta(days=1))
    except sqlite3.DatabaseError:
        pass
    else:
        raise AssertionError("a damaged database was backed up")
    assert names(daily) == ["settings-2026-12-29.db"]


def test_failure_is_shown_to_the_parent_and_the_app_works(settings, caplog):
    (settings.db_path.parent / "backup").write_text("in the way")
    client = web_app.create_app(settings).test_client()

    page = client.get("/parent")

    assert page.status_code == 200
    assert b"backup failed" in page.data
    assert "Database backup failed" in caplog.text


def test_no_warning_when_backups_work(settings):
    client = web_app.create_app(settings).test_client()

    assert b"backup failed" not in client.get("/parent").data
