"""Streamlit interface for product and reaction comparison."""

import streamlit as st

from src.product_comparison import product_report_counts
from src.reaction_profiles import (
    build_product_catalog,
    build_reaction_profiles,
)
from src.reaction_charts import (
    build_product_comparison_chart,
    build_reaction_profile_chart,
)


def render_product_comparison(drugs, reactions):
    st.header("Product & Reaction Comparison")

    st.caption(
        "These results describe co-reporting patterns, "
        "not causation, incidence or population risk."
    )

    catalog = build_product_catalog(drugs)

    if catalog.empty:
        st.info("No products available in the selected reports.")
        return

    names = {
        pid: f"{name} (ID: {pid:g})"
        for pid, name in zip(
            catalog["DRUG_PRODUCT_ID"],
            catalog["DRUGNAME"],
        )
    }

    selected = st.multiselect(
        "Select up to two health products",
        options=list(names),
        format_func=lambda pid: names[pid],
        max_selections=2,
        key="comparison_products",
    )

    role = st.selectbox(
        "Drug involvement",
        ["All roles", "Suspect", "Concomitant",
         "Vaccine given on same day"],
        key="comparison_role",
    )

    if not selected:
        st.info("Select one or two products to compare.")
        return

    role = None if role == "All roles" else role

    counts = product_report_counts(drugs, selected, role)

    columns = st.columns(len(selected))

    for column, pid in zip(columns, selected):
        column.metric(names[pid], f"{counts[pid]:,}")

    st.plotly_chart(
        build_product_comparison_chart(counts, names)
    )

    profiles = build_reaction_profiles(
        drugs, reactions, selected, role
    )

    if profiles.empty:
        st.info("No matching reaction reports.")
        return

    st.plotly_chart(
        build_reaction_profile_chart(profiles, names)
    )

    table = profiles.copy()
    table["product"] = table["product_id"].map(names)
    table["percentage"] = (
        table["proportion"] * 100
    ).round(2)

    st.dataframe(
        table[[
            "product", "reaction", "report_count",
            "denominator", "percentage"
        ]].rename(columns={
            "product": "Product",
            "reaction": "Reported reaction",
            "report_count": "Distinct reports",
            "denominator": "Product reports",
            "percentage": "Share of product reports (%)",
        }),
        hide_index=True,
    )

    st.caption(
        "Each denominator is the distinct report count "
        "for that product under the selected role. "
        "Percentages may sum to more than 100% because "
        "one report may contain multiple reactions."
    )
