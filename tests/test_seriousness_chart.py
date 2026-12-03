"""Tests for US-06 / T12 seriousness and outcome charts (refs #6, #25)."""

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.seriousness import outcome_summary, seriousness_summary
from src.seriousness_chart import (
    NO_DATA_MESSAGE,
    build_outcome_chart,
    build_seriousness_chart,
)


@pytest.fixture
def reports():
    # 5 distinct reports: report 1 is duplicated, reports 4 and 5 have unknown values.
    return pd.DataFrame({
        "REPORT_ID": [1, 1, 2, 3, 4, 5],
        "SERIOUSNESS_ENG": ["Serious", "Serious", "Serious", "Not Serious", None, ""],
        "OUTCOME_ENG": ["Fatal", "Fatal", "Recovered/resolved", "Unknown", None, "Recovered/resolved"],
    })


@pytest.fixture
def seriousness(reports):
    return seriousness_summary(reports)


@pytest.fixture
def empty_summary():
    empty = pd.DataFrame({"REPORT_ID": [], "SERIOUSNESS_ENG": [], "OUTCOME_ENG": []})
    return seriousness_summary(empty)


def traces(figure):
    """All traces of a chart, as plain Python data."""
    return figure.to_dict()["data"]


def bar(figure):
    """The single bar trace of a chart, as plain Python data."""
    return traces(figure)[0]


def title(figure):
    """The chart title text."""
    return figure.to_dict()["layout"]["title"]["text"]


# ---------- chart matches the T11 summary ----------

def test_returns_plotly_figure(seriousness):
    assert isinstance(build_seriousness_chart(seriousness), go.Figure)


def test_one_bar_per_category_in_summary_order(seriousness):
    figure = build_seriousness_chart(seriousness)
    assert len(traces(figure)) == 1
    assert list(bar(figure)["y"]) == ["Serious", "Not Serious", "Unknown"]


def test_bar_lengths_match_summary_counts(seriousness):
    figure = build_seriousness_chart(seriousness)
    assert list(bar(figure)["x"]) == list(seriousness["report_count"])


def test_bar_labels_show_count_and_proportion(seriousness):
    figure = build_seriousness_chart(seriousness)
    assert list(bar(figure)["text"]) == ["2 (40.0%)", "1 (20.0%)", "2 (40.0%)"]


def test_hover_proportions_match_summary(seriousness):
    figure = build_seriousness_chart(seriousness)
    assert list(bar(figure)["customdata"]) == pytest.approx(list(seriousness["proportion"]))


def test_title_states_the_denominator(seriousness):
    assert "5 distinct reports" in title(build_seriousness_chart(seriousness))


def test_first_category_is_shown_at_the_top(seriousness):
    figure = build_seriousness_chart(seriousness)
    assert figure.to_dict()["layout"]["yaxis"]["autorange"] == "reversed"


# ---------- unknown values are visible separately ----------

def test_unknown_bar_has_its_own_colour(seriousness):
    colours = list(bar(build_seriousness_chart(seriousness))["marker"]["color"])
    assert colours[0] == colours[1]
    assert colours[2] != colours[0]


def test_outcome_chart_uses_outcome_summary(reports):
    summary = outcome_summary(reports)
    figure = build_outcome_chart(summary)
    assert list(bar(figure)["y"]) == list(summary["category"])
    assert "outcome" in title(figure).lower()


def test_seriousness_and_outcome_titles_differ(reports):
    seriousness_title = title(build_seriousness_chart(seriousness_summary(reports)))
    outcome_title = title(build_outcome_chart(outcome_summary(reports)))
    assert seriousness_title != outcome_title


def test_outcome_chart_counts_and_labels_match_summary(reports):
    summary = outcome_summary(reports)
    figure = build_outcome_chart(summary)
    assert list(bar(figure)["x"]) == list(summary["report_count"])
    assert list(bar(figure)["text"]) == ["2 (40.0%)", "1 (20.0%)", "2 (40.0%)"]
    assert "5 distinct reports" in title(figure)


# ---------- empty selection ----------

@pytest.mark.parametrize("build_chart", [build_seriousness_chart, build_outcome_chart])
def test_empty_selection_shows_no_data_message(build_chart, empty_summary):
    figure = build_chart(empty_summary)
    annotations = figure.to_dict()["layout"]["annotations"]
    assert traces(figure) == []
    assert NO_DATA_MESSAGE in [annotation["text"] for annotation in annotations]


# ---------- input validation and safety ----------

def test_missing_summary_column_raises_value_error(seriousness):
    with pytest.raises(ValueError, match="report_count"):
        build_seriousness_chart(seriousness.drop(columns="report_count"))


def test_does_not_modify_summary(seriousness):
    original = seriousness.copy()
    build_seriousness_chart(seriousness)
    pd.testing.assert_frame_equal(seriousness, original)