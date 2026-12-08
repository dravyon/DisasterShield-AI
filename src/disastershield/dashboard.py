"""Streamlit pages for the DisasterShield AI research prototype."""
from __future__ import annotations

import calendar
import html
import json
from pathlib import Path
from urllib.parse import urlparse

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

ROOT = Path(__file__).resolve().parents[2]
OBSERVATIONS = ROOT / "data" / "raw" / "daily_rainfall.csv"
METRICS = ROOT / "outputs" / "baseline_metrics.json"
AREA_CONFIG = ROOT / "config" / "study_area.json"
EVENT_COLUMNS = [
    "event_date", "event_name", "district", "latitude", "longitude",
    "source_url", "notes",
]


@st.cache_data(show_spinner=False)
def load_observations() -> pd.DataFrame:
    if not OBSERVATIONS.exists():
        return pd.DataFrame()
    data = pd.read_csv(OBSERVATIONS, parse_dates=["date"])
    data["rain_mm"] = pd.to_numeric(data["rain_mm"], errors="coerce")
    data.loc[data["rain_mm"] < 0, "rain_mm"] = float("nan")
    data = data.dropna(subset=["rain_mm", "date"])
    return data.sort_values(["date", "district"]).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_metrics() -> dict:
    if not METRICS.exists():
        return {}
    try:
        return json.loads(METRICS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


@st.cache_data(show_spinner=False)
def load_area_config() -> dict:
    if not AREA_CONFIG.exists():
        return {}
    try:
        return json.loads(AREA_CONFIG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def apply_theme() -> None:
    st.sidebar.title("DisasterShield AI", icon=":material/rainy:")
    st.sidebar.caption("Chennai rainfall research project")
    st.sidebar.info("Use **Start here** for a simple tour. This prototype studies heavy rainfall; it does not issue flood warnings.")


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.caption(eyebrow)
    st.title(title)
    st.write(subtitle)


def data_notice() -> None:
    st.info("This is a research prototype. Its model studies unusually heavy rainfall; it does not predict observed flooding or provide a warning.", icon=":material/info:")


def sidebar_filters(data: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    if data.empty:
        st.sidebar.warning("Rainfall data file was not found.")
        return data, "All study points"

    districts = sorted(data["district"].dropna().unique().tolist())
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Filter the rainfall data")
    area = st.sidebar.selectbox(
        "Which rainfall point?",
        ["All study points"] + districts,
        key="dashboard_area",
    )
    min_day, max_day = data["date"].min().date(), data["date"].max().date()
    selected = st.sidebar.date_input(
        "Which dates?",
        value=(min_day, max_day),
        min_value=min_day,
        max_value=max_day,
        key="dashboard_dates",
    )
    filtered = data.copy()
    if area != "All study points":
        filtered = filtered[filtered["district"] == area]
    if isinstance(selected, (tuple, list)) and len(selected) == 2:
        start, end = selected
        filtered = filtered[filtered["date"].dt.date.between(start, end)]
    elif selected:
        filtered = filtered[filtered["date"].dt.date == selected]
    st.sidebar.caption(
        "Rainfall source: NASA POWER PRECTOTCORR. "
        "Values are gridded estimates at point requests."
    )
    return filtered, area


def duplicate_series(data: pd.DataFrame) -> list[list[str]]:
    if data.empty:
        return []
    wide = data.pivot_table(
        index="date", columns="district", values="rain_mm", aggfunc="first"
    )
    groups: list[list[str]] = []
    unused = set(wide.columns)
    while unused:
        first = sorted(unused)[0]
        same = [name for name in sorted(unused) if wide[first].equals(wide[name])]
        if len(same) > 1:
            groups.append(same)
        unused.difference_update(same)
    return groups


def latest_threshold() -> float | None:
    metrics = load_metrics()
    value = metrics.get("threshold_mm")
    return float(value) if value is not None else None


def rainfall_line_chart(data: pd.DataFrame, title: str = "Daily rainfall") -> None:
    if data.empty:
        st.info("No observations match the selected filters.")
        return
    chart_data = data.groupby(["date", "district"], as_index=False)["rain_mm"].mean()
    fig = px.line(
        chart_data,
        x="date",
        y="rain_mm",
        color="district",
        labels={"date": "Date", "rain_mm": "Rainfall (mm)", "district": "Point"},
        title=title,
        color_discrete_sequence=["#17847d", "#e99545", "#5677b8", "#bc5364"],
    )
    fig.update_layout(
        height=390,
        margin=dict(l=10, r=10, t=55, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        legend_title_text="",
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#e8eef0", rangemode="tozero")
    st.plotly_chart(fig, width="stretch", alt=f"Daily rainfall history by requested study point: {title}.")


def monthly_chart(data: pd.DataFrame) -> None:
    chart_data = data.copy()
    chart_data["month_start"] = chart_data["date"].dt.to_period("M").dt.to_timestamp()
    monthly = chart_data.groupby(
        ["month_start", "district"], as_index=False
    )["rain_mm"].mean()
    fig = px.line(
        monthly,
        x="month_start",
        y="rain_mm",
        color="district",
        labels={
            "month_start": "Month",
            "rain_mm": "Mean daily rainfall (mm/day)",
            "district": "Point",
        },
        title="Monthly average daily rainfall",
        color_discrete_sequence=["#17847d", "#e99545", "#5677b8", "#bc5364"],
    )
    fig.update_layout(
        height=390,
        margin=dict(l=10, r=10, t=55, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        legend_title_text="",
    )
    fig.update_yaxes(gridcolor="#e8eef0", rangemode="tozero")
    st.plotly_chart(fig, width="stretch", alt="Monthly mean daily rainfall trend by requested study point.")


def seasonal_chart(data: pd.DataFrame) -> None:
    work = data.copy()
    work["month"] = work["date"].dt.month
    season = work.groupby(["month", "district"], as_index=False)["rain_mm"].mean()
    season["month_name"] = season["month"].map(lambda month: calendar.month_abbr[month])
    order = list(calendar.month_abbr[1:])
    fig = px.line(
        season,
        x="month_name",
        y="rain_mm",
        color="district",
        markers=True,
        category_orders={"month_name": order},
        labels={
            "month_name": "Month",
            "rain_mm": "Mean daily rainfall (mm/day)",
            "district": "Point",
        },
        title="Seasonal rainfall pattern",
        color_discrete_sequence=["#17847d", "#e99545", "#5677b8", "#bc5364"],
    )
    fig.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=55, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        legend_title_text="",
    )
    fig.update_yaxes(gridcolor="#e8eef0", rangemode="tozero")
    st.plotly_chart(fig, width="stretch", alt="Average daily rainfall by calendar month, showing the seasonal pattern for each requested point.")


def overview_page() -> None:
    data = load_observations()
    filtered, area = sidebar_filters(data)
    page_header(
        "Start here • rainfall overview",
        "Rainfall overview",
        "See how much rainfall is in the project data, when it was recorded, and what the current model can and cannot tell us.",
    )
    data_notice()
    if data.empty:
        st.error("Rainfall observations are missing. Run the data-acquisition script first.")
        return
    latest_day = data["date"].max()
    latest = data[data["date"] == latest_day]
    unique_series = data.pivot_table(
        index="date", columns="district", values="rain_mm", aggfunc="first"
    ).T.drop_duplicates().shape[0]
    mean_rain = filtered["rain_mm"].mean() if not filtered.empty else float("nan")
    latest_area = latest if area == "All study points" else latest[latest["district"] == area]
    latest_avg = latest_area["rain_mm"].mean() if not latest_area.empty else float("nan")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rainfall records", f"{len(data):,}", help="One daily estimate per requested point.")
    k2.metric("Years included", f"{data['date'].min():%Y} – {latest_day:%Y}")
    k3.metric("Different rainfall patterns", str(unique_series), help="Three requested places currently share an identical series, so the four places do not represent four independent rainfall records.")
    k4.metric(
        "Most recent recorded rainfall",
        f"{latest_avg:.1f} mm" if pd.notna(latest_avg) else "Unavailable",
        help=f"Most recent record date: {latest_day:%d %b %Y}",
    )

    groups = duplicate_series(data)
    if groups:
        repeated = "; ".join(", ".join(group) for group in groups)
        st.warning(
            "Spatial data check: some district point requests have identical daily "
            f"series ({repeated}). Treat them as shared grid-cell observations until "
            "their spatial provenance is resolved."
        )

    left, right = st.columns([1.55, 1])
    with left:
        rainfall_line_chart(filtered, "Rainfall history for the selected view")
    with right:
        st.markdown("#### What the selected data show")
        st.metric(
            "Average daily rainfall in this view",
            f"{mean_rain:.2f} mm/day" if pd.notna(mean_rain) else "Unavailable",
        )
        st.metric("Most recent record", latest_day.strftime("%d %b %Y"))
        threshold = latest_threshold()
        st.caption(
            f"Exploratory extreme-rainfall threshold: {threshold:.2f} mm/day"
            if threshold is not None
            else "No baseline threshold report is available."
        )
        st.caption(
            "The threshold indicates an unusual-rainfall proxy. "
            "It is not a flood probability."
        )
    st.markdown("#### How rainfall changes by month")
    seasonal_chart(filtered)

    st.markdown("#### Where to go next")
    a, b, c = st.columns(3)
    a.info("**Rainfall map**\n\nSee where the requested points are and view one date.")
    b.info("**Check the data**\n\nFind missing days and repeated records.")
    c.info("**How did the models do?**\n\nSee what they caught and missed.")
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download the rainfall rows shown",
        csv,
        file_name="disastershield_rainfall_selection.csv",
        mime="text/csv",
    )


def map_page() -> None:
    data = load_observations()
    filtered, area = sidebar_filters(data)
    page_header(
        "Explore rainfall • location view",
        "Rainfall map",
        "Select a past date to see the requested rainfall points. Each marker is a gridded estimate, not a measurement for the whole district.",
    )
    data_notice()
    if data.empty:
        st.error("Rainfall observations are missing.")
        return

    available_days = sorted(filtered["date"].dt.date.unique()) if not filtered.empty else []
    if not available_days:
        st.info("No data for this date range and area selection.")
        return
    selected_date = st.select_slider(
        "Which past date?",
        options=available_days,
        value=available_days[-1],
        format_func=lambda day: day.strftime("%d %b %Y"),
    )
    day = filtered[filtered["date"].dt.date == selected_date].copy()
    if day.empty:
        st.info("No data for this date and area selection.")
        return

    threshold = latest_threshold()
    center = [day["latitude"].mean(), day["longitude"].mean()]
    map_view = folium.Map(location=center, zoom_start=8, tiles="OpenStreetMap")
    for row in day.itertuples():
        value = float(row.rain_mm)
        color = "#d65a54" if threshold is not None and value >= threshold else "#16867d"
        popup = (
            f"<b>{row.district}</b><br>"
            f"Date: {row.date:%d %b %Y}<br>"
            f"Rainfall: {value:.2f} mm<br>"
            "Point estimate; not a district-wide measurement"
        )
        folium.CircleMarker(
            location=[row.latitude, row.longitude],
            radius=10,
            color=color,
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.76,
            tooltip=f"{row.district}: {value:.2f} mm",
            popup=folium.Popup(popup, max_width=260),
        ).add_to(map_view)
    st_folium(map_view, height=540, use_container_width=True, key="rainfall_map")
    st.caption(
        f"Showing daily point estimates for {selected_date:%d %b %Y}. "
        "A red marker means the reading exceeds the exploratory rainfall threshold; "
        "it does not indicate observed flooding."
    )
    groups = duplicate_series(data)
    if groups:
        st.warning(
            "Some markers represent identical rainfall time series. Their locations "
            "are request coordinates; they do not prove the source has distinct "
            "measurements at each district."
        )
    map_table = day[["district", "date", "rain_mm", "latitude", "longitude"]].sort_values("district").rename(columns={
        "district": "Requested location",
        "date": "Date",
        "rain_mm": "Estimated rainfall (mm/day)",
        "latitude": "Request latitude",
        "longitude": "Request longitude",
    })
    st.dataframe(
        map_table,
        hide_index=True,
        alt="Selected-day rainfall point estimates, dates, and request coordinates.",
    )


def rainfall_page() -> None:
    data = load_observations()
    filtered, area = sidebar_filters(data)
    page_header(
        "Explore rainfall • time view",
        "Rainfall trends",
        "Use these charts to see how rainfall varies by date, month, and year.",
    )
    data_notice()
    if filtered.empty:
        st.info("Choose a date range and area with available observations.")
        return
    rainfall_line_chart(filtered, f"Daily rainfall • {area}")
    seasonal_chart(filtered)
    monthly_chart(filtered)
    st.markdown("#### Summary by point")
    summary = (
        filtered.groupby("district")["rain_mm"]
        .agg(
            observations="count",
            mean_mm="mean",
            median_mm="median",
            p95_mm=lambda values: values.quantile(0.95),
            maximum_mm="max",
        )
        .round(2)
        .reset_index()
    )
    summary = summary.rename(columns={
        "district": "Requested location",
        "observations": "Days recorded",
        "mean_mm": "Average daily rain (mm)",
        "median_mm": "Typical daily rain (mm)",
        "p95_mm": "95th percentile rain (mm)",
        "maximum_mm": "Highest daily rain (mm)",
    })
    st.dataframe(summary, hide_index=True, alt="Days recorded and plain-language rainfall summaries for each requested location.")
    st.caption(
        "Summary statistics describe the downloaded gridded rainfall series. "
        "They do not measure flood depth, flood extent, or community impact."
    )


def priorities_page() -> None:
    data = load_observations()
    filtered, area = sidebar_filters(data)
    page_header("Community tools • data checklist", "What is needed before ranking communities?", "This checklist shows the evidence the project still needs before it can make a defensible community comparison.")
    data_notice()
    st.info(
        "The validated community-priority score is not available yet. "
        "The current project has rainfall observations, but it does not yet have "
        "verified flood labels, population exposure, vulnerability indicators, or "
        "study-area boundary files."
    )
    components = [
        ("Hazard", "Rainfall proxy available", "Extreme-rainfall screening only"),
        ("Flood observations", "Needed", "Event dates or inundation footprints"),
        ("Exposure", "Needed", "Population and critical assets"),
        ("Vulnerability", "Needed", "Sourced community-level indicators"),
        ("Boundaries", "Needed", "Verified district/ward/grid geometry"),
    ]
    for start in range(0, len(components), 2):
        cols = st.columns(2)
        for col, component in zip(cols, components[start : start + 2]):
            name, status, detail = component
            with col.container(border=True):
                col.markdown(f"**{name}**")
                col.subheader(status)
                col.caption(detail)
    st.markdown("#### How a future score would work")
    st.write(
        "A future score would combine a threat score, a people-and-assets score, "
        "and a potential-harm score. The team would set and explain how much each "
        "part counts, then check whether the ranking changes under other reasonable weights."
    )
    st.caption(
        f"Selected view: {area}. {len(filtered):,} rainfall rows are available for "
        "analysis, but no community score is calculated from rainfall alone."
    )


def events_page() -> None:
    data = load_observations()
    sidebar_filters(data)
    page_header(
        "Community tools • flood records",
        "Add flood records",
        "Upload a documented CSV to summarize reported flood events. The project does not include a verified event list yet.",
    )
    st.info("There are no verified flood records bundled with this project. Download the empty template, add documented records with dates and sources, then upload it. No record in the file does not mean a place was flood-free.")
    blank = pd.DataFrame(columns=EVENT_COLUMNS).to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download the empty flood-record template",
        blank,
        file_name="flood_event_inventory_template.csv",
        mime="text/csv",
    )
    upload = st.file_uploader("Choose a flood-record CSV file", type=["csv"])
    if not upload:
        st.info(
            "Expected columns: event_date, event_name, district, latitude, "
            "longitude, source_url, notes."
        )
        return
    try:
        events = pd.read_csv(upload)
        missing = sorted(set(EVENT_COLUMNS) - set(events.columns))
        if missing:
            st.error("Missing required columns: " + ", ".join(missing))
            return
        events["event_date"] = pd.to_datetime(events["event_date"], errors="coerce")
        events["latitude"] = pd.to_numeric(events["latitude"], errors="coerce")
        events["longitude"] = pd.to_numeric(events["longitude"], errors="coerce")
        events["event_name"] = events["event_name"].fillna("").astype(str)
        events["district"] = events["district"].fillna("").astype(str)
        events["source_url"] = events["source_url"].fillna("").astype(str)
        events = events.dropna(subset=["event_date", "latitude", "longitude"])
        events = events[events.latitude.between(-90, 90) & events.longitude.between(-180, 180)]
    except Exception as exc:
        st.error(f"Could not read this CSV: {exc}")
        return
    st.metric("Uploaded event records with date and coordinates", f"{len(events):,}")
    if events.empty:
        st.warning("No rows have valid dates and coordinates.")
        return
    events["event_year"] = events.event_date.dt.year
    k1, k2, k3 = st.columns(3)
    k1.metric("Event records", f"{len(events):,}")
    k2.metric("Distinct event dates", f"{events.event_date.dt.date.nunique():,}")
    k3.metric("Rows with source URLs", f"{events.source_url.str.match(r'^https?://', case=False).sum():,}")
    yearly = events.groupby("event_year", as_index=False).size().rename(columns={"size": "reported_records"})
    district_counts = events.groupby("district", as_index=False).size().rename(columns={"size": "reported_records"})
    st.subheader("Reported records over time")
    st.echarts_chart({"dataset": {"source": yearly}, "tooltip": {"trigger": "axis"}, "xAxis": {"type": "category", "name": "Year"}, "yAxis": {"type": "value", "name": "Uploaded records"}, "series": [{"type": "bar", "encode": {"x": "event_year", "y": "reported_records"}}]}, alt="Counts of uploaded and dated flood event records by year; coverage depends on the submitted inventory.")
    st.dataframe(district_counts, hide_index=True, alt="Number of uploaded flood-event records by reported district.")
    event_map = folium.Map(
        location=[events.latitude.mean(), events.longitude.mean()],
        zoom_start=7,
        tiles="OpenStreetMap",
    )
    for row in events.itertuples():
        safe_name = html.escape(row.event_name)
        safe_district = html.escape(row.district)
        safe_source = html.escape(row.source_url, quote=True)
        parsed_source = urlparse(row.source_url)
        source_link = (
            f"<a href='{safe_source}' target='_blank' rel='noopener noreferrer'>Source record</a>"
            if parsed_source.scheme in {"http", "https"} and parsed_source.netloc
            else "Source URL unavailable or invalid"
        )
        folium.Marker(
            [row.latitude, row.longitude],
            tooltip=f"{row.event_date:%d %b %Y} • {safe_name}",
            popup=folium.Popup(
                f"<b>{safe_name}</b><br>{safe_district}<br>"
                f"{row.event_date:%d %b %Y}<br>"
                f"{source_link}",
                max_width=300,
            ),
            icon=folium.Icon(color="red", icon="tint", prefix="fa"),
        ).add_to(event_map)
    st_folium(event_map, height=480, use_container_width=True, key="event_map")
    st.dataframe(events, hide_index=True, alt="Uploaded source-linked flood event records with date, reported area, coordinates, and notes.")
    st.download_button("Download validated uploaded records", events.drop(columns=["event_year"]).to_csv(index=False).encode("utf-8"), "disastershield_uploaded_events.csv", "text/csv")
    st.caption("Uploaded records are used in this session and are not saved by the app.")


def model_data_page() -> None:
    data = load_observations()
    sidebar_filters(data)
    page_header(
        "Understand the model • sources",
        "Where the data and model come from",
        "This page explains what was measured, how the model was checked, and what is still missing.",
    )
    data_notice()
    metrics = load_metrics()
    if metrics:
        st.markdown("#### First model comparison")
        st.caption("An early research result for unusually heavy rainfall; not a tested flood-warning model.")
        m1, m2, m3 = st.columns(3)
        threshold = metrics.get("threshold_mm")
        m1.metric(
            "Heavy-rain threshold",
            f"{threshold:.2f} mm/day" if threshold is not None else "Unavailable",
        )
        counts = metrics.get("counts", {})
        m2.metric("Test rows", f"{counts.get('test', 0):,}")
        m3.metric("Test extreme-rain days", f"{counts.get('test_positive', 0):,}")
        st.write("**What the model tries to identify:**", "Whether the next day’s rainfall is above the heavy-rain threshold.")
        st.write("**How dates were split:**", "Earlier dates trained the models; a middle period was kept aside; the final dates were used for the reported test results.")
        st.write(
            "**Training dates end before:**",
            metrics.get("train_date_end_exclusive", "Unknown"),
        )
        st.write("**Test dates begin:**", metrics.get("test_date_start", "Unknown"))
        model_table = pd.DataFrame(metrics.get("models", {})).T
        if not model_table.empty:
            visible = [
                name for name in [
                    "accuracy", "precision", "recall", "f1",
                    "average_precision", "roc_auc",
                ] if name in model_table.columns
            ]
            readable_names = {
                "accuracy": "All yes/no answers correct",
                "precision": "When it flags, how often it is right",
                "recall": "Heavy-rain days it catches",
                "f1": "Combined score",
                "average_precision": "Rare-day ranking score",
                "roc_auc": "Overall separation score",
            }
            readable_table = model_table[visible].rename(columns=readable_names).rename_axis("Model").rename(index={"logistic_regression": "Logistic regression", "random_forest": "Random forest"})
            st.dataframe(
                readable_table.style.format("{:.3f}"),
                alt="Plain-language comparison of the exploratory model results on later dates.",
            )
            chart = model_table.reset_index(names="model")
            score_cols = [
                name for name in ["precision", "recall", "average_precision"]
                if name in chart.columns
            ]
            if score_cols:
                fig = px.bar(
                    chart.melt(id_vars="model", value_vars=score_cols),
                    x="model",
                    y="value",
                    color="variable",
                    barmode="group",
                    range_y=[0, 1],
                    title="Initial model metrics",
                    labels={"value": "Score", "variable": "Metric", "model": "Model"},
                )
                fig.update_layout(height=350, margin=dict(l=10, r=10, t=55, b=10))
                st.plotly_chart(fig, width="stretch", alt="Grouped comparison of precision, recall, and average precision for the exploratory baseline models.")
    else:
        st.info("No baseline metrics file is available yet.")

    st.markdown("#### Data sources")
    st.markdown(
        "- **Rainfall:** NASA POWER daily point API, parameter PRECTOTCORR.\n"
        "- **Study points:** representative coordinates listed in config/study_area.json.\n"
        "- **Flood-event inventory:** not yet included; upload documented records in the Event Explorer."
    )
    groups = duplicate_series(data)
    if groups:
        st.warning(
            "Identical rainfall series detected for: "
            + "; ".join(", ".join(group) for group in groups)
            + ". This limits independent district comparison."
        )
    st.markdown("#### Current limitations")
    for limitation in metrics.get("limitations", []):
        st.markdown(f"- {limitation}")
    st.markdown(
        "- Current results use rainfall as a proxy target; observed inundation is not predicted.\n"
        "- The app displays point markers because verified district boundary files are not included.\n"
        "- A community-priority score requires sourced flood, exposure, and vulnerability data."
    )
