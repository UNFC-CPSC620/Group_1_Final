"""Reusable report filters for the dashboard (US-08, refs #8, #28)."""

import pandas as pd

from src.overview import REPORT_ID, filter_reports_by_period

AGE_BINS = [0, 18, 45, 65, float("inf")]
AGE_LABELS = ["0-17", "18-44", "45-64", "65+"]
UNKNOWN = "Unknown"


def age_group(ages):
    """Map ages in years to age-group labels.

    Missing, negative, non-numeric and non-finite ages become 'Unknown'.
    """
    numeric_ages = pd.to_numeric(ages, errors="coerce")
    groups = pd.cut(numeric_ages, bins=AGE_BINS, labels=AGE_LABELS, right=False).astype(object)
    return groups.where(groups.notna(), UNKNOWN)


def _require_columns(table, columns):
    """Raise a ValueError naming the first required column that is missing."""
    for column in columns:
        if column not in table.columns:
            raise ValueError(f"Missing required column '{column}'")


def _ids_where(table, mask):
    """Return the set of REPORT_IDs in the rows of table selected by mask."""
    return set(table.loc[mask, REPORT_ID])


def _labelled(values):
    """Missing values become 'Unknown', so they can be filtered like any category."""
    return values.astype(object).where(values.notna(), UNKNOWN)


def apply_filters(reports, drugs, start=None, end=None, products=None,
                  age_groups=None, genders=None, seriousness=None):
    """Return the reports that satisfy every active filter, one row per REPORT_ID.

    Each active filter produces a set of matching REPORT_IDs; a report is kept
    only if its REPORT_ID is in the intersection of all those sets. Only the
    columns used by active filters are required; a missing one raises ValueError.
    """
    _require_columns(reports, [REPORT_ID])
    if start is not None or end is not None:
        _require_columns(reports, ["DATINTRECEIVED"])
    if products:
        _require_columns(drugs, [REPORT_ID, "DRUGNAME"])
    if age_groups:
        _require_columns(reports, ["AGE_Y"])
    if genders:
        _require_columns(reports, ["GENDER_ENG"])
    if seriousness:
        _require_columns(reports, ["SERIOUSNESS_ENG"])

    reports = reports.dropna(subset=[REPORT_ID]).drop_duplicates(subset=REPORT_ID)
    matching_ids = set(filter_reports_by_period(reports, start, end)[REPORT_ID])

    if products:
        matching_ids &= _ids_where(drugs, drugs["DRUGNAME"].isin(products))
    if age_groups:
        matching_ids &= _ids_where(reports, age_group(reports["AGE_Y"]).isin(age_groups))
    if genders:
        matching_ids &= _ids_where(reports, _labelled(reports["GENDER_ENG"]).isin(genders))
    if seriousness:
        matching_ids &= _ids_where(reports, _labelled(reports["SERIOUSNESS_ENG"]).isin(seriousness))

    return reports[reports[REPORT_ID].isin(matching_ids)]