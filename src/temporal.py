import pandas as pd


def monthly_report_counts(reports, start_month, end_month):
    dates = reports["DATINTRECEIVED"]
    if not pd.api.types.is_datetime64_any_dtype(dates):
        dates = pd.to_datetime(dates, format="%d-%b-%y", errors="coerce")

    excluded_dates = int(dates.isna().sum())
    months = pd.period_range(start=start_month, end=end_month, freq="M")

    counts = (
        reports["REPORT_ID"]
        .groupby(dates.dt.to_period("M"))
        .nunique()
        .reindex(months, fill_value=0)
    )

    monthly_counts = pd.DataFrame(
        {"month": months.astype(str), "report_count": counts.to_numpy()}
    )
    return monthly_counts, excluded_dates