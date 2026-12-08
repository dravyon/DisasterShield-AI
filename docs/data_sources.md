# Data sources and assumptions

## In use

- NASA POWER Daily Point API: https://power.larc.nasa.gov/docs/services/api/temporal/daily/ . Parameter: `PRECTOTCORR`; daily precipitation in millimeters. The API returns nearest-grid point values. See NASA POWER documentation for parameter semantics and caveats.
- Four representative coordinates are configured in `config/study_area.json`; these are point proxies, not official district geometries.

## Candidate additions (verify access, coverage, and terms before use)

- Tamil Nadu Geographical Information System (TNGIS): official state spatial layers; may require registration.
- National Water Data Portal district boundary dataset / official NIC boundary services: boundary context, with vintage/resolution checked before analysis.
- DFO / Global Flood Database / DesInventar / government disaster reports: potential event inventories, but coverage and inclusion thresholds vary. A missing event entry is not evidence that flooding did not occur.

## Target and evaluation

For Phase 1, target is rainfall on day t+1 greater than the 95th percentile of training-period next-day rainfall. This avoids pretending there are verified flood labels and keeps threshold estimation out of held-out time. It is not a flood forecast. The first split is chronological, by unique date, so all district rows on a date stay in one partition. The initial validation dates remain unused while providing a buffer for later model selection.
