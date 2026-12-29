"""Parent routes: add a book by link or saved page, and edit its details."""

from __future__ import annotations

from flask import abort, current_app, flash, redirect, render_template, request, url_for

from .. import books as books_module, files, importers
from ..i18n import t


def register(app, get_db) -> None:
    def db_path():
        return current_app.config["READBACK_SETTINGS"].db_path

    def form_values(book) -> dict:
        values = {name: getattr(book, name, "") for name in books_module.DETAILS}
        values["genres"] = ", ".join(book.genres)
        return {key: "" if value is None else value for key, value in values.items()}

    def show_form(values, *, cover="", source_url="", book=None, match=None):
        return render_template(
            "book_form.html",
            values=values,
            cover=cover,
            source_url=source_url,
            book=book,
            match=match,
        )

    def uploaded(field: str) -> bytes | None:
        upload = request.files.get(field)
        if upload is None or not upload.filename:
            return None
        return upload.read()

    def download_cover(client, processor, url: str) -> str:
        """The cover's stored name, or "" — a missing cover never blocks a book."""
        if not url:
            return ""
        try:
            data, _ = importers.fetch(
                client, url, processor.accepts_image, files.LIMITS["covers"]
            )
            return files.save(db_path(), "covers", data)
        except ValueError:
            flash(t("The cover could not be downloaded. You can add a picture of it."), "error")
            return ""

    def preview(client, processor, record):
        author = ", ".join(record.authors)
        match = books_module.find_match(
            get_db(), isbn=record.isbn, title=record.title, author=author
        )
        values = {
            "title": record.title,
            "author": author,
            "isbn": record.isbn,
            "points": "",
            "summary": record.summary,
            "genres": ", ".join(record.genres),
            "publisher": record.publisher,
            "year": record.year or "",
            "pages": record.pages or "",
            "series": record.series,
        }
        if match is not None:
            # Keep what the shelf knows where the page says nothing.
            old = form_values(match)
            values = {key: value or old[key] for key, value in values.items()}
            values["points"] = old["points"]
        cover = download_cover(client, processor, record.cover_url)
        return show_form(
            values, cover=cover, source_url=record.source_url, match=match
        )

    @app.post("/parent/books/link")
    def parent_books_link():
        try:
            with importers.make_client() as client:
                processor, record = importers.fetch_book(
                    request.form.get("url", ""), client
                )
                return preview(client, processor, record)
        except importers.ImportError_ as exc:
            flash(str(exc), "error")
            return redirect(url_for("parent_books"))

    @app.post("/parent/books/page")
    def parent_books_page():
        data = uploaded("page")
        if data is None:
            flash(t("Choose a saved page first."), "error")
            return redirect(url_for("parent_books"))
        try:
            processor, record = importers.parse_saved(data)
            with importers.make_client() as client:
                return preview(client, processor, record)
        except importers.ImportError_ as exc:
            flash(str(exc), "error")
            return redirect(url_for("parent_books"))

    def store(book=None):
        """Save the preview or edit form; on a bad value show it again."""
        db = get_db()
        form = request.form
        cover = form.get("cover", "")
        if not files.exists(db_path(), "covers", cover):
            cover = ""
        source_url = form.get("source_url", "")
        if not any(p.accepts(source_url) for p in importers.PROCESSORS):
            source_url = ""
        try:
            data = uploaded("cover_file")
            if data is not None:
                cover = files.save(db_path(), "covers", data)
            details = books_module.parse_details(form)
            target = book or books_module.find_match(
                db,
                isbn=details["isbn"] or "",
                title=details["title"],
                author=details["author"],
            )
            if cover:
                details["cover"] = cover
            if source_url:
                details["source_url"] = source_url
            books_module.write_book(db, details, book_id=target.id if target else None)
        except ValueError as exc:
            flash(str(exc), "error")
            values = {name: form.get(name, "") for name in books_module.DETAILS}
            return show_form(values, cover=cover, source_url=source_url, book=book)
        if target and cover and target.cover != cover:
            files.delete(db_path(), "covers", target.cover)
        flash(t("Saved {title}.", title=details["title"]), "success")
        return redirect(url_for("parent_books"))

    @app.post("/parent/books/save")
    def parent_books_save():
        return store()

    @app.route("/parent/books/<int:book_id>/edit", methods=["GET", "POST"])
    def parent_books_edit(book_id: int):
        book = books_module.get_book(get_db(), book_id)
        if book is None:
            abort(404)
        if request.method == "POST":
            return store(book)
        return show_form(
            form_values(book), cover=book.cover, source_url=book.source_url, book=book
        )
