import plotly.express as px


def build_monthly_report_chart(monthly_counts):
    """Build a line chart from the output of monthly_report_counts."""
    ordered_counts = monthly_counts.sort_values("month")

    figure = px.line(
        ordered_counts,
        x="month",
        y="report_count",
        markers=True,
        title="Monthly Reports by Initial Receipt Date",
        labels={"month": "Month", "report_count": "Distinct reports"},
    )
    figure.update_xaxes(type="category")
    figure.update_yaxes(rangemode="tozero")
    return figure