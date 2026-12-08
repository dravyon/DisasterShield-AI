# Website feature inventory

The site now opens on **Project guide** and groups its 12 pages under **Start here**, **Explore rainfall**, **Understand the model**, and **Community tools**. For simple explanations of every page, control, key word, and slide, see `plain_language_guide.md`.

## Included and connected to bundled data

- Overview dashboard with date and area controls, record counts, latest available reading, seasonal chart, spatial-repeat warning, and filtered CSV export.
- Rainfall analytics page with daily trend, monthly trend, seasonal pattern, and summary statistics.
- Interactive Folium map with a date selector, representative point markers, reading popups, and threshold coloring clearly labeled as an extreme-rainfall proxy.
- Model and data transparency page with baseline metrics, target definition, evaluation period, and limitations.
- Data Quality Center with date coverage, missing-day estimates, invalid and duplicate row checks, rainfall ranges, and repeated-series diagnostics.
- Historical Scenario Lab that replays the saved baseline on held-out historical dates and compares a rainfall-input sensitivity case. Scores are exploratory and uncalibrated.
- Model Evaluation Lab with precision, recall, F1, average precision, ROC-AUC, accuracy, and model error counts.
- Research Brief Builder with date/point filters, a source-aware HTML evidence brief, and a selected-observations CSV.
- Community Priority Scoring Lab with a downloadable input template, user-supplied 0–100 scores, mandatory source citations, configurable weights, relative ranks, and weight sensitivity scenarios.
- Expanded event explorer with upload validation, yearly and district summaries, map, table, and downloadable validated rows.
- Community-priority readiness page showing required hazard, flood, exposure, vulnerability, and boundary inputs. It does not generate an unsupported score.
- Flood event CSV upload page with required fields, source-linked point map, table, and blank header template. Uploaded files remain in the app session only.

## Planned after data becomes available

- Flood footprint and historical-event layers sourced from documented records.
- Boundary-based district or ward maps at a verified geographic resolution.
- Exposure layers for population, buildings, roads, and critical facilities.
- Sourced vulnerability indicators and sensitivity-tested priority rankings.
- Validated flood-event prediction with temporal and spatial evaluation.
- Calibrated model explanations and area-level uncertainty.
- Exportable area brief containing the data date, sources, assumptions, model version, score components, and limitations.
- Scenario analysis clearly marked as a simulation.
- Automated tests and a one-click reproducibility report after the initial feature set is reviewed.

## Data integrity requirements

- Distinguish historical observations, rainfall proxy estimates, flood estimates, and scenarios.
- Display a source, date, units, geographic resolution, and missing-data status.
- Keep missing flood records classified as unknown.
- Keep the current extreme-rainfall threshold separate from any future flood target.
- Never display unsupported community scores, live conditions, or operational warnings.
- Scenario replay outputs are uncalibrated model scores and do not represent flood probability or hydrological simulation.
- Community index outputs are calculated only from user-supplied data and remain dependent on its definitions, quality, spatial and temporal alignment, and citations.
