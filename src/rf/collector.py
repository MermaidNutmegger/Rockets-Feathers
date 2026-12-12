"""Archive the public Fuel Finder CSV and index private, validated station snapshots."""
import csv
import io
import logging
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import pandas as pd

from rf.provenance import REPO_ROOT, record_source, sha256

PORTAL = "https://www.developer.fuel-finder.service.gov.uk/fuel-finder/access-latest-fuelprices"
# Actual public header, 12 December 2026. See docs/SOURCES.md for guide differences.
HEADER = Path(__file__).with_name("fuel_header.txt").read_text(encoding="utf8").splitlines()
ID = "forecourts.node_id"
# Operational thresholds and alternatives are in docs/DECISIONS.md, D3.
MIN_RETAINED = 0.90
MAX_AGE = timedelta(hours=36)


def parse_snapshot(content: bytes) -> pd.DataFrame:
    """Reject partial records and schema drift before indexing. Leave prices as reported."""
    reader = csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Fuel Finder header changed")
    rows = []
    for row in reader:
        if len(row) != len(HEADER):
            raise ValueError(f"Wrong field count at line {reader.line_num}")
        rows.append(row)
    frame = pd.DataFrame(rows, columns=HEADER, dtype="str")
    if frame.empty or frame[ID].str.strip().eq("").any() or frame[ID].duplicated().any():
        raise ValueError("Empty snapshot, missing station ID or duplicate station ID")
    # Contact data are irrelevant to price research. Keep them out of derived files.
    frame = frame.drop(columns=["forecourts.public_phone_number"])
    for name in frame.columns:
        if "timestamp" in name:
            # Explicit offset avoids interpreting a British summer observation as local PC time.
            values = frame[name].str.split(" (", regex=False).str[0].replace("", pd.NA)
            frame[name] = pd.to_datetime(values, format="%a %b %d %Y %H:%M:%S GMT%z", utc=True)
    return frame


def archive(content, retrieved, published, root=REPO_ROOT):
    """Write exclusively, then log even a malformed download so failures are auditable."""
    if retrieved.utcoffset() is None or published.utcoffset() is None:
        raise ValueError("Timezone required")
    retrieved = retrieved.astimezone(timezone.utc)
    published = published.astimezone(timezone.utc)
    raw = root / "data/raw" / retrieved.strftime("fuel_finder_%Y%m%dT%H%M%SZ.csv")
    raw.parent.mkdir(parents=True, exist_ok=True)
    with raw.open("xb") as f:
        f.write(content)
    record_source(raw, PORTAL, "OGL v3.0 (subject to exclusions)",
                  notes=f"Private CSV. Portal update {published.isoformat()}",
                  retrieved=retrieved, sources_md=root / "docs/SOURCES.md")
    return raw


def index_snapshot(raw, published, root=REPO_ROOT):
    """Index one retrieval once. Compare with accepted observations, never rejected rows."""
    retrieved = datetime.strptime(raw.name, "fuel_finder_%Y%m%dT%H%M%SZ.csv").replace(tzinfo=timezone.utc)
    if published.utcoffset() is None:
        raise ValueError("Timezone required")
    published = published.astimezone(timezone.utc)
    if not timedelta(0) <= retrieved - published <= MAX_AGE:
        raise ValueError("Stale or future portal update")
    digest = sha256(raw)
    log = (root / "docs/SOURCES.md").read_text(encoding="utf8").splitlines()
    if not any(raw.name in row and f"| {digest} |" in row for row in log):
        raise ValueError("Unlogged or altered CSV")
    frame = parse_snapshot(raw.read_bytes())
    frame["retrieved_utc"] = retrieved
    frame["published_utc"] = published
    frame["source_sha256"] = digest
    folder = root / "data/processed"
    folder.mkdir(exist_ok=True)
    target = folder / raw.with_suffix(".parquet").name
    with duckdb.connect(str(folder / "stations.duckdb")) as db:
        db.execute("SET TimeZone = 'UTC'")
        db.register("incoming", frame)
        db.execute("CREATE TABLE IF NOT EXISTS snapshots AS SELECT * FROM incoming LIMIT 0")
        existing = db.execute(
            "SELECT count(*), min(source_sha256), min(published_utc) FROM snapshots WHERE retrieved_utc = ?",
            [retrieved],
        ).fetchone()
        if existing[0]:
            if existing != (len(frame), digest, published):
                raise ValueError("Conflicting snapshot at this retrieval time")
            if target.exists():
                return len(frame)
        previous = db.execute(
            """SELECT count(*), published_utc FROM snapshots WHERE retrieved_utc < ?
               GROUP BY retrieved_utc, published_utc ORDER BY retrieved_utc DESC LIMIT 1""",
            [retrieved],
        ).fetchone()
        logging.info("UTC %s, stations %d, previous %s", retrieved, len(frame), previous)
        if previous and len(frame) < previous[0] * MIN_RETAINED:
            raise ValueError(f"Station count dropped from {previous[0]} to {len(frame)}")
        if previous and published < previous[1]:
            raise ValueError("Portal update moved backwards")
        temp = target.with_suffix(".parquet.part")
        frame.to_parquet(temp, compression="zstd", index=False)
        temp.replace(target)
        if not existing[0]:
            db.execute("INSERT INTO snapshots BY NAME SELECT * FROM incoming")
    return len(frame)


def collect():
    """Use the official public button. Never store a temporary download URL."""
    response = subprocess.run(
        ["node", str(REPO_ROOT / "scripts/fuel_browser.cjs"), PORTAL],
        capture_output=True, timeout=120, check=True,
    )
    label, content = response.stdout.split(b"\n", 1)
    retrieved = datetime.now(timezone.utc)
    published = datetime.strptime(label.decode(), "%d %B %Y at %I:%M %p").replace(tzinfo=timezone.utc)
    raw = archive(content, retrieved, published)
    return index_snapshot(raw, published)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(f"Accepted {collect()} stations")
