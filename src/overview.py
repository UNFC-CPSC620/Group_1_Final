"""KPI functions for the interactive overview dashboard (US-04, refs #4, #19)."""

import pandas as pd


def summary_kpis(reports, drugs, reactions, start=None, end=None, date_col="DATINTRECEIVED"):
    """Return distinct report counts and drug/reaction record counts.

    Drug and reaction records are counted only for reports inside the
    selected period, so related tables never inflate the report count.
    """
    selected = reports
    if start is not None:
        selected = selected[selected[date_col] >= pd.Timestamp(start)]
    if end is not None:
        selected = selected[selected[date_col] <= pd.Timestamp(end)]

    report_ids = selected["REPORT_ID"].unique()

    return {
        "reports": len(report_ids),
        "drug_records": int(drugs["REPORT_ID"].isin(report_ids).sum()),
        "reaction_records": int(reactions["REPORT_ID"].isin(report_ids).sum()),
    }