import pandas as pd

from src.temporal import monthly_report_counts


def test_counts_distinct_reports_by_month():
    reports = pd.DataFrame(
        {
            "REPORT_ID": [103, 101, 101, 102, 104, 105],
            "DATINTRECEIVED": [
                "01-MAR-24",
                "02-JAN-24",
                "02-JAN-24",
                "31-JAN-24",
                None,
                "invalid-date",
            ],
        }
    )

    monthly_counts, excluded_dates = monthly_report_counts(
        reports, start_month="2024-01", end_month="2024-03"
    )

    assert list(monthly_counts.itertuples(index=False, name=None)) == [
        ("2024-01", 2),
        ("2024-02", 0),
        ("2024-03", 1),
    ]
    assert excluded_dates == 2