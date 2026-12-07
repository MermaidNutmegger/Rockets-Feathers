import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from rf.provenance import record_source, sha256

HEADER = "| File | URL | Licence | Retrieved (UTC) | SHA-256 | Notes |\n|---|---|---|---|---|---|\n"


def test_sha256_matches_hashlib(tmp_path):
    f = tmp_path / "x.csv"
    f.write_bytes(b"a,b\n1,2\n")
    assert sha256(f) == hashlib.sha256(b"a,b\n1,2\n").hexdigest()


def test_record_source_appends_one_complete_row(tmp_path):
    md = tmp_path / "SOURCES.md"
    md.write_text(HEADER, encoding="utf-8")
    f = tmp_path / "prices.csv"
    f.write_bytes(b"date,price\n")
    when = datetime(2026, 12, 7, 9, 30, tzinfo=timezone.utc)

    row = record_source(f, "https://example.org/p.csv", "OGL v3", "note", retrieved=when, sources_md=md)

    assert md.read_text(encoding="utf-8") == HEADER + row
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    assert cells[1:4] == ["https://example.org/p.csv", "OGL v3", "2026-12-07T09:30:00Z"]
    assert cells[4] == hashlib.sha256(b"date,price\n").hexdigest()


def test_retrieved_time_is_converted_to_utc(tmp_path):
    md = tmp_path / "SOURCES.md"
    f = tmp_path / "x.csv"
    f.write_bytes(b"")
    bst = timezone(timedelta(hours=1))
    row = record_source(f, "u", "l", retrieved=datetime(2026, 7, 1, 10, 0, tzinfo=bst), sources_md=md)
    assert "2026-07-01T09:00:00Z" in row


def test_naive_datetime_is_rejected(tmp_path):
    f = tmp_path / "x.csv"
    f.write_bytes(b"")
    with pytest.raises(ValueError):
        record_source(f, "u", "l", retrieved=datetime(2026, 1, 1), sources_md=tmp_path / "S.md")


def test_pipes_in_notes_do_not_break_the_table(tmp_path):
    md = tmp_path / "SOURCES.md"
    f = tmp_path / "x.csv"
    f.write_bytes(b"")
    row = record_source(f, "u", "l", notes="a|b", sources_md=md)
    assert "a\\|b" in row
