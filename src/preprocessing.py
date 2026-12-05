import pandas as pd

# Label for missing values. src/seriousness.py and src/seriousness_chart.py
# import it from here, so every module uses exactly the same word.
UNKNOWN = "Unknown"

IDENTIFIER_COLS = {
    "REPORT_ID",
    "REPORT_NO",
    "DATINTRECEIVED",
    "REPORT_DRUG_ID",
    "REACTION_ID",
    "DRUG_PRODUCT_ID",
}


def _is_identifier(col: str) -> bool:
    """A column is an identifier if it is listed above or its name ends in _ID."""
    return col in IDENTIFIER_COLS or str(col).upper().endswith("_ID")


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
    """Label missing text values as 'Unknown' without inventing any data.

    - Identifier columns are never modified: REPORT_ID, REPORT_NO,
      DATINTRECEIVED, REPORT_DRUG_ID, REACTION_ID, DRUG_PRODUCT_ID,
      and any other column whose name ends in _ID.
    - Numeric columns (e.g. AGE_Y) are NOT imputed. Missing values stay
      as NaN so demographic analysis (US-07) can report them as 'Unknown'.
      This project is descriptive, so no artificial values (such as a
      median age) are created.
    - Text columns: missing values are filled with 'Unknown'.
    - Other types (dates, booleans) are left as is.

    No rows are dropped and no column types are changed.
    """
    df = df.copy()
    for col in df.columns:
        if _is_identifier(col):
            continue
        if pd.api.types.is_bool_dtype(df[col]) or pd.api.types.is_numeric_dtype(df[col]):
            continue
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].fillna(UNKNOWN)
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