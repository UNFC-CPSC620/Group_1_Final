import pandas as pd
import pytest

from src.demographic_charts import (
    build_age_group_chart,
    build_recorded_gender_chart,
)
from src.demographics import summarize_demographics


def test_charts_match_distinct_report_counts():
    reports = pd.DataFrame(
        {
            "REPORT_ID": [1, 1, 2, 3],
            "AGE_Y": [70, 70, 18, None],
            "GENDER_ENG": ["Female", "Female", "Male", None],
        }
    )
    by_age, by_gender = summarize_demographics(reports)

    age_chart = build_age_group_chart(by_age)
    gender_chart = build_recorded_gender_chart(by_gender)
    age_bars = age_chart.data[0]
    gender_bars = gender_chart.data[0]

    assert dict(zip(age_bars.x, age_bars.y)) == {
        "65+": 1,
        "18-44": 1,
        "Unknown": 1,
    }
    assert tuple(age_chart.layout.xaxis.categoryarray) == (
        "0-17", "18-44", "45-64", "65+", "Unknown"
    )
    assert dict(zip(gender_bars.x, gender_bars.y)) == {
        "Female": 1,
        "Male": 1,
        "Unknown": 1,
    }


@pytest.mark.parametrize(
    ("builder", "category_column"),
    [
        (build_age_group_chart, "age_group"),
        (build_recorded_gender_chart, "recorded_gender"),
    ],
)
def test_empty_summary_shows_message(builder, category_column):
    summary = pd.DataFrame(columns=[category_column, "report_count"])
    fig = builder(summary)

    assert len(fig.data) == 0
    assert fig.layout.annotations[0].text == "No reports for the selected filters."