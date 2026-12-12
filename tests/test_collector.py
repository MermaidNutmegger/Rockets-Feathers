import csv
import io
from datetime import datetime, timedelta, timezone

import duckdb
import pandas as pd
import pytest

from rf.collector import HEADER, ID, archive, index_snapshot, parse_snapshot

START = datetime(2026, 12, 12, 9, tzinfo=timezone.utc)


def example(count):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, HEADER)
    writer.writeheader()
    for i in range(count):
        writer.writerow({ID: f"station{i}", "forecourts.public_phone_number": "excluded",
                         "forecourt_update_timestamp": "Sun Jul 05 2026 13:00:00 GMT+0100 (BST)"})
    return buffer.getvalue().encode()


def save(root, n, hour=0):
    (root / "docs").mkdir(exist_ok=True)
    when = START + timedelta(hours=hour)
    return archive(example(n), when, when, root)


def test_csv_schema_and_utc():
    data = example(2)
    frame = parse_snapshot(data)
    assert "forecourts.public_phone_number" not in frame
    assert frame.forecourt_update_timestamp.iloc[0] == pd.Timestamp("2026-07-05T12:00Z")
    for bad in (b"html", example(0), data.replace(b"station1", b"station0"),
                data.replace(b"station1", b""), data + b"partial,row\n"):
        with pytest.raises(ValueError):
            parse_snapshot(bad)


def test_provenance_and_no_overwrite(tmp_path):
    raw = save(tmp_path, 2)
    assert raw.name == "fuel_finder_20261212T090000Z.csv"
    assert raw.name in (tmp_path / "docs/SOURCES.md").read_text()
    with pytest.raises(FileExistsError):
        save(tmp_path, 3)
    assert raw.read_bytes() == example(2)
    raw.write_bytes(example(1))  # simulate corruption in the disposable fixture
    with pytest.raises(ValueError, match="altered"):
        index_snapshot(raw, START, tmp_path)


def test_monitor_and_replay(tmp_path):
    raw = save(tmp_path, 10)
    assert index_snapshot(raw, START, tmp_path) == 10
    assert index_snapshot(raw, START, tmp_path) == 10
    with pytest.raises(ValueError, match="dropped"):
        index_snapshot(save(tmp_path, 8, 1), START, tmp_path)
    assert index_snapshot(save(tmp_path, 9, 2), START, tmp_path) == 9
    folder = tmp_path / "data/processed"
    assert len(list(folder.glob("*.parquet"))) == 2
    assert len(pd.read_parquet(folder / raw.with_suffix(".parquet").name)) == 10
    with duckdb.connect(str(folder / "stations.duckdb")) as db:
        assert db.execute("SELECT count(*) FROM snapshots").fetchone() == (19,)


@pytest.mark.parametrize("hours", [-1, 37])
def test_update_clock(tmp_path, hours):
    with pytest.raises(ValueError, match="Stale or future"):
        index_snapshot(save(tmp_path, 1), START - timedelta(hours=hours), tmp_path)
