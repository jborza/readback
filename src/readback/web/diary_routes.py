"""Notes and diary pages for children; levels and the bonus for parents."""

from __future__ import annotations

from flask import abort, current_app, flash, redirect, render_template, request, url_for

from .. import bookshelf, books as books_module, diary, files, points as points_module
from .. import review as review_module
from ..i18n import format_number, t, tn
from ..models import local_day, today


def register(app, get_db) -> None:
    def db_path():
        return current_app.config["READBACK_SETTINGS"].db_path

    def require(reader_id: int, book_id: int | None = None):
        db = get_db()
        try:
            summary = points_module.reader_summary(db, reader_id)
        except ValueError:
            abort(404)
        if book_id is None:
            return db, summary
        book = books_module.get_book(db, book_id)
        if book is None:
            abort(404)
        return db, summary, book

    def back(reader_id: int, book_id: int):
        return redirect(url_for("book_page", reader_id=reader_id, book_id=book_id))

    def attempt(action, done: str | None = None) -> None:
        try:
            action()
        except ValueError as exc:
            flash(str(exc), "error")
        else:
            if done:
                flash(done, "success")

    @app.get("/reader/<int:reader_id>/books")
    def reader_books(reader_id: int):
        db, summary = require(reader_id)
        return render_template(
            "reader_books.html", summary=summary, books=books_module.list_books(db)
        )

    @app.get("/reader/<int:reader_id>/book/<int:book_id>")
    def book_page(reader_id: int, book_id: int):
        db, summary, book = require(reader_id, book_id)
        level = diary.level_of(db, reader_id)
        has_quiz = db.execute(
            "SELECT 1 FROM quizzes WHERE book_id = ?", (book_id,)
        ).fetchone()
        done = next(iter(bookshelf.finished(db, reader_id, book_id)), None)
        quizzes = review_module.list_approved(db, book_id)
        return render_template(
            "book_page.html",
            done=done,
            quiz_id=quizzes[0].id if quizzes else None,
            summary=summary,
            book=book,
            level=level,
            entry=diary.get_entry(db, reader_id, book_id) or {},
            fields=diary.fields_for(level),
            notes=[
                {**note, "day": local_day(note["written_at"])}
                for note in diary.notes_for(db, reader_id, book_id)
            ],
            finish=diary.finish_info(db, reader_id, book_id),
            can_log=has_quiz is None,
            smileys=diary.SMILEYS,
            difficulties=diary.DIFFICULTIES,
            today=today(),
        )

    @app.post("/reader/<int:reader_id>/book/<int:book_id>/note")
    def book_note(reader_id: int, book_id: int):
        db, _, _ = require(reader_id, book_id)
        attempt(
            lambda: diary.add_note(
                db, reader_id, book_id,
                request.form.get("text", ""), request.form.get("page", ""),
            ),
            t("Note added."),
        )
        return back(reader_id, book_id)

    @app.post("/reader/<int:reader_id>/book/<int:book_id>/diary")
    def book_diary(reader_id: int, book_id: int):
        db, _, _ = require(reader_id, book_id)
        old = (diary.get_entry(db, reader_id, book_id) or {}).get("picture", "")
        picture = None
        upload = request.files.get("picture")
        if upload is not None and upload.filename:
            try:
                picture = files.save(db_path(), "pictures", upload.read())
            except ValueError as exc:
                flash(str(exc), "error")
        awarded, problems = diary.save_entry(
            db, reader_id, book_id, request.form.to_dict(), picture=picture
        )
        if picture and old:
            files.delete(db_path(), "pictures", old)
        for problem in problems:
            flash(problem, "error")
        flash(t("Diary saved."), "success")
        if awarded:
            flash(
                t(
                    "The entry is complete: +{points} {noun}.",
                    points=format_number(awarded),
                    noun=tn("point", "points", awarded),
                ),
                "success",
            )
        return back(reader_id, book_id)

    @app.post("/reader/<int:reader_id>/book/<int:book_id>/finished")
    def book_finished(reader_id: int, book_id: int):
        db, _, _ = require(reader_id, book_id)
        attempt(
            lambda: diary.set_finish_date(db, reader_id, book_id, request.form.get("date", "")),
            t("Date saved."),
        )
        return back(reader_id, book_id)

    @app.post("/reader/<int:reader_id>/book/<int:book_id>/reread")
    def book_reread(reader_id: int, book_id: int):
        db, _, _ = require(reader_id, book_id)
        attempt(
            lambda: diary.record_reread(db, reader_id, book_id, request.form.get("date", "")),
            t("Read again: recorded."),
        )
        return back(reader_id, book_id)

    @app.get("/reader/<int:reader_id>/diary/print")
    def diary_print(reader_id: int):
        db, summary = require(reader_id)
        return render_template(
            "diary_print.html",
            summary=summary,
            entries=diary.diary_for(db, reader_id),
            fields=diary.TEXT_FIELDS,
            difficulties=dict(diary.DIFFICULTIES),
        )

    @app.get("/parent/diary")
    def parent_diary():
        db = get_db()
        readers = db.execute(
            "SELECT id, name, diary_level FROM readers ORDER BY lower(name), id"
        ).fetchall()
        return render_template(
            "parent_diary.html",
            readers=readers,
            amount=format_number(diary.bonus_amount(db)),
            bonuses=diary.awarded_bonuses(db),
        )

    @app.post("/parent/reader/<int:reader_id>/level")
    def parent_reader_level(reader_id: int):
        db, _ = require(reader_id)
        attempt(
            lambda: diary.set_level(db, reader_id, request.form.get("level", type=int)),
            t("Level saved."),
        )
        return redirect(url_for("parent_diary"))

    @app.post("/parent/diary/bonus")
    def parent_diary_bonus():
        attempt(
            lambda: diary.set_bonus_amount(get_db(), request.form.get("amount", "")),
            t("Bonus saved."),
        )
        return redirect(url_for("parent_diary"))

    @app.post("/parent/diary/<int:entry_id>/revoke")
    def parent_diary_revoke(entry_id: int):
        diary.revoke_bonus(get_db(), entry_id)
        flash(t("Bonus taken back."), "success")
        return redirect(url_for("parent_diary"))
