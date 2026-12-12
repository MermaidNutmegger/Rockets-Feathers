# Interview notes

## Can I trace a number back to its source?

I keep the file as downloaded and record its public link, retrieval time, licence and SHA-256 fingerprint. That lets me distinguish two editions of the same file. A link alone would take me to the latest edition.

## What is one observation?

In the station database it is one forecourt in one retrieval. The public file contains a station identifier, several grades and their own price timestamps. I keep the publication and retrieval times separate. Two downloads of the same release would give me two captures but no extra evidence of price adjustment.

## Why use the CSV?

I can verify the public CSV without an account. It gives me snapshots, so I cannot claim to observe the sequence of changes between releases. An authenticated incremental feed might help with timing. I would first check its event coverage and retention.

## How do I know the collector worked?

I compare the live header with the one I tested, check for missing and duplicate IDs, compare counts and inspect update times. DuckDB lets me check the panel in SQL and compressed Parquet keeps a separate copy of each processed snapshot. A stable station count alone cannot rule out stations entering or leaving.

## Questions awaiting evidence

The ECM, the 2022 exclusion, competition and location choice, zonal pricing, implications for the CMA and improvements with better data all need actual results. No confirmatory model has been run.
