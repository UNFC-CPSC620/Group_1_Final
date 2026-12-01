import pandas as pd


def classify_age_groups(ages: pd.Series) -> pd.Series:
    """Assign each age to one of the agreed age groups."""
    raise NotImplementedError


def summarize_demographics(
    reports: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return distinct report counts by age group and recorded gender."""
    raise NotImplementedError