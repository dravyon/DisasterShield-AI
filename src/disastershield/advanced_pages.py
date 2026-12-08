"""Advanced, evidence-first research workspaces for DisasterShield AI."""
from __future__ import annotations

import html
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "daily_rainfall.csv"
FEATURES = ROOT / "data" / "processed" / "daily_features.csv"
MODEL = ROOT / "models" / "baseline.joblib"
METRICS = ROOT / "outputs" / "baseline_metrics.json"
PRIORITY_COLUMNS = [
    "district", "hazard_score", "exposure_score", "vulnerability_score",
    "source_hazard", "source_exposure", "source_vulnerability",
]


@st.cache_data(show_spinner=False)
def _raw_data() -> pd.DataFrame:
    if not RAW.exists():
        return pd.DataFrame()
    frame = pd.read_csv(RAW)
    frame["date"] = pd.to_datetime(frame.get("date"), errors="coerce")
    frame["rain_mm"] = pd.to_numeric(frame.get("rain_mm"), errors="coerce")
    return frame


@st.cache_data(show_spinner=False)
def _feature_data() -> pd.DataFrame:
    if not FEATURES.exists():
        return pd.DataFrame()
    return pd.read_csv(FEATURES, parse_dates=["date"])


@st.cache_resource(show_spinner=False)
def _baseline() -> dict:
    return joblib.load(MODEL) if MODEL.exists() else {}


def _read_metrics() -> dict:
    try:
        return json.loads(METRICS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _header(kicker: str, title: str, summary: str) -> None:
    st.caption(kicker)
    st.title(title)
    st.write(summary)


def project_guide_page() -> None:
    """Explain the project and offer a plain-language route through the app."""
    st.title("Welcome to DisasterShield AI", icon=":material/waving_hand:")
    st.write("This is a university research prototype for studying rainfall around Chennai. Start here if you are new to the project.")
    st.warning("The current model looks for unusually heavy rain the next day. It does not predict where flooding will happen or issue warnings.", title="What this project can tell you")

    st.subheader("Start the tour — these buttons open the pages")
    guide_pages = st.session_state.get("disastershield_guide_pages", {})
    tour = [
        ("1. See the study", "See the study coverage, summary, and main warning.", "Rainfall overview"),
        ("2. Explore the rain", "View the requested points or inspect rainfall patterns over time.", "Rainfall map", "Rainfall trends"),
        ("3. Check the evidence", "Inspect missing dates, invalid values, and repeated rainfall series.", "Check the data"),
        ("4. Understand the model", "Compare model results, or replay a what-if using past data only.", "How did the models do?", "Try a what-if"),
        ("5. See community data needs", "Review what evidence is needed before making real flood-risk comparisons.", "Community data needed", "Add flood records"),
        ("6. Make a report", "Download a rainfall summary for a date range.", "Create a report"),
    ]
    for item in tour:
        heading, description, *page_titles = item
        with st.container(border=True):
            st.subheader(heading)
            st.write(description)
            columns = st.columns(len(page_titles))
            for column, page_title in zip(columns, page_titles):
                page = guide_pages.get(page_title)
                if page is not None:
                    column.page_link(page, label=f"Open {page_title}", icon=":material/arrow_forward:")

    st.subheader("Three words you will see")
    definitions = pd.DataFrame([
        {"word": "Rainfall estimate", "plain meaning": "A gridded satellite/model-based amount of rain, not a local rain-gauge reading."},
        {"word": "Model score", "plain meaning": "How strongly the saved model ranks a record as an extreme-rainfall case. It is not a calibrated flood probability."},
        {"word": "Priority index", "plain meaning": "A weighted score calculated only from community values and sources supplied by the user."},
    ])
    st.dataframe(definitions, hide_index=True, alt="Plain-language definitions of rainfall estimate, model score, and priority index")

    with st.expander("What goes on each presentation slide?"):
        slide_guide = pd.DataFrame([
            {"slide": "1. Project question", "show": "What the project studies around Chennai.", "say": "This version looks for unusually heavy rain the next day; it does not predict floods."},
            {"slide": "2. Data", "show": "NASA POWER rainfall dates, four requested points, and the repeated-series warning.", "say": "These are gridded rainfall estimates, and three requested places currently share the same series."},
            {"slide": "3. Model setup", "show": "Past-rain features, the 17.19 mm/day target threshold, and dates split in time order.", "say": "The models learn from earlier dates and are checked on later dates."},
            {"slide": "4. Results", "show": "Precision and recall for logistic regression and random forest.", "say": "One model catches more heavy-rain days but raises more false alarms; the other misses many."},
            {"slide": "5. Website", "show": "Rainfall overview, data checks, model results, and report download.", "say": "The website lets people inspect the evidence and understand the model’s limits."},
            {"slide": "6. Limits and next steps", "show": "Flood labels, better spatial data, and community evidence still needed.", "say": "Those data are needed before this can become a tested flood-risk tool."},
        ])
        st.dataframe(slide_guide, hide_index=True, alt="Six presentation slides, what to show, and a plain-language sentence to say for each")
        st.caption("The project’s docs folder has the longer slide guide and faculty question answers.")


def data_quality_page() -> None:
    """Profile source rows, temporal coverage, validity, and repeated series."""
    _header("Explore rainfall", "Check the data", "This page checks whether dates or values are missing, whether rows repeat, and whether locations appear to share the same rainfall record.")
    raw = _raw_data()
    if raw.empty:
        st.error("The raw rainfall file is missing or empty.")
        return
    required = {"date", "district", "rain_mm"}
    if not required.issubset(raw.columns):
        st.error("The raw file is missing required columns: date, district, rain_mm.")
        return

    clean = raw.dropna(subset=["date", "district", "rain_mm"])
    clean = clean[clean.rain_mm >= 0]
    duplicates = int(raw.duplicated(["district", "date"]).sum())
    invalid_negative = int((raw["rain_mm"] < 0).sum())
    missing_values = int(raw[["date", "district", "rain_mm"]].isna().sum().sum())
    stats = []
    for district, group in raw.groupby("district", dropna=True):
        valid = group.dropna(subset=["date", "rain_mm"])
        if valid.empty:
            continue
        expected = (valid.date.max() - valid.date.min()).days + 1
        observed_dates = valid.date.dt.normalize().nunique()
        stats.append({
            "district": district,
            "rows": len(group),
            "unique_days": observed_dates,
            "expected_days": expected,
            "missing_days": max(expected - observed_dates, 0),
            "valid_rainfall_pct": round(100 * valid.rain_mm.ge(0).mean(), 2),
            "median_mm": round(valid.rain_mm.median(), 2),
            "p95_mm": round(valid.rain_mm.quantile(.95), 2),
            "maximum_mm": round(valid.rain_mm.max(), 2),
        })
    coverage = pd.DataFrame(stats)
    a, b, c, d = st.columns(4)
    a.metric("Rainfall rows", f"{len(raw):,}", help="One row is one requested point on one date.")
    b.metric("Negative readings", f"{invalid_negative:,}", help="Rainfall cannot be negative; these rows should be reviewed.")
    c.metric("Blank date, place, or value", f"{missing_values:,}")
    d.metric("Repeated place-date rows", f"{duplicates:,}")
    st.subheader("How complete is each location’s record?")
    readable_coverage = coverage.rename(columns={
        "district": "Requested location",
        "rows": "Rows in file",
        "unique_days": "Different dates",
        "expected_days": "Dates in full range",
        "missing_days": "Dates missing",
        "valid_rainfall_pct": "Non-negative values (%)",
        "median_mm": "Typical daily rain (mm)",
        "p95_mm": "High-rain level (mm)",
        "maximum_mm": "Highest daily rain (mm)",
    })
    st.dataframe(readable_coverage, hide_index=True, alt="Daily data completeness, missing dates, and rainfall amounts by requested location")
    if not coverage.empty:
        st.caption(
            "Missing-day counts use the full first-to-last calendar span per point. "
            "They do not identify why a source date is absent."
        )
    wide = clean.pivot_table(index="date", columns="district", values="rain_mm", aggfunc="first").sort_index()
    same_groups = []
    left = set(wide.columns)
    while left:
        name = sorted(left)[0]
        same = [other for other in sorted(left) if wide[name].equals(wide[other])]
        if len(same) > 1:
            same_groups.append(same)
        left.difference_update(same)
    if same_groups:
        st.warning("Identical full rainfall series detected: " + "; ".join(", ".join(g) for g in same_groups) + ". Treat these requests as repeated grid-cell series until spatial provenance is clarified.", title="Spatial resolution limitation")
    st.subheader("Rainfall over the years")
    st.write("This chart shows each year’s average daily rainfall. It helps spot broad changes; it does not show flood damage or water depth.")
    chart = clean.assign(year=clean.date.dt.year).groupby(["year", "district"], as_index=False).rain_mm.mean().rename(columns={"rain_mm": "mean_daily_mm"})
    if not chart.empty:
        source = chart.pivot(index="year", columns="district", values="mean_daily_mm").reset_index()
        st.echarts_chart({"dataset": {"source": source}, "tooltip": {"trigger": "axis"}, "legend": {}, "xAxis": {"type": "category", "name": "Year"}, "yAxis": {"type": "value", "name": "Mean mm/day"}, "series": [{"name": district, "type": "line", "showSymbol": False, "encode": {"x": "year", "y": district}} for district in source.columns if district != "year"]}, alt="Annual mean rainfall stays close for three point requests and should be interpreted with the repeated-series warning.")
    st.download_button("Download this data check", coverage.to_csv(index=False).encode("utf-8"), "disastershield_data_quality.csv", "text/csv")


def scenario_page() -> None:
    """Replay a saved model on held-out dates with a transparent rainfall perturbation."""
    _header("Try a what-if", "Change the recent-rain setting", "Pick a past date, then see how the model’s extreme-rain score changes when its recent-rain inputs are scaled.")
    st.warning("This is a classroom experiment on past data. It is not a weather forecast, flood probability, or warning.", title="Not a live prediction")
    frame, bundle = _feature_data(), _baseline()
    if frame.empty or not bundle:
        st.info("The prepared feature table or saved model is missing. Rebuild the baseline before using this lab.")
        return
    metrics = _read_metrics()
    start = pd.to_datetime(metrics.get("test_date_start"), errors="coerce")
    if pd.isna(start):
        st.info("A recorded held-out test start date is needed to limit this replay to the reserved test window.")
        return
    held = frame[frame.date >= start].copy()
    districts = sorted(held.district.dropna().unique())
    if held.empty or not districts:
        st.info("There are no prepared rows in the documented held-out period.")
        return
    with st.form("scenario_replay_form"):
        district = st.selectbox("Which rainfall point?", districts)
        rows = held[held.district == district].sort_values("date")
        options = rows.date.dt.strftime("%Y-%m-%d").tolist()
        chosen = st.select_slider("Which past date?", options=options, value=options[-1])
        model_name = st.selectbox("Which saved model?", sorted(bundle["models"]), format_func=lambda name: name.replace("_", " ").title())
        multiplier = st.slider("How much should recent-rain inputs change?", 0.5, 2.0, 1.0, 0.1, help="For example, 1.5 means increase recent-rain inputs by 50%. This does not simulate drainage, rivers, tides, or flooding.")
        submit = st.form_submit_button("Run the past-data comparison", type="primary")
    if not submit:
        st.caption("Choose a place, date, model, and rain change, then press the button to see the comparison.")
        return
    selected = rows.loc[rows.date.dt.strftime("%Y-%m-%d") == chosen].iloc[0]
    features = list(bundle["features"])
    baseline_input = pd.DataFrame([{column: selected[column] for column in features}])
    scenario_input = baseline_input.copy()
    rainfall_features = [column for column in features if column.startswith("rain_lag_") or column.startswith("rain_prev_")]
    scenario_input[rainfall_features] = scenario_input[rainfall_features] * multiplier
    model = bundle["models"][model_name]
    baseline_score = float(model.predict_proba(baseline_input)[0, 1])
    scenario_score = float(model.predict_proba(scenario_input)[0, 1])
    threshold = float(bundle["threshold_mm"])
    next_rain = float(selected["target_rain_mm"])
    k1, k2, k3 = st.columns(3)
    k1.metric("Score using the recorded inputs", f"{baseline_score:.1%}", help="A model ranking score, not a flood chance.")
    k2.metric("Score after the what-if change", f"{scenario_score:.1%}", f"{scenario_score-baseline_score:+.1%}", help="Difference from the original model score.")
    k3.metric("Rain recorded the next day", f"{next_rain:.2f} mm", help="Historical result for this past date, not today’s weather.")
    st.write(f"**Historical feature date:** {selected.date:%d %b %Y} · **Rainfall scenario:** {multiplier:.1f}× recent history · **Exploratory threshold:** {threshold:.2f} mm/day")
    st.caption("A higher score means the model ranked the case as more like an extreme-rain day. The score is not a verified chance of flooding. This simple what-if changes rainfall inputs only.")
    compare = pd.DataFrame({"scenario": ["Observed feature row", f"Rainfall history × {multiplier:.1f}"], "model_score": [baseline_score, scenario_score]})
    st.echarts_chart({"dataset": {"source": compare}, "tooltip": {"trigger": "axis"}, "xAxis": {"type": "category"}, "yAxis": {"type": "value", "min": 0, "max": 1, "name": "Model score (0–1)"}, "series": [{"type": "bar", "encode": {"x": "scenario", "y": "model_score"}, "label": {"show": True, "position": "top", "formatter": "{c}"}}]}, alt="Comparison of the uncalibrated baseline and rainfall-scaled scenario model scores.")


def priority_lab_page() -> None:
    """Calculate a transparent, source-backed weighted index from user data."""
    _header("Community tools", "Try a community score", "This tool combines the numbers you provide into a transparent comparison. No community numbers are included with the project.")
    st.warning("Only upload real, sourced values. This creates a relative research index, not an official flood-risk ranking.", title="No real community scores are included")
    st.write("**Hazard** describes the threat. **Exposure** describes people and assets that may be affected. **Vulnerability** describes how strongly they may be harmed. Each score needs a clear 0–100 definition and a source.")
    template = pd.DataFrame([
        {"district": district, "hazard_score": np.nan, "exposure_score": np.nan, "vulnerability_score": np.nan, "source_hazard": "", "source_exposure": "", "source_vulnerability": ""}
        for district in ["Chennai", "Chengalpattu", "Kancheepuram", "Tiruvallur"]
    ])
    st.download_button("Download scoring input template", template.to_csv(index=False).encode("utf-8"), "community_priority_input_template.csv", "text/csv")
    uploaded = st.file_uploader("Upload your completed scoring file", type=["csv"], key="priority_upload")
    if uploaded is None:
        st.info("First download the empty template. Add one row per area, enter scores from 0 to 100, cite the source for each score, then upload the completed file.")
        with st.expander("What each template column means"):
            definitions = pd.DataFrame([
                {"column": "district", "meaning": "Name of the area or community being compared."},
                {"column": "hazard_score", "meaning": "Your sourced 0–100 measure of the physical threat."},
                {"column": "exposure_score", "meaning": "Your sourced 0–100 measure of people and assets that may be affected."},
                {"column": "vulnerability_score", "meaning": "Your sourced 0–100 measure of how strongly people or assets may be harmed."},
                {"column": "source_hazard / source_exposure / source_vulnerability", "meaning": "Where each value came from, such as a report, dataset, or URL."},
            ])
            st.dataframe(definitions, hide_index=True, alt="Meanings of the community-score template columns")
        return
    try:
        values = pd.read_csv(uploaded)
    except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not read the uploaded table: {exc}")
        return
    missing = sorted(set(PRIORITY_COLUMNS) - set(values.columns))
    if missing:
        st.error("Missing required columns: " + ", ".join(missing))
        return
    if values.empty:
        st.error("The uploaded file has no data rows.")
        return
    values["district"] = values["district"].fillna("").astype(str).str.strip()
    if values["district"].eq("").any():
        st.error("Every row needs a non-empty district or study-unit name.")
        return
    scores = ["hazard_score", "exposure_score", "vulnerability_score"]
    for column in scores:
        values[column] = pd.to_numeric(values[column], errors="coerce")
    invalid = values[scores].isna().any(axis=1) | ~values[scores].apply(lambda col: col.between(0, 100)).all(axis=1)
    empty_source = values[["source_hazard", "source_exposure", "source_vulnerability"]].fillna("").astype(str).apply(lambda col: col.str.strip().eq("")).any(axis=1)
    dup = values["district"].duplicated(keep=False)
    if invalid.any():
        st.error(f"{int(invalid.sum())} row(s) have missing or out-of-range component scores. All values must be 0–100.")
        return
    if empty_source.any():
        st.error(f"{int(empty_source.sum())} row(s) are missing at least one component source citation.")
        return
    if dup.any():
        st.error("Each study unit must be unique. Resolve duplicate district or community names before calculating.")
        return
    st.subheader("Choose how much each part counts")
    c1, c2, c3 = st.columns(3)
    wh = c1.slider("Threat weight (%)", 0, 100, 40, 5)
    we = c2.slider("People and assets weight (%)", 0, 100, 30, 5)
    wv = c3.slider("Potential harm weight (%)", 0, 100, 30, 5)
    total = wh + we + wv
    if total == 0:
        st.error("Set at least one component weight above zero.")
        return
    values["priority_index_0_100"] = (values.hazard_score * wh + values.exposure_score * we + values.vulnerability_score * wv) / total
    values["rank"] = values.priority_index_0_100.rank(method="min", ascending=False).astype(int)
    values = values.sort_values(["rank", "district"])
    st.caption(f"Weights are normalized by their sum ({total}%). Ranking is relative to this uploaded table and changes if scores, units, or weights change.")
    st.dataframe(values, hide_index=True, alt="Uploaded community indicator scores, cited inputs, weighted priority index, and relative rank")
    st.download_button("Download calculated index and ranks", values.to_csv(index=False).encode("utf-8"), "community_priority_results.csv", "text/csv")
    st.subheader("Weight sensitivity")
    presets = [("Hazard-led", 60, 20, 20), ("Balanced", 34, 33, 33), ("Exposure and vulnerability-led", 20, 40, 40)]
    sensitivity = []
    for name, x, y, z in presets:
        s = (values.hazard_score * x + values.exposure_score * y + values.vulnerability_score * z) / 100
        ranks = s.rank(method="min", ascending=False).astype(int)
        for district, score, rank in zip(values.district, s, ranks):
            sensitivity.append({"weight_scenario": name, "district": district, "index": round(float(score), 2), "rank": int(rank)})
    st.dataframe(pd.DataFrame(sensitivity), hide_index=True, alt="Priority ranks under hazard-led, balanced, and exposure-and-vulnerability-led weighting scenarios")
    st.caption("This is a decision-support index built from user-provided inputs, not a probability model. Validate definitions, spatial units, date alignment, missingness, and community review before interpreting rankings.")


def model_review_page() -> None:
    """Show baseline metric tradeoffs and confusion matrices transparently."""
    _header("Understand the model", "How did the models do?", "Compare two models on later dates and see what each one caught or missed.")
    st.warning("The models were checked against unusually heavy rain, not recorded floods. These numbers do not tell us how well the models warn about flooding.", title="What was actually measured")
    metrics = _read_metrics()
    models = metrics.get("models", {})
    if not models:
        st.info("No baseline evaluation report is available yet.")
        return
    records = []
    for name, result in models.items():
        row = {"model": name}
        row.update({key: result.get(key) for key in ["precision", "recall", "f1", "average_precision", "roc_auc", "accuracy"]})
        records.append(row)
    table = pd.DataFrame(records)
    table["model"] = table.model.replace({"logistic_regression": "Logistic regression", "random_forest": "Random forest"})
    display = table.rename(columns={
        "precision": "Precision: how often a flag was right",
        "recall": "Recall: heavy-rain days caught",
        "f1": "Combined score (F1)",
        "average_precision": "Average precision",
        "roc_auc": "Overall separation (ROC-AUC)",
        "accuracy": "All yes/no answers correct",
    })
    st.dataframe(display, hide_index=True, alt="Plain-language comparison of the two models on later dates for the unusually heavy-rain target")
    metric_names = {"precision": "When the model flags heavy rain, how often is it right? (precision)", "recall": "How many heavy-rain days does it catch? (recall)", "f1": "A combined precision and recall score (F1)", "average_precision": "How well it ranks rare heavy-rain days (average precision)", "roc_auc": "How well it separates the two groups overall (ROC-AUC)", "accuracy": "How often its yes/no answer is correct (accuracy)"}
    metric_label = st.selectbox("Which result should we explain?", list(metric_names.values()))
    metric = next(key for key, label in metric_names.items() if label == metric_label)
    chart = table[["model", metric]].dropna()
    if not chart.empty:
        st.echarts_chart({"dataset": {"source": chart}, "tooltip": {"trigger": "axis"}, "xAxis": {"type": "category"}, "yAxis": {"type": "value", "min": 0, "max": 1}, "series": [{"type": "bar", "encode": {"x": "model", "y": metric}, "label": {"show": True, "position": "top", "formatter": "{c}"}}]}, alt=f"Comparison of model {metric} scores on the held-out extreme-rainfall test period.")
    st.subheader("How many target days did each model catch or miss?")
    for name, result in models.items():
        matrix = result.get("confusion_matrix_labels_0_1")
        if not matrix or len(matrix) != 2:
            continue
        tn, fp = matrix[0]
        fn, tp = matrix[1]
        with st.container(border=True):
            st.markdown(f"**{name.replace('_', ' ').title()}**")
            cols = st.columns(4)
            for col, label, value in zip(cols, ["True negatives", "False positives", "Missed extreme-rain days", "Detected extreme-rain days"], [tn, fp, fn, tp]):
                col.metric(label, f"{value:,}")
    st.caption("Precision/recall tradeoffs depend on target prevalence and threshold. The saved model artifact uses the default classifier threshold; these figures should not be interpreted as operational warning quality.")


def research_brief_page() -> None:
    """Export a concise evidence brief from the included rainfall data and metrics."""
    _header("Community tools", "Create a rainfall report", "Choose a place and date range to download a short summary and the matching data rows.")
    data = _raw_data()
    if data.empty:
        st.error("The rainfall observations are unavailable.")
        return
    data = data.dropna(subset=["date", "district", "rain_mm"])
    districts = ["All requested points"] + sorted(data.district.unique().tolist())
    with st.form("brief_builder"):
        district = st.selectbox("Which rainfall point?", districts)
        min_date, max_date = data.date.min().date(), data.date.max().date()
        dates = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
        submitted = st.form_submit_button("Create the report", type="primary")
    if not submitted:
        st.caption("The report explains the selected rainfall statistics and their limits. The CSV contains the rows behind the summary.")
        return
    start, end = (dates if isinstance(dates, (tuple, list)) and len(dates) == 2 else (dates, dates))
    selection = data[data.date.dt.date.between(start, end)]
    if district != "All requested points":
        selection = selection[selection.district == district]
    if selection.empty:
        st.info("No observations match these choices.")
        return
    summary = selection.groupby("district").rain_mm.agg(observations="count", mean_mm="mean", median_mm="median", p95_mm=lambda x: x.quantile(.95), max_mm="max").round(2).reset_index()
    metrics = _read_metrics()
    st.metric("Selected observations", f"{len(selection):,}")
    readable_summary = summary.rename(columns={
        "district": "Requested location",
        "observations": "Days recorded",
        "mean_mm": "Average daily rain (mm)",
        "median_mm": "Typical daily rain (mm)",
        "p95_mm": "High-rain level (mm)",
        "max_mm": "Highest daily rain (mm)",
    })
    st.dataframe(readable_summary, hide_index=True, alt="Rainfall summary for each requested location in the selected period")
    safe_table = readable_summary.to_html(index=False, escape=True, border=0)
    note = "Identical rainfall series were recorded for Chennai, Kancheepuram, and Tiruvallur in the included download; spatial independence is unresolved." if {"Chennai", "Kancheepuram", "Tiruvallur"}.issubset(set(selection.district.unique())) else "Point requests are gridded rainfall estimates and should not be interpreted as district-wide gauge observations."
    report_html = f"""<!doctype html><html lang='en'><meta charset='utf-8'><title>DisasterShield AI evidence brief</title><body style='font-family:Arial,sans-serif;max-width:900px;margin:40px auto;line-height:1.55;color:#183042'><h1>DisasterShield AI · Evidence brief</h1><p><b>Study selection:</b> {html.escape(district)}<br><b>Period:</b> {start} to {end}<br><b>Rows:</b> {len(selection):,}</p><h2>Rainfall summary (mm/day)</h2>{safe_table}<h2>Data source</h2><p>NASA POWER daily point API, precipitation parameter PRECTOTCORR. Source details: https://power.larc.nasa.gov/docs/services/api/temporal/daily/</p><h2>Interpretation and limitations</h2><p>{html.escape(note)} Rainfall metrics do not represent observed inundation, flood depth, exposure, or vulnerability. Model results target next-day extreme rainfall and are exploratory.</p><p><b>Model threshold:</b> {html.escape(str(metrics.get('threshold_mm', 'not available')))} mm/day. This is a rainfall proxy threshold, not a flood threshold.</p><p>Generated from the DisasterShield AI capstone research prototype. Review the full methodology and source files before citing.</p></body></html>"""
    st.download_button("Download evidence brief (HTML)", report_html.encode("utf-8"), "disastershield_evidence_brief.html", "text/html")
    st.download_button("Download selected observations (CSV)", selection.to_csv(index=False).encode("utf-8"), "disastershield_selected_observations.csv", "text/csv")
