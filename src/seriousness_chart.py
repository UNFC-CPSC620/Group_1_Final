"""Seriousness and outcome charts (US-06 / T12, refs #6, #25).

The charts are built from the summaries returned by src/seriousness.py, so
the numbers shown always match the summaries for the same selection. They
return Plotly figures and do not depend on Streamlit.
"""
import pandas as pd
import plotly.graph_objects as go

from src.seriousness import UNKNOWN

KNOWN_COLOUR = "#2E6F9E"
UNKNOWN_COLOUR = "#9AA0A6"
NO_DATA_MESSAGE = "No reports match the current selection."
REQUIRED_COLUMNS = ["category", "report_count", "proportion", "denominator"]


def build_seriousness_chart(summary: pd.DataFrame) -> go.Figure:
    """Bar chart of distinct reports by seriousness (from seriousness_summary)."""
    return build_category_chart(summary, "Report seriousness")


def build_outcome_chart(summary: pd.DataFrame) -> go.Figure:
    """Bar chart of distinct reports by patient outcome (from outcome_summary)."""
    return build_category_chart(summary, "Patient outcome")


def build_category_chart(summary: pd.DataFrame, title: str) -> go.Figure:
    """Horizontal bar chart of a T11 summary.

    - One bar per category, in the summary's order (first at the top,
      'Unknown' last), labelled with the count and the proportion.
    - The title states the denominator: distinct reports in the selection.
    - 'Unknown' gets its own grey colour so it is visible separately.
    - An empty summary returns a figure with a clear no-data message.
    Raises ValueError if a required summary column is missing.
    """
    missing = [column for column in REQUIRED_COLUMNS if column not in summary.columns]
    if missing:
        raise ValueError(f"Missing required summary column(s): {', '.join(missing)}")

    if summary.empty:
        return _no_data_figure(title)

    denominator = int(summary["denominator"].iloc[0])
    labels = [
        f"{count:,} ({proportion:.1%})"
        for count, proportion in zip(summary["report_count"], summary["proportion"])
    ]
    colours = [
        UNKNOWN_COLOUR if category == UNKNOWN else KNOWN_COLOUR
        for category in summary["category"]
    ]

    figure = go.Figure(
        go.Bar(
            x=list(summary["report_count"]),
            y=list(summary["category"]),
            orientation="h",
            text=labels,
            textposition="auto",
            marker={"color": colours},
            customdata=list(summary["proportion"]),
            hovertemplate=(
                "%{y}<br>%{x:,} distinct reports<br>"
                f"%{{customdata:.1%}} of {denominator:,}<extra></extra>"
            ),
        )
    )
    figure.update_layout(
        title={"text": f"{title} – {denominator:,} distinct reports"},
        xaxis={"title": {"text": "Distinct reports"}, "rangemode": "tozero"},
        yaxis={"title": {"text": ""}, "autorange": "reversed", "type": "category"},
        showlegend=False,
    )
    return figure


def _no_data_figure(title: str) -> go.Figure:
    """An empty figure that tells the user there is nothing to show."""
    figure = go.Figure()
    figure.update_layout(
        title={"text": title},
        xaxis={"visible": False},
        yaxis={"visible": False},
        annotations=[{
            "text": NO_DATA_MESSAGE,
            "xref": "paper",
            "yref": "paper",
            "x": 0.5,
            "y": 0.5,
            "showarrow": False,
            "font": {"size": 16},
        }],
    )
    return figure