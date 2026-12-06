"""Streamlit overview dashboard for the Canada Vigilance analytics tool (US-04, US-08)."""

from pathlib import Path
from src.product_dashboard import render_product_comparison

import streamlit as st

from src.data_loader import load_drugs, load_reactions, load_reports
from src.filters import AGE_LABELS, UNKNOWN, apply_filters
from src.overview import summary_kpis
from src.preprocessing import handle_missing, parse_dates
from src.seriousness import outcome_summary, seriousness_summary
from src.seriousness_chart import build_outcome_chart, build_seriousness_chart
from src.temporal import monthly_report_counts
from src.temporal_chart import build_monthly_report_chart

DATA_DIR = Path("data")

st.set_page_config(page_title="Canada Vigilance – Overview", layout="wide")


@st.cache_data(show_spinner="Loading the Canada Vigilance datasets...")
def load_data(data_dir=DATA_DIR):
    """Load the reports, drugs and reactions tables from the data/ folder (US-01 loader).

    parse_dates() guarantees DATINTRECEIVED is datetime; invalid dates become NaT.
    handle_missing() labels missing text values (e.g. gender) as 'Unknown'.
    """
    reports = handle_missing(parse_dates(load_reports(str(data_dir / "reports.csv"))))
    drugs = load_drugs(str(data_dir / "report_drugs.csv"))
    reactions = load_reactions(str(data_dir / "reactions.csv"))
    return reports, drugs, reactions


def load_data_or_stop():
    """Return the three tables, or show a helpful message and stop the app."""
    try:
        reports, drugs, reactions = load_data()
    except (FileNotFoundError, ValueError) as error:
        st.error(f"The data could not be loaded: {error}")
        st.info(
            "Place reports.csv, report_drugs.csv and reactions.csv in the data/ "
            "folder and restart the app."
        )
        st.stop()

    if reports.empty:
        st.warning("The reports table is empty, so there is nothing to display.")
        st.stop()

    return reports, drugs, reactions


@st.cache_data(show_spinner=False)
def product_options(drugs):
    """Return the sorted list of product names available in the drugs table."""
    return sorted(drugs["DRUGNAME"].dropna().unique())


def reset_filters(full_period):
    """Set every sidebar filter back to its default so the dashboard shows all reports."""
    st.session_state["period"] = full_period
    for key in ["products", "age_groups", "genders", "seriousness"]:
        st.session_state[key] = []


def select_filters(reports, drugs):
    """Show the sidebar filters and return the selected values as a dict."""
    min_date = reports["DATINTRECEIVED"].min().date()
    max_date = reports["DATINTRECEIVED"].max().date()

    st.session_state.setdefault("period", (min_date, max_date))

    st.sidebar.header("Filters")
    period = st.sidebar.date_input(
        "Reporting period (initial receipt date)",
        min_value=min_date,
        max_value=max_date,
        key="period",
    )
    if len(period) != 2:
        st.info("Select both a start date and an end date.")
        st.stop()

    filters = {
        "start": period[0],
        "end": period[1],
        "products": st.sidebar.multiselect(
            "Product", product_options(drugs), key="products",
            placeholder="All products (type to search)",
        ),
        "age_groups": st.sidebar.multiselect(
            "Age group", AGE_LABELS + [UNKNOWN], key="age_groups", placeholder="All age groups"
        ),
        "genders": st.sidebar.multiselect(
            "Recorded gender", sorted(reports["GENDER_ENG"].unique()), key="genders",
            placeholder="All genders",
        ),
        "seriousness": st.sidebar.multiselect(
            "Seriousness", sorted(reports["SERIOUSNESS_ENG"].unique()), key="seriousness",
            placeholder="All seriousness levels",
        ),
    }
    st.sidebar.button("Reset filters", on_click=reset_filters, args=((min_date, max_date),))
    return filters


def render_kpis(kpis):
    """Show the three KPI cards, or an info message when no reports match the filters."""
    if kpis["reports"] == 0:
        st.info("No reports match the selected filters. Try a wider selection or reset the filters.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Distinct reports", f"{kpis['reports']:,}")
    col2.metric("Drug records", f"{kpis['drug_records']:,}")
    col3.metric("Reaction records", f"{kpis['reaction_records']:,}")
    st.caption(
        "Drug and reaction records include every row of the selected reports, "
        "not only the selected product."
    )


def render_monthly_trend(selected, start, end):
    """Show the monthly trend chart from the temporal module (US-03) for the filtered reports."""
    st.subheader("Monthly trend")
    if selected.empty:
        st.info("No monthly trend to show for the selected filters.")
        return

    monthly_counts, _ = monthly_report_counts(
        selected, start_month=start.strftime("%Y-%m"), end_month=end.strftime("%Y-%m")
    )
    st.plotly_chart(build_monthly_report_chart(monthly_counts), width="stretch")


def render_date_quality_notice(reports):
    """Report how many reports have a missing or invalid receipt date.

    Counted on the full reports table, because the period filter cannot place
    these reports in any period, so they are excluded from the KPIs and the chart.
    """
    missing_dates = int(reports["DATINTRECEIVED"].isna().sum())
    if missing_dates:
        st.caption(
            f"{missing_dates:,} reports have a missing or invalid receipt date and are "
            "not included in the KPIs or the monthly trend."
        )


def render_seriousness_and_outcome(selected):
    """Seriousness and outcome charts for the filtered reports (US-06, refs #6)."""
    st.subheader("Seriousness and outcome")
    left, right = st.columns(2)
    left.plotly_chart(build_seriousness_chart(seriousness_summary(selected)), width="stretch")
    right.plotly_chart(build_outcome_chart(outcome_summary(selected)), width="stretch")


def main():
    st.title("Canada Vigilance – Adverse Reaction Overview")
    st.caption(
        "Reports describe *suspected* adverse reactions. Counts show reporting "
        "patterns, not drug causation or incidence."
    )

    reports, drugs, reactions = load_data_or_stop()
    filters = select_filters(reports, drugs)
    selected = apply_filters(reports, drugs, **filters)
    kpis = summary_kpis(selected, drugs, reactions)
    render_kpis(kpis)
    render_monthly_trend(selected, filters["start"], filters["end"])
    render_seriousness_and_outcome(selected)
    render_date_quality_notice(reports)

    st.divider()

    selected_ids = selected["REPORT_ID"].dropna().unique()

    selected_drugs = drugs[
        drugs["REPORT_ID"].isin(selected_ids)
    ]

    selected_reactions = reactions[
        reactions["REPORT_ID"].isin(selected_ids)
    ]

    render_product_comparison(
        selected_drugs, selected_reactions
    )


main()