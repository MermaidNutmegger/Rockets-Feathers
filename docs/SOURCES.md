# Data sources

## Planned sources

| Source | Series | Licence / terms | Status |
|---|---|---|---|
| DESNZ, Weekly road fuel prices | Two CSVs: 2003 to 2017, and 2018 onwards | Open Government Licence v3.0 (GOV.UK page footer; confirm no exception in the files) | Not downloaded |
| Bank of England Database | XUDLUSS: spot exchange rate, US$ into sterling (US$ per Â£1), daily | Bank of England Database terms and conditions (not OGL) | Not downloaded |
| US EIA | RBRTE: Europe Brent spot price FOB, US$ per barrel, daily (if chosen over ICE futures) | Check EIA copyright and reuse terms | Not downloaded |
| Fuel Finder | Station-level prices CSV | OGL v3.0 subject to exclusions, see below | Private snapshots |

## Fuel Finder (checked 12 December 2026)

[DESNZ access guidance](https://www.gov.uk/guidance/access-the-latest-fuel-prices-and-forecourt-data-via-api-or-email) describes current data twice daily. The [public download](https://www.developer.fuel-finder.service.gov.uk/fuel-finder/access-latest-fuelprices) displays the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) unless stated otherwise. Covered information can be copied, adapted, published and redistributed with attribution. Personal data and third-party rights are excluded. No separate CSV restriction was displayed on the public download path. No assessment of authenticated API terms is implied.

Contains public sector information licensed under the Open Government Licence v3.0. Source — DESNZ Fuel Finder.

The [CSV guide](https://www.developer.fuel-finder.service.gov.uk/fuel-finder/info-recipient/csv-guide) includes telephone numbers. Private storage only. Derived data exclude the phone field. The first raw header below is the source for src/rf/fuel_header.txt. It uses nested location, opening time and amenity names that differ from the guide. Preserve raw fuel price text until units are checked.

The [public API specification](https://www.developer.fuel-finder.service.gov.uk/fuel-finder/apis-ifr) describes incremental updates. Full retrospective availability and retention are [unverified]. The [independent archive](https://github.com/matthewgall/fuelfinder-archive/commits/main/data.csv) has a [file history](https://api.github.com/repos/matthewgall/fuelfinder-archive/commits?path=data.csv&per_page=1) extending to 16 February 2026 as checked today. Its workflow records changed files only. Commit time is not a price timestamp. No backfill was imported. Check continuity, licences, schema and overlap before combining sources.

## Provenance log

One row per raw file, appended by `rf.provenance.record_source()` when a download script saves it. Do not edit rows by hand.

| File | URL | Licence | Retrieved (UTC) | SHA-256 | Notes |
|---|---|---|---|---|---|
| data/raw/fuel_finder_20261212T095927Z.csv | https://www.developer.fuel-finder.service.gov.uk/fuel-finder/access-latest-fuelprices | OGL v3.0 (subject to exclusions) | 2026-12-12T09:59:27Z | 1af9386854466aa55902072fe1f550d5ad3ddd836914f693896aa0fac334e7b2 | Public CSV via download link. Portal showed 11 Dec 2026 16:00 UK. Private storage. |
| data/raw/fuel_finder_20261212T100303Z.csv | https://www.developer.fuel-finder.service.gov.uk/fuel-finder/access-latest-fuelprices | OGL v3.0 (subject to exclusions) | 2026-12-12T10:03:03Z | 21df42793374fad53097c9b3bcb483227d039b1f0246c64e9ff39561df70611f | Private CSV. Portal update 2026-12-12T10:00:00+00:00 |
