import pandas as pd
import pytest

from src.preprocessing import handle_missing
from src.seriousness import outcome_summary, seriousness_summary

SUMMARY_COLUMNS = ["category", "report_count", "proportion", "denominator"]


@pytest.fixture
def reports():
    # Report 1 appears twice (duplicate row). Report 4 has missing values,
    # report 5 has blank text. Report 3 has an outcome explicitly reported as "Unknown".
    return pd.DataFrame({
        "REPORT_ID": [1, 1, 2, 3, 4, 5],
        "SERIOUSNESS_ENG": ["Serious", "Serious", "Serious", "Not Serious", None, "  "],
        "OUTCOME_ENG": ["Fatal", "Fatal", "Recovered/resolved", "Unknown", None, "Recovered/resolved"],
    })


def as_counts(summary):
    return dict(zip(summary["category"], summary["report_count"]))


# ---------- structure ----------

def test_seriousness_summary_returns_expected_columns(reports):
    summary = seriousness_summary(reports)
    assert list(summary.columns) == SUMMARY_COLUMNS


def test_outcome_summary_returns_expected_columns(reports):
    summary = outcome_summary(reports)
    assert list(summary.columns) == SUMMARY_COLUMNS


# ---------- distinct report counts ----------

def test_seriousness_counts_distinct_reports(reports):
    summary = seriousness_summary(reports)
    assert as_counts(summary) == {"Serious": 2, "Not Serious": 1, "Unknown": 2}


def test_outcome_counts_distinct_reports(reports):
    summary = outcome_summary(reports)
    assert as_counts(summary) == {"Recovered/resolved": 2, "Fatal": 1, "Unknown": 2}


def test_duplicate_report_rows_do_not_inflate_counts(reports):
    summary = seriousness_summary(reports)
    assert as_counts(summary)["Serious"] == 2
    assert summary["report_count"].sum() == 5


def test_conflicting_rows_for_same_report_are_counted_once():
    reports = pd.DataFrame({
        "REPORT_ID": [1, 1],
        "SERIOUSNESS_ENG": ["Serious", "Not Serious"],
    })
    summary = seriousness_summary(reports)
    assert summary["report_count"].sum() == 1
    assert summary["denominator"].iloc[0] == 1


def test_rows_with_missing_report_id_are_ignored():
    reports = pd.DataFrame({
        "REPORT_ID": [1, None],
        "SERIOUSNESS_ENG": ["Serious", "Serious"],
    })
    summary = seriousness_summary(reports)
    assert as_counts(summary) == {"Serious": 1}


# ---------- proportions and denominators ----------

def test_denominator_is_distinct_reports_in_selection(reports):
    summary = seriousness_summary(reports)
    assert (summary["denominator"] == 5).all()


def test_proportions_are_count_over_denominator(reports):
    summary = seriousness_summary(reports)
    expected = summary["report_count"] / summary["denominator"]
    pd.testing.assert_series_equal(summary["proportion"], expected, check_names=False)
    assert summary["proportion"].sum() == pytest.approx(1.0)


# ---------- unknown values ----------

def test_missing_and_blank_values_are_grouped_as_unknown(reports):
    summary = seriousness_summary(reports)
    assert as_counts(summary)["Unknown"] == 2


def test_outcome_explicit_unknown_and_missing_are_one_category(reports):
    summary = outcome_summary(reports)
    assert list(summary["category"]).count("Unknown") == 1
    assert as_counts(summary)["Unknown"] == 2


def test_unknown_is_listed_last_after_known_categories_by_count(reports):
    summary = seriousness_summary(reports)
    assert list(summary["category"]) == ["Serious", "Not Serious", "Unknown"]


def test_same_result_before_and_after_handle_missing(reports):
    before = seriousness_summary(reports)
    after = seriousness_summary(handle_missing(reports))
    pd.testing.assert_frame_equal(before, after)


# ---------- empty selections ----------

@pytest.mark.parametrize("summary_function", [seriousness_summary, outcome_summary])
def test_empty_selection_returns_empty_summary(summary_function):
    empty = pd.DataFrame({"REPORT_ID": [], "SERIOUSNESS_ENG": [], "OUTCOME_ENG": []})
    summary = summary_function(empty)
    assert summary.empty
    assert list(summary.columns) == SUMMARY_COLUMNS


def test_selection_with_only_missing_report_ids_is_empty():
    reports = pd.DataFrame({"REPORT_ID": [None], "SERIOUSNESS_ENG": ["Serious"]})
    summary = seriousness_summary(reports)
    assert summary.empty


# ---------- input validation and safety ----------

def test_missing_seriousness_column_raises_value_error():
    with pytest.raises(ValueError, match="SERIOUSNESS_ENG"):
        seriousness_summary(pd.DataFrame({"REPORT_ID": [1]}))


def test_missing_outcome_column_raises_value_error():
    with pytest.raises(ValueError, match="OUTCOME_ENG"):
        outcome_summary(pd.DataFrame({"REPORT_ID": [1]}))


def test_missing_report_id_column_raises_value_error():
    with pytest.raises(ValueError, match="REPORT_ID"):
        seriousness_summary(pd.DataFrame({"SERIOUSNESS_ENG": ["Serious"]}))


def test_does_not_modify_input(reports):
    original = reports.copy()
    seriousness_summary(reports)
    outcome_summary(reports)
    pd.testing.assert_frame_equal(reports, original)