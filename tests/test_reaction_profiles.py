import pandas as pd
import pytest

from src.reaction_profiles import (
    build_product_catalog,
    build_reaction_profiles,
)


@pytest.fixture
def drugs():
    return pd.DataFrame({
        "REPORT_ID": [1, 1, 2, 3, 3, 4],
        "DRUG_PRODUCT_ID": [10, 10, 10, 20, 20, 10],
        "DRUGNAME": ["Product A", "Product A", "Product A",
                     "Product B", "Product B", "Product A"],
        "DRUGINVOLV_ENG": ["Suspect", "Suspect", "Suspect",
                           "Suspect", "Suspect", "Concomitant"],
    })


@pytest.fixture
def reactions():
    return pd.DataFrame({
        "REPORT_ID": [1, 1, 1, 2, 3, 4],
        "PT_NAME_ENG": [
            "Headache", "Headache", "Nausea",
            "Headache", "Rash", "Rash"
        ],
    })


def test_catalog_contains_unique_products(drugs):
    catalog = build_product_catalog(drugs)
    assert len(catalog) == 2
    assert catalog["DRUG_PRODUCT_ID"].is_unique


def test_catalog_handles_missing_and_multiple_names():
    data = pd.DataFrame({
        "DRUG_PRODUCT_ID": [10, 10, 20, None],
        "DRUGNAME": ["Zeta", "Alpha", None, "Invalid"],
    })

    catalog = build_product_catalog(data)
    names = dict(zip(
        catalog["DRUG_PRODUCT_ID"], catalog["DRUGNAME"]
    ))

    assert names == {10: "Alpha", 20: "Unknown"}


def test_profile_distinct_counts(drugs, reactions):
    result = build_reaction_profiles(
        drugs, reactions, [10, 20]
    )

    row = result[
        (result["product_id"] == 10) &
        (result["reaction"] == "Headache")
    ].iloc[0]

    assert row["report_count"] == 2
    assert row["denominator"] == 3
    assert row["proportion"] == pytest.approx(2 / 3)


def test_role_specific_denominator(drugs, reactions):
    result = build_reaction_profiles(
        drugs, reactions, [10], role="Suspect"
    )

    assert result["denominator"].eq(2).all()

    row = result[result["reaction"] == "Headache"].iloc[0]

    assert row["report_count"] == 2
    assert row["proportion"] == 1.0
    assert "Rash" not in result["reaction"].values


def test_empty_selection(drugs, reactions):
    result = build_reaction_profiles(drugs, reactions, [])

    assert result.empty
    assert list(result.columns) == [
        "product_id", "reaction", "report_count",
        "denominator", "proportion"
    ]


def test_unknown_product(drugs, reactions):
    result = build_reaction_profiles(drugs, reactions, [999])
    assert result.empty


def test_proportions_within_valid_range(drugs, reactions):
    result = build_reaction_profiles(drugs, reactions, [10, 20])
    assert result["proportion"].between(0, 1).all()
