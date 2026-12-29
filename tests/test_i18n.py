"""Translation completeness, plural forms, formats and language selection."""

from __future__ import annotations

import ast
import re
import string
from datetime import datetime
from pathlib import Path

import pytest
from flask import Flask
from jinja2 import Environment, nodes
from markupsafe import Markup

from readback import i18n
from readback.config import load_settings

SRC = Path(i18n.__file__).parent
NAMES = {"t", "tn", "N_"}


def _python_texts():
    for path in SRC.rglob("*.py"):
        if path.name == "i18n.py":
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
                continue
            if node.func.id not in NAMES or not node.args:
                continue
            count = 2 if node.func.id == "tn" else 1
            args = node.args[:count]
            assert not any(isinstance(a, (ast.JoinedStr, ast.BinOp)) for a in args), (
                f"{path.name}:{node.lineno}: translate a literal, not a built string"
            )
            if all(isinstance(a, ast.Constant) for a in args):
                values = tuple(a.value for a in args)
                yield path.name, values if count == 2 else values[0]


def _template_texts():
    env = Environment()
    for path in (SRC / "web" / "templates").glob("*.html"):
        tree = env.parse(path.read_text(encoding="utf-8"))
        for node in tree.find_all(nodes.Call):
            if not isinstance(node.node, nodes.Name) or node.node.name not in NAMES:
                continue
            count = 2 if node.node.name == "tn" else 1
            args = node.args[:count]
            assert not any(isinstance(a, (nodes.Concat, nodes.Add, nodes.Mod)) for a in args), (
                f"{path.name}:{node.lineno}: translate a literal, not a built string"
            )
            if all(isinstance(a, nodes.Const) for a in args):
                values = tuple(a.value for a in args)
                yield path.name, values if count == 2 else values[0]


def test_every_text_has_a_slovak_version():
    missing = sorted(
        {f"{name}: {key!r}" for name, key in [*_python_texts(), *_template_texts()]
         if key not in i18n.SK}
    )
    assert not missing, "\n".join(missing)


def _fields(text):
    return {field for _, field, _, _ in string.Formatter().parse(text) if field is not None}


def test_placeholders_match():
    for key, value in i18n.SK.items():
        if isinstance(key, str):
            assert _fields(value) == _fields(key), key
        else:
            assert len(value) == 4, key


def _app(lang):
    app = Flask(__name__)
    app.config["READBACK_SETTINGS"] = load_settings({"READBACK_LANG": lang})
    return app


@pytest.mark.parametrize(
    "number, word",
    [(1, "bod"), (2, "body"), (4, "body"), (0, "bodov"), (5, "bodov"), (1.5, "bodu"), (2.0, "body")],
)
def test_slovak_plural_forms(number, word):
    with _app("sk").app_context():
        assert i18n.tn("point", "points", number) == word


def test_english_plural_forms():
    assert [i18n.tn("point", "points", n) for n in (1, 0, 2, 1.5)] == [
        "point", "points", "points", "points",
    ]


def test_language_follows_the_running_app():
    assert i18n.t("Parent area") == "Parent area"
    with _app("sk").app_context():
        assert i18n.t("Parent area") != "Parent area"
    with _app("en").app_context():
        assert i18n.t("Parent area") == "Parent area"


def test_markup_values_stay_and_others_are_escaped():
    result = i18n.t("{a} and {b}", a=Markup("<b>x</b>"), b="<i>")
    assert result == "<b>x</b> and &lt;i&gt;"


def test_numbers_and_dates():
    when = datetime(2026, 12, 29)
    assert (i18n.format_number(1.5), i18n.format_number(3.0)) == ("1.5", "3")
    assert (i18n.format_date(when), i18n.format_day(when)) == ("Dec 29, 2026", "Dec 29")
    with _app("sk").app_context():
        assert i18n.format_number(1.5) == "1,5"
        assert (i18n.format_date(when), i18n.format_day(when)) == ("29. 12. 2026", "29. 12.")


def test_command_line_messages_stay_english(tmp_path, monkeypatch, capsys):
    from readback.cli import main

    monkeypatch.delenv("READBACK_LANG", raising=False)
    monkeypatch.setenv("READBACK_DB", str(tmp_path / "cli.db"))
    csv = tmp_path / "books.csv"
    csv.write_text("title,points\nBad,abc\nGood,1\n", encoding="utf-8")
    main(["import-books", str(csv)])
    out = capsys.readouterr()
    assert "Imported 1 new" in out.out
    assert "is not a number" in out.err


def test_every_font_weight_has_a_latin_extended_face():
    css = (SRC / "web" / "static" / "fonts.css").read_text(encoding="utf-8")
    faces = re.findall(r"@font-face \{(.*?)\}", css, re.S)
    seen: dict = {}
    for face in faces:
        family = re.search(r"font-family: '(\w+)'", face).group(1)
        weight = re.search(r"font-weight: (\d+)", face).group(1)
        url = re.search(r"url\('([^']+)'\)", face).group(1)
        assert (SRC / "web" / "static" / url).is_file(), url
        seen.setdefault((family, weight), []).append("U+0100-" in face)
    assert seen and all(sorted(flags) == [False, True] for flags in seen.values()), seen
