import pandas as pd

from src.demographics import classify_age_groups, summarize_demographics


def test_age_group_boundaries():
    ages = pd.Series([0, 17.9, 18, 44.9, 45, 64.9, 65])

    assert classify_age_groups(ages).tolist() == [
        "0-17", "0-17", "18-44", "18-44", "45-64", "45-64", "65+",
    ]


def test_missing_and_invalid_ages_are_unknown():
    ages = pd.Series([None, -1, "invalid", float("inf")])

    assert classify_age_groups(ages).tolist() == ["Unknown"] * 4


def test_summaries_count_distinct_reports_and_keep_unknown_values():
    reports = pd.DataFrame(
        {
            "REPORT_ID": [101, 101, 102, 103, 104],
            "AGE_Y": [18, 18, 65, None, 45],
            "GENDER_ENG": ["Female", "Female", "Male", None, " "],
        }
    )

    by_age, by_gender = summarize_demographics(reports)

    assert by_age.set_index("age_group")["report_count"].to_dict() == {
        "18-44": 1,
        "45-64": 1,
        "65+": 1,
        "Unknown": 1,
    }
    assert by_gender.set_index("recorded_gender")["report_count"].to_dict() == {
        "Female": 1,
        "Male": 1,
        "Unknown": 2,
    }


def test_empty_selection_returns_empty_summaries():
    reports = pd.DataFrame(columns=["REPORT_ID", "AGE_Y", "GENDER_ENG"])

    by_age, by_gender = summarize_demographics(reports)

    assert by_age.empty
    assert by_age.columns.tolist() == ["age_group", "report_count"]
    assert by_gender.empty
    assert by_gender.columns.tolist() == ["recorded_gender", "report_count"]