import pandas as pd

IDENTIFIER_COLS = {"REPORT_ID", "REPORT_NO", "DATINTRECEIVED"}


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert DATINTRECEIVED to datetime. Unparseable values become NaT.

    Handles ISO dates (2020-01-15), Oracle-style dates (02-JAN-24),
    and columns that are already datetime (idempotent).
    Raises ValueError if DATINTRECEIVED is missing.
    """
    if "DATINTRECEIVED" not in df.columns:
        raise ValueError("Missing required column 'DATINTRECEIVED'")
    df = df.copy()
    df["DATINTRECEIVED"] = pd.to_datetime(
        df["DATINTRECEIVED"], errors="coerce", format="mixed", dayfirst=False
    )
    return df


def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values without dropping rows or changing column types.

    - Identifier columns (REPORT_ID, REPORT_NO, DATINTRECEIVED) are skipped.
    - Columns that are already numeric: filled with the median
      (0 if the whole column is empty).
    - Text columns: filled with 'Unknown'.
    - Any other type (dates, booleans) is left as is.

    No type conversion is done here, so text codes such as '001'
    stay as text and are never turned into numbers.
    """
    df = df.copy()
    for col in df.columns:
        if col in IDENTIFIER_COLS:
            continue
        if pd.api.types.is_bool_dtype(df[col]):
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            fill_val = df[col].median() if df[col].notna().any() else 0
            df[col] = df[col].fillna(fill_val)
        elif pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].fillna("Unknown")
    return df


def preserve_identifiers(df: pd.DataFrame) -> pd.DataFrame:
    """Keep REPORT_NO as text so leading zeros (e.g. '00123') are preserved.

    Raises ValueError if REPORT_NO is missing.
    """
    if "REPORT_NO" not in df.columns:
        raise ValueError("Missing required column 'REPORT_NO'")
    df = df.copy()
    df["REPORT_NO"] = df["REPORT_NO"].astype(str)
    return df