"""Product catalog and report-level reaction profiles."""

import pandas as pd

from src.product_comparison import (
    product_report_counts,
    product_reaction_counts,
)


def build_product_catalog(drugs):
    """Return unique product IDs with representative names."""
    valid = drugs[
        ["DRUG_PRODUCT_ID", "DRUGNAME"]
    ].dropna(subset=["DRUG_PRODUCT_ID"]).copy()

    valid["DRUGNAME"] = (
        valid["DRUGNAME"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
    )

    catalog = (
        valid.sort_values("DRUGNAME")
        .drop_duplicates("DRUG_PRODUCT_ID")
        .reset_index(drop=True)
    )

    return catalog


def build_reaction_profiles(drugs, reactions, product_ids, role=None):
    """Return distinct counts and explicit product-level denominators."""
    denominators = product_report_counts(
        drugs, product_ids, role
    )

    counts = product_reaction_counts(
        drugs, reactions, product_ids, role
    )

    rows = []

    for (product_id, reaction), count in counts.items():
        denominator = denominators[product_id]

        rows.append({
            "product_id": product_id,
            "reaction": reaction,
            "report_count": count,
            "denominator": denominator,
            "proportion": count / denominator if denominator else 0.0,
        })

    result = pd.DataFrame(
        rows,
        columns=[
            "product_id",
            "reaction",
            "report_count",
            "denominator",
            "proportion",
        ],
    )

    return result.sort_values(
        ["product_id", "report_count", "reaction"],
        ascending=[True, False, True],
    ).reset_index(drop=True)
