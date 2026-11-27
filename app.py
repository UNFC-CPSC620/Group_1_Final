"""Streamlit overview dashboard for the Canada Vigilance analytics tool (US-04, refs #4, #20)."""

import streamlit as st

from src.overview import summary_kpis
from src.sample_data import load_sample_data

st.set_page_config(page_title="Canada Vigilance – Overview", layout="wide")


@st.cache_data
def load_data():
    """Load the reports, drugs and reactions tables.

    Uses synthetic sample data until the US-01 loader is integrated (Nov 29).
    """
    return load_sample_data()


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

    st.subheader("Monthly trend")
    st.info(
        "The monthly trend chart from the temporal module (US-03, #17/#18) "
        "will be added during module integration on Nov 29."
    )


main()