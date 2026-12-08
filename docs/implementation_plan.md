# Implementation plan (16 weeks)

| Weeks | Phase | Work and decision gate |
|---|---|---|
| 1–2 | Scope, literature, data audit, setup | Fix study boundary/resolution; source inventory; reproducible repo; define outcome and intended user. **Gate:** only claim a measured flood model if a suitable event/inundation label exists. |
| 3–4 | Acquisition and data quality | Retrieve NASA POWER rainfall; acquire official boundaries from TNGIS/NWIC and assess event records from government disaster management/DesInventar/DFO; record licenses, temporal coverage, gaps, and spatial resolution. Build maps and missingness report. |
| 5–6 | Feature engineering and target | Define prediction horizon and operational threshold with literature/domain justification. Align antecedent rainfall, elevation/drainage and exposure inputs only where reliable. Keep event/no-event/unknown distinct. |
| 7–8 | Baselines and validation | Train climatology/persistence and logistic regression; compare Random Forest and (if sample supports) gradient boosting. Temporal holdout plus blocked/leave-district-out test. Tune only on validation. |
| 9–10 | Error analysis and robustness | Report PR-AUC, recall, precision, calibration, confusion matrix and uncertainty; stratify by district/season; test missingness, threshold sensitivity, and alternative time windows. |
| 11–12 | Community prioritization | Build transparent index from hazard, exposure, and vulnerability indicators with sourced weights; conduct sensitivity analysis and consult domain literature. Separate model probability from index score. |
| 13–14 | Prototype | Streamlit + Folium map at supported spatial resolution; display source date, uncertainty, limitations, and ranked areas; avoid unsupported street-level precision. |
| 15 | Reproducibility and review | Freeze data snapshots/metadata, environment, model card, data dictionary, and run instructions; peer review leakage and claims. |
| 16 | Final delivery | Report, poster/presentation, demo, limitations, future work, and clean reproducible rerun. |

## Suggested team split

- Data/GIS: source audit, boundaries, rainfall acquisition, spatial joins, metadata.
- Modeling: target definition, temporal/spatial validation, baselines, error analysis.
- Product/research (shared if two members): literature, risk index, dashboard, documentation and presentation.

## Phase 1 concrete outputs

`config/study_area.json`, downloader, feature preparation, chronological baseline, `requirements.txt`, and this plan. Later deliverables should add source manifests, EDA, spatial validation, risk-index sensitivity analysis, map/dashboard, and model/data cards.
