import pytest
import pandas as pd
from src.data_loader import load_reports, load_drugs, load_reactions, validate_report_ids


@pytest.fixture
def reports_csv(tmp_path):
    f = tmp_path / "reports.csv"
    f.write_text(
        "REPORT_ID,REPORT_NO,DATINTRECEIVED,AGE\n"
        "1,00123,2020-01-01,45\n"
        "2,00456,2020-02-01,30\n"
        "3,00789,2020-03-01,60\n",
        encoding="latin-1"
    )
    return str(f)


@pytest.fixture
def drugs_csv(tmp_path):
    f = tmp_path / "report_drugs.csv"
    f.write_text(
        "REPORT_ID,DRUG_NAME\n1,Aspirin\n2,Ibuprofen\n",
        encoding="latin-1"
    )
    return str(f)


@pytest.fixture
def reactions_csv(tmp_path):
    f = tmp_path / "reactions.csv"
    f.write_text(
        "REPORT_ID,REACTION\n1,Nausea\n2,Headache\n",
        encoding="latin-1"
    )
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

    def test_datintreceived_is_datetime(self, reports_csv):
        df = load_reports(reports_csv)
        assert pd.api.types.is_datetime64_any_dtype(df["DATINTRECEIVED"])

    def test_report_no_preserves_leading_zeros(self, reports_csv):
        df = load_reports(reports_csv)
        assert df["REPORT_NO"].iloc[0] == "00123"

    def test_loads_accented_characters(self, tmp_path):
        f = tmp_path / "reports.csv"
        f.write_bytes(
            "REPORT_ID,REPORT_NO,DATINTRECEIVED,DRUG_NAME\n1,00123,2020-01-01,Pénicilline\n".encode("latin-1")
        )
        df = load_reports(str(f))
        assert "Pénicilline" in df["DRUG_NAME"].values


class TestLoadReportsErrors:
    def test_file_not_found_raises_error(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_reports(str(tmp_path / "nonexistent.csv"))

    def test_missing_report_id_raises_value_error(self, tmp_path):
        f = tmp_path / "bad.csv"
        f.write_text("DATINTRECEIVED,AGE\n2020-01-01,45\n", encoding="latin-1")
        with pytest.raises(ValueError, match="REPORT_ID"):
            load_reports(str(f))

    def test_missing_datintreceived_raises_value_error(self, tmp_path):
        f = tmp_path / "bad.csv"
        f.write_text("REPORT_ID,REPORT_NO\n1,00123\n", encoding="latin-1")
        with pytest.raises(ValueError, match="DATINTRECEIVED"):
            load_reports(str(f))

    def test_empty_file_raises_value_error(self, tmp_path):
        f = tmp_path / "empty.csv"
        f.write_text("REPORT_ID,REPORT_NO,DATINTRECEIVED\n", encoding="latin-1")
        with pytest.raises(ValueError):
            load_reports(str(f))

    def test_duplicate_report_id_raises_value_error(self, tmp_path):
        f = tmp_path / "dupes.csv"
        f.write_text(
            "REPORT_ID,REPORT_NO,DATINTRECEIVED\n1,00123,2020-01-01\n1,00456,2020-02-01\n",
            encoding="latin-1"
        )
        with pytest.raises(ValueError):
            load_reports(str(f))


class TestLoadDrugs:
    def test_returns_dataframe(self, drugs_csv):
        df = load_drugs(drugs_csv)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self, drugs_csv):
        df = load_drugs(drugs_csv)
        assert "REPORT_ID" in df.columns

    def test_loads_accented_characters(self, tmp_path):
        f = tmp_path / "report_drugs.csv"
        f.write_bytes("REPORT_ID,DRUG_NAME\n1,Pénicilline\n".encode("latin-1"))
        df = load_drugs(str(f))
        assert "Pénicilline" in df["DRUG_NAME"].values


class TestLoadDrugsErrors:
    def test_file_not_found_raises_error(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_drugs(str(tmp_path / "nonexistent.csv"))

    def test_missing_report_id_raises_value_error(self, tmp_path):
        f = tmp_path / "bad.csv"
        f.write_text("DRUG_NAME\nAspirin\n", encoding="latin-1")
        with pytest.raises(ValueError, match="REPORT_ID"):
            load_drugs(str(f))

    def test_empty_file_raises_value_error(self, tmp_path):
        f = tmp_path / "empty.csv"
        f.write_text("REPORT_ID,DRUG_NAME\n", encoding="latin-1")
        with pytest.raises(ValueError):
            load_drugs(str(f))


class TestLoadReactions:
    def test_returns_dataframe(self, reactions_csv):
        df = load_reactions(reactions_csv)
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self, reactions_csv):
        df = load_reactions(reactions_csv)
        assert "REPORT_ID" in df.columns

    def test_loads_accented_characters(self, tmp_path):
        f = tmp_path / "reactions.csv"
        f.write_bytes("REPORT_ID,REACTION\n1,Diarrhée\n".encode("latin-1"))
        df = load_reactions(str(f))
        assert "Diarrhée" in df["REACTION"].values


class TestLoadReactionsErrors:
    def test_file_not_found_raises_error(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_reactions(str(tmp_path / "nonexistent.csv"))

    def test_missing_report_id_raises_value_error(self, tmp_path):
        f = tmp_path / "bad.csv"
        f.write_text("REACTION\nNausea\n", encoding="latin-1")
        with pytest.raises(ValueError, match="REPORT_ID"):
            load_reactions(str(f))

    def test_empty_file_raises_value_error(self, tmp_path):
        f = tmp_path / "empty.csv"
        f.write_text("REPORT_ID,REACTION\n", encoding="latin-1")
        with pytest.raises(ValueError):
            load_reactions(str(f))


class TestValidateReportIds:
    def test_all_drug_ids_in_reports(self, reports_csv, drugs_csv):
        reports = load_reports(reports_csv)
        drugs = load_drugs(drugs_csv)
        assert validate_report_ids(reports, drugs) is True

    def test_missing_ids_returns_false(self, reports_csv):
        reports = load_reports(reports_csv)
        orphan = pd.DataFrame({"REPORT_ID": [999]})
        assert validate_report_ids(reports, orphan) is False

    def test_empty_other_returns_true(self, reports_csv):
        reports = load_reports(reports_csv)
        empty = pd.DataFrame({"REPORT_ID": []})
        assert validate_report_ids(reports, empty) is True

    def test_empty_reports_returns_false(self):
        reports = pd.DataFrame({"REPORT_ID": []})
        other = pd.DataFrame({"REPORT_ID": [1]})
        assert validate_report_ids(reports, other) is False


class TestIntegration:
    def test_leading_zeros_preserved_through_loader(self, tmp_path):
        f = tmp_path / "reports.csv"
        f.write_text(
            "REPORT_ID,REPORT_NO,DATINTRECEIVED,AGE_Y\n"
            "1,00123,2020-01-15,45\n",
            encoding="latin-1"
        )
        df = load_reports(str(f))
        assert df["REPORT_NO"].iloc[0] == "00123"