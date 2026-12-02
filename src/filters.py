"""Reusable report filters for the dashboard (US-08, refs #8, #28)."""

import pandas as pd

AGE_BINS = [0, 18, 45, 65, float("inf")]
AGE_LABELS = ["0-17", "18-44", "45-64", "65+"]


def age_group(ages):
    """Map ages in years to age-group labels.

    Missing, negative, non-numeric and non-finite ages become 'Unknown'.
    """
    numeric_ages = pd.to_numeric(ages, errors="coerce")
    groups = pd.cut(numeric_ages, bins=AGE_BINS, labels=AGE_LABELS, right=False).astype(object)
    return groups.where(groups.notna(), "Unknown")


def apply_filters(reports, drugs, start=None, end=None, products=None,
                  age_groups=None, genders=None, seriousness=None):
    """Return the reports that satisfy every active filter, one row per REPORT_ID.

    Each active filter produces a set of matching REPORT_IDs; a report is kept
    only if its REPORT_ID is in the intersection of all those sets.
    """
    reports = reports.dropna(subset=["REPORT_ID"]).drop_duplicates(subset="REPORT_ID")
    matching_ids = set(reports["REPORT_ID"])

    if start is not None:
        matching_ids &= set(reports.loc[reports["DATINTRECEIVED"] >= pd.Timestamp(start), "REPORT_ID"])
    if end is not None:
        matching_ids &= set(reports.loc[reports["DATINTRECEIVED"] <= pd.Timestamp(end), "REPORT_ID"])
    if products:
        matching_ids &= set(drugs.loc[drugs["DRUGNAME"].isin(products), "REPORT_ID"])
    if age_groups:
        matching_ids &= set(reports.loc[age_group(reports["AGE_Y"]).isin(age_groups), "REPORT_ID"])
    if genders:
        matching_ids &= set(reports.loc[reports["GENDER_ENG"].isin(genders), "REPORT_ID"])
    if seriousness:
        matching_ids &= set(reports.loc[reports["SERIOUSNESS_ENG"].isin(seriousness), "REPORT_ID"])

    return reports[reports["REPORT_ID"].isin(matching_ids)]