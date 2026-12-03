"""Visualizations for product and reaction comparisons."""

import plotly.express as px
import plotly.graph_objects as go


def build_product_comparison_chart(counts, product_names):
    """Compare distinct report counts for selected products."""
    fig = go.Figure(go.Bar(
        x=[product_names.get(pid, str(pid)) for pid in counts],
        y=list(counts.values()),
        text=list(counts.values()),
        textposition="auto",
    ))

    fig.update_layout(
        title="Distinct reports by product",
        xaxis_title="Health product",
        yaxis_title="Distinct reports",
        yaxis_rangemode="tozero",
    )

    return fig


def build_reaction_profile_chart(profiles, product_names, top_n=10):
    """Display the most frequently co-reported reactions."""
    if profiles.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No matching reaction reports",
            showarrow=False,
        )
        return fig

    data = (
        profiles.sort_values(
            ["report_count", "reaction"],
            ascending=[False, True],
        )
        .groupby("product_id", sort=False)
        .head(top_n)
        .copy()
    )

    data["product"] = data["product_id"].map(
        lambda pid: product_names.get(pid, str(pid))
    )

    data["percentage"] = data["proportion"] * 100

    fig = px.bar(
        data,
        x="report_count",
        y="reaction",
        color="product",
        orientation="h",
        barmode="group",
        hover_data={
            "denominator": True,
            "percentage": ":.2f",
            "report_count": True,
        },
        labels={
            "report_count": "Distinct reports",
            "reaction": "Reported reaction",
            "product": "Health product",
            "denominator": "Product reports",
            "percentage": "Share of product reports (%)",
        },
        title="Most frequently co-reported reactions",
    )

    fig.update_layout(
        yaxis_autorange="reversed",
        xaxis_rangemode="tozero",
        height=650,
        legend_title="Product",
    )

    return fig
