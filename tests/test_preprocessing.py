import numpy as np
import pytest
import pandas as pd
from src.data_loader import load_reports
from src.preprocessing import parse_dates, handle_missing, preserve_identifiers


@pytest.fixture
def sample_reports(tmp_path):
    """Raw DataFrame with dates still as text, used for unit tests."""
    f = tmp_path / "reports.csv"
    f.write_text(
        "REPORT_ID,REPORT_NO,DATINTRECEIVED,AGE_Y,GENDER_ENG\n"
        "1,00123,2020-01-15,45,Female\n"
        "2,00456,,30,\n"
        "3,00789,2020-03-10,,Male\n",
        encoding="latin-1"
    )
    return pd.read_csv(str(f), dtype={"REPORT_NO": str}, encoding="latin-1")


@pytest.fixture
def loader_csv(tmp_path):
    """Synthetic CSV read through the project loader (load_reports)."""
    f = tmp_path / "reports_loader.csv"
    f.write_text(
        "REPORT_ID,REPORT_NO,DATINTRECEIVED,AGE_Y,GENDER_ENG\n"
        "1,00123,2020-01-15,45,Female\n"
        "2,00456,,30,\n"
        "3,00789,2020-03-10,,Male\n",
        encoding="latin-1"
    )
    return str(f)


class TestParseDates:
    def test_returns_dataframe(self, sample_reports):
        result = parse_dates(sample_reports)
        assert isinstance(result, pd.DataFrame)

    def test_datintreceived_is_datetime(self, sample_reports):
        result = parse_dates(sample_reports)
        assert pd.api.types.is_datetime64_any_dtype(result["DATINTRECEIVED"])

    def test_empty_date_becomes_nat(self, sample_reports):
        result = parse_dates(sample_reports)
        assert result["DATINTRECEIVED"].isna().sum() == 1

    def test_explicit_invalid_string_becomes_nat(self):
        df = pd.DataFrame({"REPORT_ID": [1], "DATINTRECEIVED": ["NOT_A_DATE"]})
        result = parse_dates(df)
        assert pd.isna(result["DATINTRECEIVED"].iloc[0])

    def test_oracle_style_date_parsed_correctly(self):
        df = pd.DataFrame({"REPORT_ID": [1], "DATINTRECEIVED": ["02-JAN-24"]})
        result = parse_dates(df)
        assert result["DATINTRECEIVED"].iloc[0] == pd.Timestamp("2024-01-02")

    def test_parse_dates_idempotent(self, sample_reports):
        first_pass = parse_dates(sample_reports)
        second_pass = parse_dates(first_pass)
        pd.testing.assert_series_equal(
            first_pass["DATINTRECEIVED"], second_pass["DATINTRECEIVED"]
        )

    def test_does_not_mutate_input(self, sample_reports):
        original = sample_reports["DATINTRECEIVED"].copy()
        parse_dates(sample_reports)
        pd.testing.assert_series_equal(sample_reports["DATINTRECEIVED"], original)

    def test_missing_column_raises_value_error(self):
        df = pd.DataFrame({"REPORT_ID": [1], "AGE_Y": [45]})
        with pytest.raises(ValueError, match="DATINTRECEIVED"):
            parse_dates(df)


class TestHandleMissing:
    def test_returns_dataframe(self, sample_reports):
        result = handle_missing(sample_reports)
        assert isinstance(result, pd.DataFrame)

    def test_no_rows_dropped(self, sample_reports):
        result = handle_missing(sample_reports)
        assert len(result) == len(sample_reports)

    def test_missing_age_is_preserved(self, sample_reports):
        result = handle_missing(sample_reports)
        assert result["AGE_Y"].isna().sum() == 1
        assert pd.isna(result["AGE_Y"].iloc[2])

    def test_numeric_values_not_imputed(self):
        df = pd.DataFrame({
            "REPORT_ID": [1, 2, 3],
            "AGE_Y": [45.0, np.nan, 70.0],
            "WEIGHT": [np.nan, np.nan, np.nan],
        })
        result = handle_missing(df)
        pd.testing.assert_series_equal(result["AGE_Y"], df["AGE_Y"])
        pd.testing.assert_series_equal(result["WEIGHT"], df["WEIGHT"])

    def test_missing_text_filled_with_unknown(self, sample_reports):
        result = handle_missing(sample_reports)
        assert result["GENDER_ENG"].iloc[1] == "Unknown"
        assert result["GENDER_ENG"].isna().sum() == 0

    def test_text_code_not_converted_to_number(self):
        df = pd.DataFrame({"REPORT_ID": [1, 2, 3], "CODE": ["001", None, "003"]})
        result = handle_missing(df)
        assert result["CODE"].iloc[0] == "001"
        assert result["CODE"].iloc[1] == "Unknown"
        assert result["CODE"].iloc[2] == "003"

    def test_column_types_unchanged(self):
        df = pd.DataFrame({
            "REPORT_ID": [1, 2],
            "AGE_Y": [45.0, np.nan],
            "CODE": ["001", None],
        })
        result = handle_missing(df)
        assert result["AGE_Y"].dtype == df["AGE_Y"].dtype
        assert result["CODE"].dtype == df["CODE"].dtype

    @pytest.mark.parametrize("id_col", [
        "REPORT_ID", "REPORT_DRUG_ID", "REACTION_ID", "DRUG_PRODUCT_ID",
    ])
    def test_numeric_identifier_missing_not_imputed(self, id_col):
        df = pd.DataFrame({id_col: [10.0, np.nan, 30.0]})
        result = handle_missing(df)
        pd.testing.assert_series_equal(result[id_col], df[id_col])

    @pytest.mark.parametrize("id_col", [
        "REPORT_NO", "REPORT_DRUG_ID", "REACTION_ID", "DRUG_PRODUCT_ID",
    ])
    def test_text_identifier_missing_not_filled(self, id_col):
        df = pd.DataFrame({id_col: ["00123", None]})
        result = handle_missing(df)
        assert result[id_col].iloc[0] == "00123"
        assert pd.isna(result[id_col].iloc[1])

    def test_any_column_ending_in_id_is_protected(self):
        df = pd.DataFrame({"REPORT_ID": [1, 2], "LINK_AER_ID": ["A1", None]})
        result = handle_missing(df)
        assert pd.isna(result["LINK_AER_ID"].iloc[1])

    def test_identifiers_not_modified(self, sample_reports):
        result = handle_missing(sample_reports)
        pd.testing.assert_series_equal(result["REPORT_ID"], sample_reports["REPORT_ID"])
        pd.testing.assert_series_equal(result["REPORT_NO"], sample_reports["REPORT_NO"])
        pd.testing.assert_series_equal(
            result["DATINTRECEIVED"], sample_reports["DATINTRECEIVED"]
        )

    def test_does_not_mutate_input(self, sample_reports):
        missing_before = sample_reports["GENDER_ENG"].isna().sum()
        handle_missing(sample_reports)
        assert sample_reports["GENDER_ENG"].isna().sum() == missing_before


class TestPreserveIdentifiers:
    def test_report_no_leading_zeros_preserved(self, sample_reports):
        result = preserve_identifiers(sample_reports)
        assert result["REPORT_NO"].iloc[0] == "00123"

    def test_report_id_unchanged(self, sample_reports):
        result = preserve_identifiers(sample_reports)
        assert list(result["REPORT_ID"]) == [1, 2, 3]

    def test_does_not_mutate_input(self, sample_reports):
        original = sample_reports["REPORT_NO"].copy()
        preserve_identifiers(sample_reports)
        pd.testing.assert_series_equal(sample_reports["REPORT_NO"], original)

    def test_missing_column_raises_value_error(self):
        df = pd.DataFrame({"REPORT_ID": [1], "AGE_Y": [45]})
        with pytest.raises(ValueError, match="REPORT_NO"):
            preserve_identifiers(df)


class TestIntegrationWithLoader:
    def test_leading_zeros_preserved_through_loader(self, loader_csv):
        df = load_reports(loader_csv)
        result = preserve_identifiers(df)
        assert result["REPORT_NO"].iloc[0] == "00123"

    def test_full_pipeline(self, loader_csv):
        df = load_reports(loader_csv)
        df = parse_dates(df)
        df = handle_missing(df)
        df = preserve_identifiers(df)
        assert len(df) == 3
        assert list(df["REPORT_NO"]) == ["00123", "00456", "00789"]
        assert pd.api.types.is_datetime64_any_dtype(df["DATINTRECEIVED"])
        assert df["AGE_Y"].isna().sum() == 1
        assert df["GENDER_ENG"].iloc[1] == "Unknown"