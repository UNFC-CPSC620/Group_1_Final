import pandas as pd


def classify_age_groups(ages: pd.Series) -> pd.Series:
    """Group ages in years using inclusive lower bounds of 0, 18, 45 and 65.

    Missing, negative, non-numeric and infinite ages are labeled Unknown.
    """
    numeric_ages = pd.to_numeric(ages, errors="coerce")
    valid_ages = numeric_ages.where(
        numeric_ages.ge(0) & numeric_ages.lt(float("inf"))
    )
    groups = pd.cut(
        valid_ages,
        bins=[0, 18, 45, 65, float("inf")],
        labels=["0-17", "18-44", "45-64", "65+"],
        right=False,
    )
    return groups.astype("string").fillna("Unknown")


def summarize_demographics(
    reports: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return distinct report counts by age group and recorded gender.

    Blank or missing recorded genders are labeled Unknown.
    """
    age_groups = classify_age_groups(reports["AGE_Y"]).rename("age_group")
    recorded_gender = (
        reports["GENDER_ENG"]
        .astype("string")
        .str.strip()
        .replace("", "Unknown")
        .fillna("Unknown")
        .rename("recorded_gender")
    )

    report_ids = reports["REPORT_ID"]
    by_age = report_ids.groupby(age_groups, sort=False).nunique()
    by_gender = report_ids.groupby(recorded_gender, sort=False).nunique()

    return (
        by_age.reset_index(name="report_count"),
        by_gender.reset_index(name="report_count"),
    )