"""Cover and picture files, kept beside the database."""

from __future__ import annotations

import re
import secrets
from pathlib import Path

from .i18n import t

#: Folder name -> largest accepted file in bytes.
LIMITS = {"covers": 5 * 1024 * 1024, "pictures": 8 * 1024 * 1024}

_NAME = re.compile(r"[0-9a-f]{32}\.(jpg|png|webp|gif)")


def folder(db_path: str | Path, kind: str) -> Path:
    return Path(db_path).resolve().parent / kind


def _image_type(data: bytes) -> str | None:
    """The extension, decided by the first bytes and never by the file name."""
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def save(db_path: str | Path, kind: str, data: bytes) -> str:
    """Store an image and return its generated name; ``ValueError`` otherwise."""
    if len(data) > LIMITS[kind]:
        raise ValueError(t("That picture is too large."))
    extension = _image_type(data)
    if extension is None:
        raise ValueError(t("That file is not a picture (JPEG, PNG, WebP or GIF)."))
    target = folder(db_path, kind)
    target.mkdir(parents=True, exist_ok=True)
    name = f"{secrets.token_hex(16)}.{extension}"
    (target / name).write_bytes(data)
    return name


def exists(db_path: str | Path, kind: str, name: str) -> bool:
    return bool(_NAME.fullmatch(name or "")) and (folder(db_path, kind) / name).is_file()


def delete(db_path: str | Path, kind: str, name: str) -> None:
    if exists(db_path, kind, name):
        (folder(db_path, kind) / name).unlink(missing_ok=True)
