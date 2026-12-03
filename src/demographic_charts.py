import pandas as pd
import plotly.graph_objects as go

from src.demographics import AGE_GROUP_ORDER


def _build_report_count_chart(
    summary: pd.DataFrame,
    category_column: str,
    category_label: str,
    title: str,
) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        title=title,
        xaxis_title=category_label,
        yaxis_title="Distinct adverse reaction reports",
        yaxis_rangemode="tozero",
    )

    if summary.empty:
        fig.add_annotation(
            text="No reports for the selected filters.",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )
        return fig

    fig.add_bar(
        x=summary[category_column].tolist(),
        y=summary["report_count"].tolist(),
    )
    fig.update_xaxes(type="category")
    return fig


def build_age_group_chart(summary: pd.DataFrame) -> go.Figure:
    """Plot distinct report counts from the age-group summary."""
    fig = _build_report_count_chart(
        summary, "age_group", "Age group", "Submitted reports by age group"
    )
    fig.update_xaxes(categoryorder="array", categoryarray=AGE_GROUP_ORDER)
    return fig


def build_recorded_gender_chart(summary: pd.DataFrame) -> go.Figure:
    """Plot distinct report counts from the recorded-gender summary."""
    return _build_report_count_chart(
        summary,
        "recorded_gender",
        "Recorded gender",
        "Submitted reports by recorded gender",
    )