import pandas as pd
import pytest

from src.product_comparison import (
    product_report_counts,
    product_reaction_counts,
)


@pytest.fixture
def drugs():
    return pd.DataFrame({
        "REPORT_ID": [101, 101, 101, 102, 102, 103, None, 104],
        "DRUG_PRODUCT_ID": [10, 10, 20, 10, 20, 20, 10, None],
        "DRUGINVOLV_ENG": [
            "Suspect", "Suspect", "Concomitant",
            "Concomitant", "Suspect", "Suspect",
            "Suspect", "Suspect"
        ],
    })


@pytest.fixture
def reactions():
    return pd.DataFrame({
        "REPORT_ID": [101, 101, 101, 102, 103, 999, None, 101],
        "PT_NAME_ENG": [
            "Headache", "Headache", "Nausea",
            "Headache", "Rash", "Rash",
            "Headache", None
        ],
    })


def test_distinct_product_report_counts(drugs):
    result = product_report_counts(drugs, [10, 20])
    assert result == {10: 2, 20: 3}


def test_missing_product_returns_zero(drugs):
    result = product_report_counts(drugs, [99])
    assert result == {99: 0}


def test_suspect_product_counts(drugs):
    result = product_report_counts(drugs, [10, 20], role="Suspect")
    assert result == {10: 1, 20: 2}


def test_distinct_product_reaction_pairs(drugs, reactions):
    result = product_reaction_counts(drugs, reactions, [10, 20])
    assert result == {
        (10, "Headache"): 2,
        (10, "Nausea"): 1,
        (20, "Headache"): 2,
        (20, "Nausea"): 1,
        (20, "Rash"): 1,
    }


def test_reaction_pairs_with_role_filter(drugs, reactions):
    result = product_reaction_counts(
        drugs, reactions, [10, 20], role="Suspect"
    )
    assert result == {
        (10, "Headache"): 1,
        (10, "Nausea"): 1,
        (20, "Headache"): 1,
        (20, "Rash"): 1,
    }


def test_empty_inputs(drugs, reactions):
    assert product_report_counts(drugs.iloc[:0], [10]) == {10: 0}
    assert product_reaction_counts(
        drugs.iloc[:0], reactions.iloc[:0], [10]
    ) == {}


def test_empty_product_selection(drugs, reactions):
    assert product_report_counts(drugs, []) == {}
    assert product_reaction_counts(drugs, reactions, []) == {}
