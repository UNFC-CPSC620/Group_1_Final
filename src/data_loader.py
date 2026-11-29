import os
import pandas as pd


def load_reports(path: str) -> pd.DataFrame:
    """Load reports.csv and return a DataFrame.

    - REPORT_NO is kept as string to preserve leading zeros.
    - DATINTRECEIVED is parsed as datetime at load time.
    - Encoding is latin-1 to handle French accented characters.
    - Raises FileNotFoundError if file does not exist.
    - Raises ValueError if REPORT_ID or DATINTRECEIVED columns are missing,
      if the file is empty, or if REPORT_ID contains duplicates.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Reports file not found: {path}")
    df = pd.read_csv(
        path,
        low_memory=False,
        dtype={"REPORT_NO": str},
        parse_dates=["DATINTRECEIVED"],
        encoding="latin-1"
    )
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    if "DATINTRECEIVED" not in df.columns:
        raise ValueError(f"Missing required column 'DATINTRECEIVED' in {path}")
    if df.empty:
        raise ValueError(f"Reports file is empty: {path}")
    if df["REPORT_ID"].duplicated().any():
        raise ValueError(f"Duplicate REPORT_ID values found in {path}")
    return df


def load_drugs(path: str) -> pd.DataFrame:
    """Load report_drugs.csv and return a DataFrame.

    - Encoding is latin-1 to handle French accented characters.
    - low_memory=False avoids mixed-type inference warnings on large files.
    - Raises FileNotFoundError if file does not exist.
    - Raises ValueError if REPORT_ID column is missing or file is empty.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Drugs file not found: {path}")
    df = pd.read_csv(path, low_memory=False, encoding="latin-1")
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    if df.empty:
        raise ValueError(f"Drugs file is empty: {path}")
    return df


def load_reactions(path: str) -> pd.DataFrame:
    """Load reactions.csv and return a DataFrame.

    - Encoding is latin-1 to handle French accented characters.
    - low_memory=False avoids mixed-type inference warnings on large files.
    - Raises FileNotFoundError if file does not exist.
    - Raises ValueError if REPORT_ID column is missing or file is empty.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Reactions file not found: {path}")
    df = pd.read_csv(path, low_memory=False, encoding="latin-1")
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    if df.empty:
        raise ValueError(f"Reactions file is empty: {path}")
    return df


def validate_report_ids(reports: pd.DataFrame, other: pd.DataFrame) -> bool:
    """Check that all REPORT_IDs in other exist in reports.

    Returns True vacuously if other is empty (nothing to validate).
    Returns False if reports is empty and other has IDs.
    """
    if other.empty:
        return True
    return bool(other["REPORT_ID"].isin(reports["REPORT_ID"]).all())