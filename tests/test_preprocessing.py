import pytest
import pandas as pd
from src.preprocessing import parse_dates, handle_missing, preserve_identifiers


@pytest.fixture
def sample_reports(tmp_path):
    f = tmp_path / "reports.csv"
    f.write_text(
        "REPORT_ID,REPORT_NO,DATINTRECEIVED,AGE_Y\n"
        "1,00123,2020-01-15,45\n"
        "2,00456,,30\n"
        "3,00789,2020-03-10,\n",
        encoding="latin-1"
    )
    return pd.read_csv(str(f), dtype={"REPORT_NO": str}, encoding="latin-1")


class TestParseDates:
    def test_returns_dataframe(self, sample_reports):
        result = parse_dates(sample_reports)
        assert isinstance(result, pd.DataFrame)

    def test_datintreceived_is_datetime(self, sample_reports):
        result = parse_dates(sample_reports)
        assert pd.api.types.is_datetime64_any_dtype(result["DATINTRECEIVED"])

    def test_invalid_dates_become_nat(self, sample_reports):
        result = parse_dates(sample_reports)
        assert result["DATINTRECEIVED"].isna().sum() == 1

    def test_explicit_invalid_string_becomes_nat(self):
        df = pd.DataFrame({
            "REPORT_ID": [1],
            "DATINTRECEIVED": ["NOT_A_DATE"]
        })
        result = parse_dates(df)
        assert pd.isna(result["DATINTRECEIVED"].iloc[0])

    def test_oracle_style_date_parsed_correctly(self):
        df = pd.DataFrame({
            "REPORT_ID": [1],
            "DATINTRECEIVED": ["02-JAN-24"]
        })
        result = parse_dates(df)
        assert result["DATINTRECEIVED"].iloc[0] == pd.Timestamp("2024-01-02")

    def test_parse_dates_idempotent(self, sample_reports):
        first_pass = parse_dates(sample_reports)
        second_pass = parse_dates(first_pass)
        assert pd.api.types.is_datetime64_any_dtype(second_pass["DATINTRECEIVED"])
        pd.testing.assert_series_equal(
            first_pass["DATINTRECEIVED"], second_pass["DATINTRECEIVED"]
        )

    def test_does_not_mutate_input(self, sample_reports):
        original_dtype = sample_reports["DATINTRECEIVED"].dtype
        parse_dates(sample_reports)
        assert sample_reports["DATINTRECEIVED"].dtype == original_dtype

    def test_missing_column_raises_value_error(self):
        df = pd.DataFrame({"REPORT_ID": [1], "AGE_Y": [45]})
        with pytest.raises(ValueError):
            parse_dates(df)


class TestHandleMissing:
    def test_returns_dataframe(self, sample_reports):
        result = handle_missing(sample_reports)
        assert isinstance(result, pd.DataFrame)

    def test_no_rows_dropped(self, sample_reports):
        result = handle_missing(sample_reports)
        assert len(result) == len(sample_reports)

    def test_missing_age_filled(self, sample_reports):
        result = handle_missing(sample_reports)
        assert result["AGE_Y"].isna().sum() == 0

    def test_missing_string_filled_with_unknown(self):
        df = pd.DataFrame({
            "REPORT_ID": [1, 2],
            "DRUG_NAME": ["Aspirin", None]
        })
        result = handle_missing(df)
        assert result["DRUG_NAME"].iloc[1] == "Unknown"

    def test_all_nan_numeric_column_filled_with_zero(self):
        df = pd.DataFrame({
            "REPORT_ID": [1, 2],
            "AGE_Y": [None, None]
        })
        result = handle_missing(df)
        assert result["AGE_Y"].isna().sum() == 0
        assert result["AGE_Y"].iloc[0] == 0

    def test_identifiers_not_modified(self, sample_reports):
        result = handle_missing(sample_reports)
        assert list(result["REPORT_ID"]) == list(sample_reports["REPORT_ID"])
        assert list(result["REPORT_NO"]) == list(sample_reports["REPORT_NO"])

    def test_does_not_mutate_input(self, sample_reports):
        missing_before = sample_reports["AGE_Y"].isna().sum()
        handle_missing(sample_reports)
        assert sample_reports["AGE_Y"].isna().sum() == missing_before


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
        with pytest.raises(ValueError):
            preserve_identifiers(df)


