"""RED tests for US-04 / T07 summary KPI functions (refs #4, #19)."""

import pandas as pd
import pytest

from src.overview import summary_kpis


@pytest.fixture
def reports():
    return pd.DataFrame({
        "REPORT_ID": [101, 102, 103],
        "DATINTRECEIVED": pd.to_datetime(["2024-01-15", "2024-06-10", "2025-03-05"]),
    })


@pytest.fixture
def drugs():
    # One report can list several products: report 101 has three drug records.
    return pd.DataFrame({
        "REPORT_DRUG_ID": [1, 2, 3, 4, 5],
        "REPORT_ID": [101, 101, 101, 102, 103],
        "DRUGNAME": ["A", "B", "C", "A", "D"],
    })


@pytest.fixture
def reactions():
    return pd.DataFrame({
        "REACTION_ID": [11, 12, 13, 14],
        "REPORT_ID": [101, 101, 102, 103],
        "PT_NAME_ENG": ["Nausea", "Headache", "Rash", "Fatigue"],
    })


def test_counts_distinct_reports_and_related_records(reports, drugs, reactions):
    kpis = summary_kpis(reports, drugs, reactions)
    assert kpis == {"reports": 3, "drug_records": 5, "reaction_records": 4}


def test_duplicate_report_rows_are_counted_once(reports, drugs, reactions):
    duplicated = pd.concat([reports, reports.iloc[[0]]], ignore_index=True)
    kpis = summary_kpis(duplicated, drugs, reactions)
    assert kpis["reports"] == 3


def test_period_filter_limits_all_kpis(reports, drugs, reactions):
    kpis = summary_kpis(reports, drugs, reactions, start="2024-01-01", end="2024-12-31")
    assert kpis == {"reports": 2, "drug_records": 4, "reaction_records": 3}


def test_period_without_reports_returns_zeros(reports, drugs, reactions):
    kpis = summary_kpis(reports, drugs, reactions, start="2026-01-01", end="2026-12-31")
    assert kpis == {"reports": 0, "drug_records": 0, "reaction_records": 0}


def test_empty_datasets_return_zeros():
    empty_reports = pd.DataFrame({"REPORT_ID": [], "DATINTRECEIVED": pd.to_datetime([])})
    empty_drugs = pd.DataFrame({"REPORT_DRUG_ID": [], "REPORT_ID": []})
    empty_reactions = pd.DataFrame({"REACTION_ID": [], "REPORT_ID": []})
    kpis = summary_kpis(empty_reports, empty_drugs, empty_reactions)
    assert kpis == {"reports": 0, "drug_records": 0, "reaction_records": 0}

def test_missing_report_ids_are_ignored():
    reports = pd.DataFrame({
        "REPORT_ID": [101, None],
        "DATINTRECEIVED": pd.to_datetime(["2024-01-15", "2024-02-10"]),
    })
    drugs = pd.DataFrame({"REPORT_DRUG_ID": [1, 2], "REPORT_ID": [101, None]})
    reactions = pd.DataFrame({"REACTION_ID": [11, 12], "REPORT_ID": [101, None]})
    kpis = summary_kpis(reports, drugs, reactions)
    assert kpis == {"reports": 1, "drug_records": 1, "reaction_records": 1}