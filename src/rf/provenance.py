"""Record where each raw data file came from, at the moment it is downloaded."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES_MD = REPO_ROOT / "docs" / "SOURCES.md"


def sha256(path: str | Path) -> str:
    """SHA-256 of a file, read in chunks so large files are fine."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _cell(value: str) -> str:
    """Make a value safe for one Markdown table cell."""
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def record_source(
    path: str | Path,
    url: str,
    licence: str,
    notes: str = "",
    retrieved: datetime | None = None,
    sources_md: str | Path = SOURCES_MD,
) -> str:
    """Append one provenance row for a downloaded file to docs/SOURCES.md.

    Call this straight after saving each raw file. Returns the row written.
    `retrieved` defaults to now; if given, it must be timezone-aware.
    """
    path = Path(path)
    if retrieved is None:
        retrieved = datetime.now(timezone.utc)
    elif retrieved.tzinfo is None:
        raise ValueError("retrieved must be timezone-aware (e.g. datetime.now(timezone.utc))")
    stamp = retrieved.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    try:
        shown = path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        shown = path.as_posix()

    cells = [shown, url, licence, stamp, sha256(path), notes]
    row = "| " + " | ".join(_cell(c) for c in cells) + " |\n"

    sources_md = Path(sources_md)
    existing = sources_md.read_text(encoding="utf-8") if sources_md.exists() else ""
    with open(sources_md, "a", encoding="utf-8") as f:
        if existing and not existing.endswith("\n"):
            f.write("\n")
        f.write(row)
    return row
