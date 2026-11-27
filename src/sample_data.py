"""Synthetic sample data for building the dashboard without the real CSV files (US-04, refs #4, #20)."""

import pandas as pd


def load_sample_data():
    """Return small synthetic reports, drugs and reactions tables linked by REPORT_ID.

    One report can have several drug and reaction records, like the real dataset.
    """
    reports = pd.DataFrame({
        "REPORT_ID": [101, 102, 103, 104, 105, 106],
        "DATINTRECEIVED": pd.to_datetime([
            "2024-01-15", "2024-03-02", "2024-06-10",
            "2024-11-20", "2025-02-05", "2025-08-30",
        ]),
    })
    drugs = pd.DataFrame({
        "REPORT_DRUG_ID": [1, 2, 3, 4, 5, 6, 7, 8, 9],
        "REPORT_ID": [101, 101, 101, 102, 103, 104, 104, 105, 106],
        "DRUGNAME": ["A", "B", "C", "A", "D", "B", "E", "A", "C"],
    })
    reactions = pd.DataFrame({
        "REACTION_ID": [11, 12, 13, 14, 15, 16, 17],
        "REPORT_ID": [101, 101, 102, 103, 104, 105, 106],
        "PT_NAME_ENG": ["Nausea", "Headache", "Rash", "Fatigue", "Nausea", "Dizziness", "Rash"],
    })
    return reports, drugs, reactions