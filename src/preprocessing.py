import pandas as pd


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert DATINTRECEIVED column to datetime. Invalid dates become NaT."""
    df = df.copy()
    df["DATINTRECEIVED"] = pd.to_datetime(df["DATINTRECEIVED"], errors="coerce")
    return df


def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values without dropping any rows.
    
    - Numeric columns: filled with median
    - String/object columns: filled with 'Unknown'
    """
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        elif df[col].dtype == object:
            df[col] = df[col].fillna("Unknown")
    return df


def preserve_identifiers(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure REPORT_NO retains leading zeros by keeping it as string."""
    df = df.copy()
    df["REPORT_NO"] = df["REPORT_NO"].astype(str)
    return df