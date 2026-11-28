import pandas as pd


def _count_related_records(
    report_ids: pd.Series,
    records: pd.DataFrame
) -> pd.Series:
    """Count related records for each valid report ID."""
    counts = records.groupby("REPORT_ID").size()

    return report_ids.map(counts).fillna(0).astype(int)


def summarize_report_relationships(
    reports: pd.DataFrame,
    drugs: pd.DataFrame,
    reactions: pd.DataFrame
) -> pd.DataFrame:
    """Summarize related records without inflating report counts."""
    result = reports[["REPORT_ID"]].dropna().drop_duplicates().copy()

    result["drug_count"] = _count_related_records(
        result["REPORT_ID"], drugs
    )

    result["reaction_count"] = _count_related_records(
        result["REPORT_ID"], reactions
    )

    return result.reset_index(drop=True)