# Faculty demo guide

For an easier explanation of every page, button, technical word, and slide, see `plain_language_guide.md` in this folder.

## Project title

**DisasterShield AI: An evidence-first rainfall hazard research and community-priority prototype for Chennai and nearby districts**

## One-sentence summary

This capstone builds a reproducible rainfall-analysis workflow and interactive research dashboard, then evaluates whether recent rainfall features can identify unusually wet days on a later time period; it does not claim to predict observed flooding.

## Suggested 5-minute presentation

### Slide 1 — Problem and research question

Urban flooding is a serious concern for Chennai and surrounding districts. The project investigates whether historical daily rainfall patterns can support screening for next-day extreme-rainfall conditions, and designs a transparent dashboard that could later combine validated flood, exposure, and vulnerability data.

**Research question:** How well can recent gridded rainfall and seasonal information identify next-day rainfall above a training-period extreme threshold at four requested study points?

### Slide 2 — Data and study scope

- NASA POWER daily corrected precipitation (`PRECTOTCORR`) point requests.
- Four requested study points: Chennai, Chengalpattu, Kancheepuram, and Tiruvallur.
- Included record: 1 January 2001 through 28 November 2026; 37,852 raw rows.
- Data are gridded estimates requested at representative coordinates, not a network of local rain gauges.
- The project does not currently include an independently verified flood-event label, inundation map, ward boundary, exposure layer, or vulnerability dataset.

### Slide 3 — Preparation and evaluation design

- Prepared lagged rainfall features for 1, 2, 3, 7, and 14 days and antecedent 3-, 7-, and 14-day totals.
- Added cyclical month features to represent seasonality.
- Defined the exploratory label as next-day rainfall greater than the training-period 95th percentile, which is 17.19 mm/day in the bundled baseline.
- Split unique dates chronologically: 70% training, 15% reserved validation, and 15% final test. The reserved validation dates were not used for fitting this initial baseline.
- Compared logistic regression with a random forest.

### Slide 4 — Initial results and interpretation

The final test period contains 5,672 rows, including 259 extreme-rainfall target days (about 4.6% of rows).

| Model | Precision | Recall | Average precision | ROC-AUC |
|---|---:|---:|---:|---:|
| Logistic regression | 0.111 | 0.799 | 0.163 | 0.812 |
| Random forest | 0.264 | 0.124 | 0.165 | 0.814 |

The logistic model catches more of the extreme-rainfall proxy days but has many false positives. The random forest is more precise at its default threshold but misses most proxy events. Average precision is above the test positive rate, but these exploratory results do not establish reliable flood prediction or operational warning performance.

### Slide 5 — Live website demonstration

Recommended order:

1. **Rainfall overview:** show date coverage and the warning that three requested points share identical rainfall records.
2. **Rainfall trends:** show how daily and monthly rain varies.
3. **Check the data:** show missing-day and duplicate checks and the repeated-location finding.
4. **Try a what-if:** explain that this changes model inputs for a past date; it is not a live prediction.
5. **How did the models do?:** compare the heavy-rain days each model catches or misses.
6. **Try a community score:** show the blank input template and explain that cited values are required; none are made up or bundled.
7. **Create a report:** show the selected rainfall summary and CSV export.

If time is short, demonstrate Rainfall overview, Check the data, How did the models do?, and Create a report.

The map uses public OpenStreetMap tiles, so an internet connection is needed for the basemap during a live demo. If internet is unavailable, explain the point table and keep the map's spatial limitations visible.

### Slide 6 — Limitations and next research phase

- Resolve why Chennai, Kancheepuram, and Tiruvallur requests return identical daily series before spatial comparisons.
- Acquire documented flood-event or inundation labels with defensible dates and spatial resolution.
- Add verified boundaries and sourced exposure and vulnerability indicators.
- Re-evaluate with leakage-safe temporal holdout and a spatially blocked or leave-area-out test; report calibration and uncertainty if the labels support them.
- Conduct stakeholder review before treating any index or map as a community decision tool.

## Short opening script

> Good morning. My project is DisasterShield AI, a research prototype for rainfall hazard analysis around Chennai. The current version uses daily NASA POWER rainfall estimates at four requested study points. I built a reproducible feature-preparation and chronological model workflow, and an interactive website for exploring the records, checking data quality, reviewing model errors, and exporting an evidence brief. The current target is next-day extreme rainfall, not observed flooding. I will show the results and the data limitations that must be addressed before this could support real flood-risk prioritization.

## Questions faculty may ask

**Does it predict floods?**  
Not in this version. It classifies a next-day extreme-rainfall proxy. Verified flood labels and hydrological or inundation information are not included.

**Why is validation important?**  
Randomly mixing dates could let nearby observations from the same seasonal or weather episode appear in both training and test sets. A chronological split better reflects evaluation on later dates. Spatial generalization still needs a separate blocked evaluation.

**Why report precision and recall?**  
Only about 4.6% of final-test rows are positive. Accuracy alone can hide missed rare events, so precision, recall, and average precision make the tradeoffs more visible.

**Why are three district series identical?**  
The NASA POWER requests are gridded point estimates, and these requests returned identical daily records. The project flags this rather than claiming four independent district rainfall records; the source grid and coordinate provenance should be investigated.

**How is the community ranking produced?**  
No ranking is bundled. The scoring lab accepts user-supplied hazard, exposure, and vulnerability scores with a citation for each. It calculates a weighted index and tests alternative weights, but the result remains dependent on the supplied data and definitions.

**What would make the next version stronger?**  
Documented flood-event labels, verified local boundaries, exposure and vulnerability indicators, spatial holdout evaluation, probability calibration, uncertainty analysis, and review with intended users.

## Team division for 2–3 members

- **Member 1 — Data and GIS:** source audit, rainfall checks, spatial resolution, boundaries, and map provenance.
- **Member 2 — Modeling:** target rationale, baseline comparison, temporal/spatial validation, and error analysis.
- **Member 3 or shared role — Research/product:** literature review, community indicator sources, dashboard, report, and presentation.

All members should be able to explain the target definition, split design, main result tradeoffs, and data limitations.
