import pandas as pd
import os


def load_reports(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Reports file not found: {path}")
    df = pd.read_csv(path, low_memory=False)
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    return df


def load_drugs(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Drugs file not found: {path}")
    df = pd.read_csv(path, low_memory=False)
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    return df


def load_reactions(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Reactions file not found: {path}")
    df = pd.read_csv(path, low_memory=False)
    if "REPORT_ID" not in df.columns:
        raise ValueError(f"Missing required column 'REPORT_ID' in {path}")
    return df


def validate_report_ids(reports: pd.DataFrame, other: pd.DataFrame) -> bool:
    return bool(other["REPORT_ID"].isin(reports["REPORT_ID"]).all())