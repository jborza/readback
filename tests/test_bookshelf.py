"""The bookshelf of finished books and its decorations."""

import re
from pathlib import Path
from xml.etree import ElementTree

from readback import badges, bookshelf
from readback.db import connect
from test_web_books import client, rows, web_settings  # noqa: F401


def run(settings, *statements):
    conn = connect(settings.db_path)
    with conn:
        for statement in statements:
            conn.execute(statement)
    conn.close()


def seed(settings, titles=("Alfa", "Beta")):
    run(
        settings,
        "INSERT INTO readers (name, created_at) VALUES ('Ada', '2026-01-01T00:00:00+00:00')",
        *(
            f"INSERT INTO books (title, author, points, summary, notes, created_at) "
            f"VALUES ('{title}', 'Autor', 2, 'About {title}', 'parent only', 'x')"
            for title in titles
        ),
    )


def finish(client, book_id, date):
    client.post("/reader/1/manual", data={"book_id": str(book_id), "date": date})


def page(client, url="/reader/1"):
    return client.get(url).get_data(as_text=True)


def on_shelf(html):
    """Book ids in the order they stand on the shelf."""
    shelf = re.search(r'<ul class="bookshelf">(.*?)</ul>', html, re.S).group(1)
    return [int(n) for n in re.findall(r'href="/reader/1/book/(\d+)"', shelf)]


def test_empty_shelf(client, web_settings):
    seed(web_settings)
    html = page(client)
    assert on_shelf(html) == [] and "Nothing here yet" in html and "nib.svg" in html


def test_order_count_marks_and_no_parent_notes(client, web_settings):
    seed(web_settings)
    finish(client, 2, "2026-01-02")
    finish(client, 1, "2026-01-05")
    assert on_shelf(page(client)) == [1, 2]
    assert "2 books" in page(client)

    client.post("/reader/1/book/2/finished", data={"date": "2026-01-09"})
    client.post("/reader/1/book/2/reread", data={"date": "2026-02-01"})
    client.post("/reader/1/book/2/diary", data={"smiley": "😐"})
    html = page(client)
    assert on_shelf(html) == [2, 1]
    assert "😐" in html and "drawn-cover" in html and "Alfa" in html
    assert "parent only" not in html and "parent only" not in page(client, "/reader/1/book/1")


def test_book_page_details(client, web_settings):
    seed(web_settings)
    assert "About Alfa" in page(client, "/reader/1/book/1")
    run(
        web_settings,
        "INSERT INTO quizzes (book_id, status, created_at) VALUES (1, 'approved', 'x')",
        "INSERT INTO attempts (quiz_id, book_id, reader_id, kind, started_at, submitted_at, "
        "passed, total_questions, correct_answers) VALUES (1, 1, 1, 'quiz', 'x', 'x', 1, 5, 5)",
        "INSERT INTO points_ledger (reader_id, book_id, attempt_id, points, created_at) "
        "VALUES (1, 1, 1, 2, '2026-01-05T10:00:00+00:00')",
    )
    html = page(client, "/reader/1/book/1")
    assert "2 pts" in html and "3 out of 3 stars" in html and "Take it again" in html
    assert "3 out of 3 stars" in page(client)

    run(web_settings, "UPDATE quizzes SET status = 'draft'")
    assert "Take it again" not in page(client, "/reader/1/book/1")


def test_every_decoration_has_a_drawing_and_a_badge():
    drawings = Path(bookshelf.__file__).parent / "web" / "static" / "decor"
    badge_ids = {entry[0] for entry in badges.CATALOG}
    assert len(bookshelf.DECORATIONS) == 16
    for key, badge_id, _ in bookshelf.DECORATIONS:
        ElementTree.parse(drawings / f"{key}.svg")
        assert badge_id in badge_ids, key


def test_decorations_are_offered_chosen_and_lost(client, web_settings):
    seed(web_settings)
    assert 'value="plant"' not in page(client)
    finish(client, 1, "2026-01-02")
    html = page(client)
    assert 'value="plant"' in html and 'value="globe"' not in html
    assert 'alt="Potted plant"' not in html  # offered, not shown until ticked

    client.post("/reader/1/shelf", data={"decoration": ["plant", "globe", "nonsense"]})
    assert [r[0] for r in rows(web_settings, "SELECT decoration FROM shelf_decorations")] == ["plant"]
    assert 'alt="Potted plant"' in page(client)

    run(web_settings, "DELETE FROM points_ledger")
    assert 'alt="Potted plant"' not in page(client)
    assert len(rows(web_settings, "SELECT * FROM shelf_decorations")) == 1

    finish(client, 2, "2026-01-03")
    client.post("/reader/1/shelf", data={})
    assert not rows(web_settings, "SELECT * FROM shelf_decorations")
    assert client.post("/reader/9/shelf", data={}).status_code == 404


def test_arrange_and_spines(client, web_settings):
    books = [{"book_id": n} for n in range(1, 5)]
    items = bookshelf.arrange(books, ["a", "b", "c"])
    assert [i.get("book", {}).get("book_id") or i["decoration"] for i in items] == [
        1, 2, 3, "a", 4, "b", "c",
    ]
    assert bookshelf.arrange([], ["a"]) == [{"decoration": "a"}]

    seed(web_settings, titles=("A", "B", "C", "D"))
    for book_id in (1, 2, 3, 4):
        finish(client, book_id, "2026-01-02")
    conn = connect(web_settings.db_path)
    spines = {b["book_id"] for b in bookshelf.finished(conn, 1) if b["spine"]}
    conn.close()
    assert spines == {4}
    assert page(client).count('class="spine spine-') == 1
