"""Cover and picture files."""

import pytest

from readback import files

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


def test_saved_name_is_generated_and_typed_by_content(tmp_path):
    db = tmp_path / "r.db"
    name = files.save(db, "pictures", PNG)
    assert name.endswith(".png") and files.exists(db, "pictures", name)
    files.delete(db, "pictures", name)
    assert not files.exists(db, "pictures", name)


@pytest.mark.parametrize("data", [b"<html>", PNG + b"0" * (8 * 1024 * 1024)])
def test_refuses_non_images_and_oversized(tmp_path, data):
    with pytest.raises(ValueError):
        files.save(tmp_path / "r.db", "pictures", data)


@pytest.mark.parametrize("name", ["../r.db", "a.png", "", None])
def test_only_generated_names_are_served(tmp_path, name):
    assert not files.exists(tmp_path / "r.db", "pictures", name)
