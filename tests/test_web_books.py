"""Adding a book by link or saved page, editing it, and stored files."""

import io
import re
from pathlib import Path

import httpx
import pytest

from readback import files, importers
from readback.config import Settings
from readback.db import connect
from readback.web.app import create_app

PAGES = Path(__file__).parent / "fixtures" / "pages"
JPEG = b"\xff\xd8\xff" + b"0" * 20
URL = "https://www.databazeknih.cz/prehled-knihy/vymyslena-1"


@pytest.fixture()
def web_settings(tmp_path):
    return Settings(
        db_path=tmp_path / "web.db", host="127.0.0.1", port=5057,
        llm_base_url="http://localhost:9/v1", llm_api_key="", llm_model="m",
        pass_threshold=0.8, parent_pin="", secret_key="k", lang="en",
    )


@pytest.fixture()
def client(web_settings):
    return create_app(web_settings).test_client()


@pytest.fixture()
def site(monkeypatch):
    """A fake databazeknih; set ``site['cover']`` to change the cover answer."""
    state = {"cover": httpx.Response(200, content=JPEG)}
    page = (PAGES / "databazeknih.html").read_bytes()

    def handler(request):
        if request.url.path.endswith(".jpg"):
            return state["cover"]
        return httpx.Response(200, content=page)

    monkeypatch.setattr(
        importers, "make_client",
        lambda: httpx.Client(transport=httpx.MockTransport(handler)),
    )
    return state


def rows(settings, sql="SELECT * FROM books"):
    conn = connect(settings.db_path)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def preview_fields(html):
    fields = dict(re.findall(r'name="(\w+)" value="([^"]*)"', html))
    fields["summary"] = re.search(r'name="summary"[^>]*>(.*?)</textarea>', html, re.S).group(1)
    return fields


def test_preview_saves_nothing_then_save_inserts(client, web_settings, site):
    page = client.post("/parent/books/link", data={"url": URL}).get_data(as_text=True)
    assert "Vymyslené zvieratá" in page and not rows(web_settings)
    fields = preview_fields(page)
    assert client.get(f"/covers/{fields['cover']}").status_code == 200
    fields.update(points="3,5", pages="120")
    client.post("/parent/books/save", data=fields)
    (book,) = rows(web_settings)
    assert (book["points"], book["pages"], book["isbn"]) == (3.5, 120, "9788000000011")
    assert book["source_url"] == URL


@pytest.mark.parametrize("changes", [
    {"title": "Iný názov", "isbn": "978 80 000 0001 1"},
    {"title": "VYMYSLENÉ ZVIERATÁ", "isbn": ""},
])
def test_same_book_is_updated_and_keeps_points(client, web_settings, site, changes):
    fields = preview_fields(client.post("/parent/books/link", data={"url": URL}).get_data(as_text=True))
    client.post("/parent/books/save", data={**fields, "points": "4"})
    again = client.post("/parent/books/link", data={"url": URL}).get_data(as_text=True)
    assert "already on the shelf" in again and preview_fields(again)["points"] == "4.0"
    client.post("/parent/books/save", data={**fields, **changes, "points": "4"})
    assert len(rows(web_settings)) == 1


def test_a_failed_cover_still_saves(client, web_settings, site):
    site["cover"] = httpx.Response(403)
    page = client.post("/parent/books/link", data={"url": URL}).get_data(as_text=True)
    client.post("/parent/books/save", data=preview_fields(page))
    assert rows(web_settings)[0]["cover"] == ""


def test_unsupported_site_lists_the_supported_ones(client):
    page = client.post(
        "/parent/books/link", data={"url": "https://example.com/x"}, follow_redirects=True
    ).get_data(as_text=True)
    for name in ("databazeknih.cz", "martinus.sk", "pantarhei.sk"):
        assert name in page


def test_saved_page_upload_and_edit_and_delete(client, web_settings, site):
    upload = (io.BytesIO((PAGES / "pantarhei.html").read_bytes()), "p.htm")
    page = client.post("/parent/books/page", data={"page": upload}).get_data(as_text=True)
    client.post("/parent/books/save", data=preview_fields(page))
    (book,) = rows(web_settings)
    fields = preview_fields(client.get(f"/parent/books/{book['id']}/edit").get_data(as_text=True))
    fields.update(series="Doba", genres="Humor, Zvieratá", cover_file=(io.BytesIO(JPEG), "c.jpg"))
    client.post(f"/parent/books/{book['id']}/edit", data=fields)
    (book,) = rows(web_settings)
    assert book["series"] == "Doba" and "Zvieratá" in book["genres"]
    cover = book["cover"]
    client.post(f"/parent/books/{book['id']}/delete", data={"confirm": "yes"})
    assert not files.exists(web_settings.db_path, "covers", cover)


def test_bad_values_keep_the_form_and_scripts_are_not_stored_as_links(client, web_settings):
    page = client.post("/parent/books/save", data={"title": "T", "pages": "many", "author": "Kept"})
    assert "Kept" in page.get_data(as_text=True) and not rows(web_settings)
    client.post("/parent/books/save", data={"title": "T", "source_url": "javascript:alert(1)"})
    assert rows(web_settings)[0]["source_url"] == ""


def test_too_large_upload_and_unknown_files(client):
    big = {"page": (io.BytesIO(b"0" * (26 * 1024 * 1024)), "p.htm")}
    assert client.post("/parent/books/page", data=big).status_code == 413
    assert client.get("/pictures/nothing.jpg").status_code == 404
    assert client.get("/covers/..%2Fweb.db").status_code == 404
