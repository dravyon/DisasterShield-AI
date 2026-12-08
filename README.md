# DisasterShield AI

A university capstone prototype for flood-focused hazard research and community risk prioritization around Chennai. The bundled site provides a real-data rainfall dashboard, interactive point map, event-inventory uploader, preliminary model results, and a transparent data-readiness view for community priorities.

## What is in this package

- Streamlit website with 12 pages organized into four plain-language groups: Start here, Explore rainfall, Understand the model, and Community tools.
- NASA POWER daily rainfall records for four requested study points, downloaded through 2026-11-28.
- Prepared feature data, exploratory baseline metrics, trained baseline artifact, and rainfall charts.
- Data acquisition, preparation, EDA, and baseline training scripts.
- Data-source notes, phased capstone plan, EDA findings, and a flood-event CSV template.
- Faculty demo guide with a short presentation path, exact baseline metrics, limitations, and likely questions.
- Plain-language website guide and slide-by-slide speaking notes.
- Data quality diagnostics, held-out historical scenario replay, source-backed priority-index workflow, event-inventory analysis, model error review, and exportable evidence briefs.

## Start the website on Windows

Python 3.10 or newer is required. Open PowerShell in this project folder and run:

    python --version
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app.py

Open the local address Streamlit prints, usually http://localhost:8501. Stop the server with Ctrl+C in the terminal. These commands use the project environment directly and do not require PowerShell script activation.

## Rebuild the analysis

The package includes the downloaded raw data and existing results, so the website can open without downloading them again. To refresh the observations and recompute the analysis, run these commands from the project folder:

    $env:PYTHONPATH = "$PWD\src"
    .\.venv\Scripts\python.exe -m disastershield.download_power
    .\.venv\Scripts\python.exe -m disastershield.prepare_data
    .\.venv\Scripts\python.exe -m disastershield.train_baseline
    .\.venv\Scripts\python.exe src\disastershield\eda.py

The download command requires internet access. The NASA POWER API documentation and target assumptions are listed in docs/data_sources.md.

## Research interpretation

The current supervised target is next-day rainfall above the training-period 95th percentile. This is an extreme-rainfall proxy, not a measured flood event, flood depth, or inundation prediction. The initial baseline scores are exploratory and should not be presented as a validated operational warning model.

The rainfall requests for Chennai, Kancheepuram, and Tiruvallur produced identical daily series. The site flags this and displays point markers instead of claiming distinct district-wide measurements. Resolve the spatial data and acquire suitable flood-event observations before making flood-probability claims or community rankings.

The Community Priorities page intentionally shows readiness requirements instead of invented scores. The Priority Scoring Lab calculates relative indices only from user-uploaded scores and citations. The Flood Event Explorer accepts a user-provided CSV in the current session; it does not save uploaded records. Its required columns are documented in docs/flood_event_inventory_template.csv. The Scenario Lab replays the saved baseline on its held-out historical period; score values are uncalibrated sensitivities, not flood probabilities, live forecasts, or hydrological simulations.

## Project layout

- app.py: Streamlit website entry point.
- src/disastershield/dashboard.py: website pages and visual components.
- src/disastershield/download_power.py: NASA POWER acquisition.
- src/disastershield/prepare_data.py: lagged-feature construction.
- src/disastershield/train_baseline.py: chronological exploratory baseline.
- src/disastershield/eda.py: exploratory charts and summaries.
- config/study_area.json: study points and data settings.
- data/raw and data/processed: included source and derived CSVs.
- outputs and models: included charts, preliminary metrics, and model artifact.
- docs: data notes, capstone plan, EDA findings, and input template.
