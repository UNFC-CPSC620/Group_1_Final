import pandas as pd


def monthly_report_counts(reports, start_month, end_month):
    dates = pd.to_datetime(
        reports["DATINTRECEIVED"], format="%d-%b-%y", errors="coerce"
    )
    if pd.api.types.is_datetime64_any_dtype(reports["DATINTRECEIVED"]):
        dates = reports["DATINTRECEIVED"]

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
