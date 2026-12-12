# Private station collection

The owner approved local storage on 12 December 2026. Only code, provenance and reviewed aggregates may be shared. Do not publish the CSV, Parquet or DuckDB. [Source and terms](SOURCES.md) · [Decisions](DECISIONS.md).

## Collect and check

From the clone on Samuel's Windows device, run `./scripts/collect.ps1` in PowerShell. It uses the project environment, Google Chrome and the existing Codex browser runner. The external browser tool was tested with Node 24.24.0 and Playwright 1.62.1 ([release metadata](https://registry.npmjs.org/playwright/1.62.1)). No Python pins changed. On another machine supply Chrome, that browser tool and Node on PATH, set NODE_PATH to its modules directory and PYTHONPATH to src, and run `python -m rf.collector`. No One Login is needed for the public link.

A local Codex task is scheduled daily at 17:15 UK time. Keep the device and app available and check Scheduled for failed or missed runs. Check for gaps weekly, including after travel or sleep. This is separate from GitHub Actions. If moving to a hosted runner, test public access and private persistence there first. [GitHub documents a 60-day inactivity limit](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) for public scheduled workflows. Review activity weekly if that hosting choice changes.

The browser clicks the public link and passes the displayed update time and bytes to Python. The portal shows minute precision. Its label can precede individual timestamps by seconds. Retrieval time identifies a capture. Repeated captures of one publication are not independent price observations. Run one collector at a time. Check the log in docs/SOURCES.md and compare hashes before use.

Query data/processed/stations.duckdb with DuckDB.

```sql
SET TimeZone = 'UTC';
SELECT retrieved_utc, published_utc, count(*) AS stations,
       count(DISTINCT "forecourts.node_id") AS distinct_ids, min(source_sha256) AS hash
FROM snapshots GROUP BY retrieved_utc, published_utc ORDER BY retrieved_utc DESC;
```

## Recovery

If validation fails, inspect the error against the official page and the saved header. Preserve the raw file and log. Never lower a threshold to force a pass. Recheck the source, availability and station composition. For a valid archived file, call `rf.collector.index_snapshot(path, publication_datetime)` with the logged UTC publication time. Replay in retrieval order into a fresh processed directory to rebuild. Replaying the same capture does not append it twice. Times on the first log entry are UK winter time (UTC). Keep a private backup. A missing collection day cannot be inferred from the next snapshot.

## Acceptance checks

| Task | Risk | Verification |
|---|---|---|
| Terms and history | Mislabel third-party coverage or redistribute restricted fields | Read the portal, guide, licence and archive history. Record distinctions in SOURCES. |
| Snapshot | Overwrite data or expose a signed URL | Exclusive UTC filenames, immediate provenance, no signed links in logs |
| Database | Wrong column names, mixed offsets, duplicate IDs | Compare actual header, parse offsets, test malformed rows, count unique IDs and replay |
| Monitoring | Accept a partial or stale feed | Test both sides of the count threshold, reject future and stale labels, compare latest successful runs |
| Scheduling | Machine offline or permissions lapse | Daily local task and weekly review of successful times. Unattended run pending verification. |
