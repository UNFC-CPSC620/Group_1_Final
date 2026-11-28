import pandas as pd


def validate_primary_key(
    df: pd.DataFrame, column: str
) -> dict[str, int]:
    """Count missing keys and rows with duplicated non-null keys."""
    keys = df[column]

    return {
        "missing_count": int(keys.isna().sum()),
        "duplicate_count": int(
            keys.dropna().duplicated(keep=False).sum()
        ),
    }


def validate_report_reference(
    reports: pd.DataFrame, records: pd.DataFrame
) -> dict[str, int | set]:
    """Identify orphan report IDs and count missing references."""
    report_ids = set(reports["REPORT_ID"].dropna())
    record_ids = records["REPORT_ID"]

    return {
        "orphan_ids": set(record_ids.dropna()) - report_ids,
        "missing_count": int(record_ids.isna().sum()),
    }