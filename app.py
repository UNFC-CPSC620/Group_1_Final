"""Streamlit overview dashboard for the Canada Vigilance analytics tool (US-04, refs #4, #20)."""

from pathlib import Path
from src.product_dashboard import render_product_comparison

import streamlit as st

from src.data_loader import load_drugs, load_reactions, load_reports
from src.overview import filter_reports_by_period, summary_kpis
from src.preprocessing import parse_dates
from src.temporal import monthly_report_counts
from src.temporal_chart import build_monthly_report_chart

DATA_DIR = Path("data")

st.set_page_config(page_title="Canada Vigilance – Overview", layout="wide")


@st.cache_data(show_spinner="Loading the Canada Vigilance datasets...")
def load_data(data_dir=DATA_DIR):
    """Load the reports, drugs and reactions tables from the data/ folder (US-01 loader).

    parse_dates() guarantees DATINTRECEIVED is datetime; invalid dates become NaT.
    """
    reports = parse_dates(load_reports(str(data_dir / "reports.csv")))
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


def select_period(reports):
    """Show the period filter in the sidebar and return the selected (start, end)."""
    min_date = reports["DATINTRECEIVED"].min().date()
    max_date = reports["DATINTRECEIVED"].max().date()

    st.sidebar.header("Filters")
    period = st.sidebar.date_input(
        "Reporting period (initial receipt date)",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if len(period) != 2:
        st.info("Select both a start date and an end date.")
        st.stop()

    return period


def render_kpis(kpis):
    """Show the three KPI cards, or an info message when the period has no reports."""
    if kpis["reports"] == 0:
        st.info("No reports were received in the selected period. Try a wider date range.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Distinct reports", f"{kpis['reports']:,}")
    col2.metric("Drug records", f"{kpis['drug_records']:,}")
    col3.metric("Reaction records", f"{kpis['reaction_records']:,}")


def render_monthly_trend(reports, start, end):
    """Show the monthly trend chart from the temporal module (US-03) for the selected period."""
    st.subheader("Monthly trend")
    selected = filter_reports_by_period(reports, start, end)
    if selected.empty:
        st.info("No monthly trend to show for the selected period.")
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


def main():
    st.title("Canada Vigilance – Adverse Reaction Overview")
    st.caption(
        "Reports describe *suspected* adverse reactions. Counts show reporting "
        "patterns, not drug causation or incidence."
    )

    reports, drugs, reactions = load_data_or_stop()
    start, end = select_period(reports)
    kpis = summary_kpis(reports, drugs, reactions, start=start, end=end)
    render_kpis(kpis)
    render_monthly_trend(reports, start, end)
    render_date_quality_notice(reports)

    st.divider()

    selected_reports = filter_reports_by_period(
        reports, start, end
    )
    selected_ids = selected_reports["REPORT_ID"].dropna().unique()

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