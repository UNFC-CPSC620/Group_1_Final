"""RED tests for US-08 / T15 reusable filtering functions (refs #8, #28)."""

import pandas as pd
import pytest

from src.filters import age_group, apply_filters


@pytest.fixture
def reports():
    return pd.DataFrame({
        "REPORT_ID": [1, 2, 3, 4, 5],
        "DATINTRECEIVED": pd.to_datetime(
            ["2024-01-10", "2024-03-15", "2024-07-20", "2025-02-05", "2025-06-30"]
        ),
        "AGE_Y": [12, 30, 50, 70, None],
        "GENDER_ENG": ["Female", "Male", "Female", "Male", "Unknown"],
        "SERIOUSNESS_ENG": ["Serious", "Not Serious", "Serious", "Serious", "Unknown"],
    })


@pytest.fixture
def drugs():
    # Report 1 lists ASPIRIN twice and report 3 lists two products.
    return pd.DataFrame({
        "REPORT_ID": [1, 1, 2, 3, 3, 4, 5],
        "DRUGNAME": ["ASPIRIN", "ASPIRIN", "IBUPROFEN", "ASPIRIN", "METFORMIN", "IBUPROFEN", "ASPIRIN"],
    })


def ids(result):
    return sorted(result["REPORT_ID"].tolist())


def test_no_filters_returns_all_reports(reports, drugs):
    assert ids(apply_filters(reports, drugs)) == [1, 2, 3, 4, 5]


def test_filter_by_reporting_period(reports, drugs):
    result = apply_filters(reports, drugs, start="2024-01-01", end="2024-12-31")
    assert ids(result) == [1, 2, 3]


def test_filter_by_product_counts_each_report_once(reports, drugs):
    result = apply_filters(reports, drugs, products=["ASPIRIN"])
    assert ids(result) == [1, 3, 5]
    assert result["REPORT_ID"].is_unique


def test_filter_by_age_group(reports, drugs):
    result = apply_filters(reports, drugs, age_groups=["18-44", "Unknown"])
    assert ids(result) == [2, 5]


def test_filter_by_recorded_gender(reports, drugs):
    assert ids(apply_filters(reports, drugs, genders=["Female"])) == [1, 3]


def test_filter_by_seriousness(reports, drugs):
    assert ids(apply_filters(reports, drugs, seriousness=["Serious"])) == [1, 3, 4]


def test_combined_filters_intersect_report_ids(reports, drugs):
    result = apply_filters(
        reports, drugs, products=["ASPIRIN"], genders=["Female"], seriousness=["Serious"]
    )
    assert ids(result) == [1, 3]


def test_selection_with_no_matches_returns_empty(reports, drugs):
    result = apply_filters(reports, drugs, products=["ASPIRIN"], genders=["Male"])
    assert result.empty
    assert list(result.columns) == list(reports.columns)


def test_invalid_ages_are_grouped_as_unknown(reports, drugs):
    reports = reports.astype({"AGE_Y": object})
    reports.loc[reports["REPORT_ID"] == 2, "AGE_Y"] = "abc"
    reports.loc[reports["REPORT_ID"] == 3, "AGE_Y"] = -4
    reports.loc[reports["REPORT_ID"] == 4, "AGE_Y"] = float("inf")
    result = apply_filters(reports, drugs, age_groups=["Unknown"])
    assert ids(result) == [2, 3, 4, 5]


def test_missing_gender_and_seriousness_count_as_unknown(reports, drugs):
    reports = reports.astype({"GENDER_ENG": object, "SERIOUSNESS_ENG": object})
    reports.loc[reports["REPORT_ID"] == 5, ["GENDER_ENG", "SERIOUSNESS_ENG"]] = None
    assert ids(apply_filters(reports, drugs, genders=["Unknown"])) == [5]
    assert ids(apply_filters(reports, drugs, seriousness=["Unknown"])) == [5]


@pytest.mark.parametrize("column, kwargs", [
    ("GENDER_ENG", {"genders": ["Female"]}),
    ("SERIOUSNESS_ENG", {"seriousness": ["Serious"]}),
    ("AGE_Y", {"age_groups": ["18-44"]}),
    ("DATINTRECEIVED", {"start": "2024-01-01"}),
])
def test_missing_report_column_raises_value_error(reports, drugs, column, kwargs):
    with pytest.raises(ValueError, match=column):
        apply_filters(reports.drop(columns=column), drugs, **kwargs)


def test_missing_drugname_column_raises_value_error(reports, drugs):
    with pytest.raises(ValueError, match="DRUGNAME"):
        apply_filters(reports, drugs.drop(columns="DRUGNAME"), products=["ASPIRIN"])


def test_inactive_filters_do_not_require_their_columns(reports, drugs):
    minimal = reports[["REPORT_ID", "DATINTRECEIVED"]]
    assert ids(apply_filters(minimal, drugs)) == [1, 2, 3, 4, 5]


def test_age_group_boundaries():
    ages = pd.Series([17, 18, 44, 45, 64, 65])
    assert age_group(ages).tolist() == ["0-17", "18-44", "18-44", "45-64", "45-64", "65+"]


def test_duplicated_report_rows_are_returned_once(reports, drugs):
    duplicated = pd.concat([reports, reports.iloc[[0]]], ignore_index=True)
    result = apply_filters(duplicated, drugs, genders=["Female"])
    assert ids(result) == [1, 3]