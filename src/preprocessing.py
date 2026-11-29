import pandas as pd


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert DATINTRECEIVED column to datetime. Invalid dates become NaT.

    Handles standard ISO dates (2020-01-15), Oracle-style dates (02-JAN-24),
    and already-parsed datetime columns (idempotent).
    Raises ValueError if DATINTRECEIVED column is missing.
    """
    if "DATINTRECEIVED" not in df.columns:
        raise ValueError("Missing required column 'DATINTRECEIVED'")
    df = df.copy()
    df["DATINTRECEIVED"] = pd.to_datetime(
        df["DATINTRECEIVED"], errors="coerce", format="mixed", dayfirst=False
    )
    return df


def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values without dropping any rows.

    - Numeric columns (excluding identifiers): filled with median.
      If entire column is NaN, filled with 0.
    - String/object columns (excluding identifiers): filled with 'Unknown'.
    - Identifier columns (REPORT_ID, REPORT_NO, DATINTRECEIVED) are left untouched.
    """
    df = df.copy()
    identifier_cols = {"REPORT_ID", "REPORT_NO", "DATINTRECEIVED"}
    for col in df.columns:
        if col in identifier_cols:
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            median_val = df[col].median()
            fill_val = 0 if pd.isna(median_val) else median_val
            df[col] = df[col].fillna(fill_val)
        elif df[col].dtype == object:
            df[col] = df[col].fillna("Unknown")
    return df


def preserve_identifiers(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure REPORT_NO retains leading zeros by keeping it as string.

    Raises ValueError if REPORT_NO column is missing.
    """
    if "REPORT_NO" not in df.columns:
        raise ValueError("Missing required column 'REPORT_NO'")
    df = df.copy()
    df["REPORT_NO"] = df["REPORT_NO"].astype(str)
    return df

def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values without dropping any rows.

    - Numeric columns (excluding identifiers): filled with median.
      If entire column is NaN, filled with 0.
    - String/object columns (excluding identifiers): filled with 'Unknown'.
    - Identifier columns (REPORT_ID, REPORT_NO, DATINTRECEIVED) are left untouched.
    """
    df = df.copy()
    identifier_cols = {"REPORT_ID", "REPORT_NO", "DATINTRECEIVED"}
    for col in df.columns:
        if col in identifier_cols:
            continue
        try:
            numeric_col = pd.to_numeric(df[col], errors="raise")
            median_val = numeric_col.median()
            fill_val = 0 if pd.isna(median_val) else median_val
            df[col] = numeric_col.fillna(fill_val)
        except (ValueError, TypeError):
            df[col] = df[col].fillna("Unknown")
    return df