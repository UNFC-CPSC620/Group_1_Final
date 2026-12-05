"""Each summary counts distinct reports per category, so duplicate rows never
inflate the results. Every proportion uses the same denominator: the number
of distinct reports in the selection, including reports whose category is
unknown. The functions accept any reports table (for example the output of
the dashboard filters) and do not depend on Streamlit."""

import pandas as pd

from src.preprocessing import UNKNOWN

REPORT_ID = "REPORT_ID"
SERIOUSNESS_COL = "SERIOUSNESS_ENG"
OUTCOME_COL = "OUTCOME_ENG"
SUMMARY_COLUMNS = ["category", "report_count", "proportion", "denominator"]


def summarize_by_category(reports, column):
    """Count distinct reports per value of `column`, with proportions.

    Returns one row per category with:
    - category: the value, or 'Unknown' when it is missing or blank
    - report_count: distinct REPORT_IDs in that category
    - proportion: report_count / denominator
    - denominator: distinct REPORT_IDs in the selection

    Known categories are ordered by report_count (largest first) and
    'Unknown' is always listed last. Rows without a REPORT_ID are ignored.
    If a REPORT_ID appears more than once, its first row is used.
    An empty selection returns an empty table, so nothing is divided by zero.
    Raises ValueError if REPORT_ID or `column` is missing.
    """
    per_report = _one_row_per_report(reports, column)
    denominator = len(per_report)
    if denominator == 0:
        return _empty_summary()

    counts = _label_unknown(per_report[column]).value_counts()
    summary = pd.DataFrame({
        "category": counts.index.astype(object),
        "report_count": counts.to_numpy(dtype="int64"),
    })
    summary["proportion"] = summary["report_count"] / denominator
    summary["denominator"] = denominator
    return _unknown_last(summary)


def seriousness_summary(reports):
    """Distinct reports by SERIOUSNESS_ENG (see summarize_by_category)."""
    return summarize_by_category(reports, SERIOUSNESS_COL)


def outcome_summary(reports):
    """Distinct reports by OUTCOME_ENG (see summarize_by_category)."""
    return summarize_by_category(reports, OUTCOME_COL)


def _one_row_per_report(reports, column):
    """Keep one row per valid REPORT_ID, with only the columns needed."""
    for required in (REPORT_ID, column):
        if required not in reports.columns:
            raise ValueError(f"Missing required column '{required}'")
    selected = reports[[REPORT_ID, column]].dropna(subset=[REPORT_ID])
    return selected.drop_duplicates(subset=REPORT_ID, keep="first")


def _label_unknown(values):
    """Missing or blank values become 'Unknown'; others are trimmed."""
    labels = values.astype("string").str.strip()
    return labels.mask(labels.isna() | (labels == ""), UNKNOWN)


def _unknown_last(summary):
    """Order known categories by count (then name) and put 'Unknown' last."""
    is_unknown = summary["category"] == UNKNOWN
    known = summary[~is_unknown].sort_values(
        ["report_count", "category"], ascending=[False, True]
    )
    return pd.concat([known, summary[is_unknown]], ignore_index=True)


def _empty_summary():
    """An empty summary with the standard columns and types."""
    return pd.DataFrame({
        "category": pd.Series(dtype=object),
        "report_count": pd.Series(dtype="int64"),
        "proportion": pd.Series(dtype="float64"),
        "denominator": pd.Series(dtype="int64"),
    })