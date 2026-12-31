"""Daily and weekly copies of the database in ``backup/`` beside it."""

from __future__ import annotations

import os
import re
import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import date
from pathlib import Path

from . import files

KEEP_DAILY = 5
KEEP_WEEKLY = 4


def run(db_path: str | Path, day: date) -> None:
    """Make the copies due on ``day``; raises ``OSError`` or ``sqlite3.Error``."""
    db_path = Path(db_path).resolve()
    root = db_path.parent / "backup"
    year, week, _ = day.isocalendar()
    stem = re.escape(db_path.stem)
    _keep(db_path, root / "daily", day.isoformat(), rf"{stem}-\d{{4}}-\d\d-\d\d\.db", KEEP_DAILY)
    _keep(db_path, root / "weekly", f"{year}-W{week:02d}", rf"{stem}-\d{{4}}-W\d\d\.db", KEEP_WEEKLY)
    _copy_files(db_path, root)


def _keep(db_path: Path, folder: Path, period: str, pattern: str, count: int) -> None:
    """Copy the database for ``period`` unless done, then drop the oldest copies."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{db_path.stem}-{period}.db"
    if not target.exists():
        _write(target, lambda temporary: _copy_database(db_path, temporary))
    ours = sorted(p for p in folder.iterdir() if re.fullmatch(pattern, p.name))
    for old in ours[:-count]:
        old.unlink()


def _write(target: Path, fill) -> None:
    """Fill a temporary file, then rename: ``target`` is never half made."""
    handle, temporary = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    os.close(handle)
    try:
        fill(temporary)
        os.replace(temporary, target)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _copy_database(source: Path, target: str) -> None:
    with closing(sqlite3.connect(source)) as old, closing(sqlite3.connect(target)) as new:
        old.backup(new)
        # A damaged database must not push the good copies out.
        if new.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise sqlite3.DatabaseError(f"{source} is damaged")


def _copy_files(db_path: Path, root: Path) -> None:
    """Copy new pictures and covers; nothing is ever deleted here."""
    for kind in files.LIMITS:
        source = files.folder(db_path, kind)
        if not source.is_dir():
            continue
        (root / kind).mkdir(parents=True, exist_ok=True)
        for path in source.iterdir():
            if files.exists(db_path, kind, path.name) and not (root / kind / path.name).exists():
                _write(root / kind / path.name, lambda temporary: shutil.copyfile(path, temporary))
