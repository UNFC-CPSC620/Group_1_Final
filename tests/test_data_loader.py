import pytest
import pandas as pd
from src.data_loader import load_reports, load_drugs, load_reactions, validate_report_ids


@pytest.fixture
def reports_csv(tmp_path):
    f = tmp_path / "reports.csv"
    f.write_text("REPORT_ID,DATE,AGE\n1,2020-01-01,45\n2,2020-02-01,30\n3,2020-03-01,60\n")
    return str(f)


@pytest.fixture
def drugs_csv(tmp_path):
    f = tmp_path / "report_drugs.csv"
    f.write_text("REPORT_ID,DRUG_NAME\n1,Aspirin\n2,Ibuprofen\n")
    return str(f)


@pytest.fixture
def reactions_csv(tmp_path):
    f = tmp_path / "reactions.csv"
    f.write_text("REPORT_ID,REACTION\n1,Nausea\n2,Headache\n")
    return str(f)


class TestLoadReports:
    def test_returns_dataframe(self, reports_csv):
        df = load_reports(reports_csv)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self, reports_csv):
        df = load_reports(reports_csv)
        assert "REPORT_ID" in df.columns

    def test_no_empty_dataframe(self, reports_csv):
        df = load_reports(reports_csv)
        assert len(df) > 0


class TestLoadDrugs:
    def test_returns_dataframe(self, drugs_csv):
        df = load_drugs(drugs_csv)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self, drugs_csv):
        df = load_drugs(drugs_csv)
        assert "REPORT_ID" in df.columns


class TestLoadReactions:
    def test_returns_dataframe(self, reactions_csv):
        df = load_reactions(reactions_csv)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self, reactions_csv):
        df = load_reactions(reactions_csv)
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