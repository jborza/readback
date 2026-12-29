"""Book page, notes, diary, printing and the parent's diary settings."""

import io

from readback import diary
from readback.db import connect
from readback.quiz.prompts import build_prompt
from readback.books import get_book
from test_web_books import JPEG, client, rows, web_settings  # noqa: F401


def seed(settings):
    conn = connect(settings.db_path)
    with conn:
        conn.execute("INSERT INTO readers (name, created_at) VALUES ('Ada', '2026-01-01T00:00:00+00:00')")
        conn.execute("INSERT INTO books (title, points, created_at) VALUES ('Kniha', 2, 'x')")
    conn.close()


def test_note_diary_picture_and_print(client, web_settings):
    seed(web_settings)
    assert "Kniha" in client.get("/reader/1/books").get_data(as_text=True)
    client.post("/reader/1/book/1/note", data={"text": "secret note", "page": "3"})
    bad = {"about": "secret diary", "picture": (io.BytesIO(b"<svg>"), "x.png")}
    page = client.post("/reader/1/book/1/diary", data=bad, follow_redirects=True).get_data(as_text=True)
    assert "not a picture" in page and "secret diary" in page and "secret note" in page

    client.post("/reader/1/book/1/diary", data={"picture": (io.BytesIO(JPEG), "a.jpg")})
    first = rows(web_settings, "SELECT picture FROM diary_entries")[0][0]
    client.post("/reader/1/book/1/diary", data={"picture": (io.BytesIO(JPEG), "b.jpg")})
    assert client.get(f"/pictures/{first}").status_code == 404

    printed = client.get("/reader/1/diary/print").get_data(as_text=True)
    assert "secret diary" in printed and "<form" not in printed

    conn = connect(web_settings.db_path)
    prompt = str(build_prompt(get_book(conn, 1), 5))
    conn.close()
    assert "secret" not in prompt


def test_finish_reread_and_parent_settings(client, web_settings):
    seed(web_settings)
    client.post("/reader/1/manual", data={"book_id": "1", "date": "2026-01-02"})
    client.post("/reader/1/book/1/finished", data={"date": "2026-01-03"})
    client.post("/reader/1/book/1/reread", data={"date": "2026-02-02"})
    assert rows(web_settings, "SELECT finished_on FROM points_ledger")[0][0] == "2026-01-03"
    assert len(rows(web_settings, "SELECT * FROM rereads")) == 1

    client.post("/parent/reader/1/level", data={"level": "1"})
    client.post("/parent/diary/bonus", data={"amount": "2,5"})
    conn = connect(web_settings.db_path)
    assert (diary.level_of(conn, 1), diary.bonus_amount(conn)) == (1, 2.5)
    conn.close()
    assert client.get("/parent/diary").status_code == 200
    assert client.get("/reader/1/book/99").status_code == 404
