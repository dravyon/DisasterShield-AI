"""DisasterShield AI research dashboard entry point."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from disastershield.dashboard import (
    overview_page,
    map_page,
    rainfall_page,
    priorities_page,
    events_page,
    model_data_page,
    apply_theme,
)
from disastershield.advanced_pages import (
    project_guide_page,
    data_quality_page,
    scenario_page,
    priority_lab_page,
    model_review_page,
    research_brief_page,
)

st.set_page_config(
    page_title="DisasterShield AI | Rainfall research",
    page_icon=":material/rainy:",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

project_guide = st.Page(project_guide_page, title="Project guide", icon=":material/menu_book:", default=True, help="A plain-language tour of the project, pages, and key terms.")
rainfall_overview = st.Page(overview_page, title="Rainfall overview", icon=":material/home:", help="See the study coverage, main data warning, and rainfall summary.")
rainfall_map = st.Page(map_page, title="Rainfall map", icon=":material/map:", help="See the requested rainfall points on a selected past date.")
rainfall_trends = st.Page(rainfall_page, title="Rainfall trends", icon=":material/rainy:", help="See how daily rainfall changes over time and by month.")
check_data = st.Page(data_quality_page, title="Check the data", icon=":material/fact_check:", help="Check for missing dates, invalid values, duplicate rows, and repeated place records.")
model_results = st.Page(model_review_page, title="How did the models do?", icon=":material/monitoring:", help="Compare what each model caught and missed for the heavy-rain target.")
what_if = st.Page(scenario_page, title="Try a what-if", icon=":material/science:", help="Change recent-rain inputs on a past date and see the exploratory model-score change.")
methods = st.Page(model_data_page, title="Data and methods", icon=":material/troubleshoot:", help="Read the data sources, target definition, evaluation split, and limitations.")
community_data = st.Page(priorities_page, title="Community data needed", icon=":material/groups:", help="See which verified information is needed before comparing community risk.")
community_score = st.Page(priority_lab_page, title="Try a community score", icon=":material/leaderboard:", help="Calculate a relative score from your own cited hazard, exposure, and vulnerability data.")
flood_records = st.Page(events_page, title="Add flood records", icon=":material/flood:", help="Upload dated, sourced flood-event records for an exploratory summary.")
create_report = st.Page(research_brief_page, title="Create a report", icon=":material/description:", help="Download a plain rainfall summary and the data rows behind it.")

# The guide uses these exact Page objects so its links go to the registered pages.
st.session_state["disastershield_guide_pages"] = {
    "Rainfall overview": rainfall_overview,
    "Rainfall map": rainfall_map,
    "Rainfall trends": rainfall_trends,
    "Check the data": check_data,
    "How did the models do?": model_results,
    "Try a what-if": what_if,
    "Data and methods": methods,
    "Community data needed": community_data,
    "Try a community score": community_score,
    "Add flood records": flood_records,
    "Create a report": create_report,
}

navigation = st.navigation(
    {
        "Start here": [project_guide, rainfall_overview],
        "Explore rainfall": [rainfall_map, rainfall_trends, check_data],
        "Understand the model": [model_results, what_if, methods],
        "Community tools": [community_data, community_score, flood_records, create_report],
    },
    position="sidebar",
)
navigation.run()
