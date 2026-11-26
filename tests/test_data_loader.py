import pytest
import pandas as pd
from src.data_loader import load_reports, load_drugs, load_reactions, validate_report_ids

REPORTS_PATH = "data/reports.csv"
DRUGS_PATH = "data/report_drugs.csv"
REACTIONS_PATH = "data/reactions.csv"


class TestLoadReports:
    def test_returns_dataframe(self):
        df = load_reports(REPORTS_PATH)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self):
        df = load_reports(REPORTS_PATH)
        assert "REPORT_ID" in df.columns

    def test_no_empty_dataframe(self):
        df = load_reports(REPORTS_PATH)
        assert len(df) > 0


class TestLoadDrugs:
    def test_returns_dataframe(self):
        df = load_drugs(DRUGS_PATH)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self):
        df = load_drugs(DRUGS_PATH)
        assert "REPORT_ID" in df.columns


class TestLoadReactions:
    def test_returns_dataframe(self):
        df = load_reactions(REACTIONS_PATH)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self):
        df = load_reactions(REACTIONS_PATH)
        assert "REPORT_ID" in df.columns


class TestValidateReportIds:
    def test_all_drug_ids_in_reports(self):
        reports = pd.DataFrame({"REPORT_ID": [1, 2, 3]})
        drugs = pd.DataFrame({"REPORT_ID": [1, 2]})
        assert validate_report_ids(reports, drugs) is True

    def test_missing_ids_returns_false(self):
        reports = pd.DataFrame({"REPORT_ID": [1, 2]})
        drugs = pd.DataFrame({"REPORT_ID": [1, 99]})
        assert validate_report_ids(reports, drugs) is False