"""KPI functions for the interactive overview dashboard (US-04, refs #4, #19)."""

import pandas as pd

REPORT_ID = "REPORT_ID"
DEFAULT_DATE_COL = "DATINTRECEIVED"


def filter_reports_by_period(reports, start=None, end=None, date_col=DEFAULT_DATE_COL):
    """Return the reports received between start and end (both inclusive)."""
    selected = reports
    if start is not None:
        selected = selected[selected[date_col] >= pd.Timestamp(start)]
    if end is not None:
        selected = selected[selected[date_col] <= pd.Timestamp(end)]
    return selected


def _count_records_for_reports(table, report_ids):
    """Count the rows of a related table that belong to the given reports."""
    return int(table[REPORT_ID].isin(report_ids).sum())


def summary_kpis(reports, drugs, reactions, start=None, end=None, date_col=DEFAULT_DATE_COL):
    """Return distinct report counts and drug/reaction record counts.

    Drug and reaction records are counted only for reports inside the
    selected period, so related tables never inflate the report count.
    """
    selected = filter_reports_by_period(reports, start, end, date_col)
    report_ids = selected[REPORT_ID].dropna().unique()

    return {
        "reports": len(report_ids),
        "drug_records": _count_records_for_reports(drugs, report_ids),
        "reaction_records": _count_records_for_reports(reactions, report_ids),
    }