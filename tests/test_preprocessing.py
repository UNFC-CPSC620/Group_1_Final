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
        "3,00789,2020-03-10,\n"
    )
    return pd.read_csv(str(f), dtype={"REPORT_NO": str})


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


class TestPreserveIdentifiers:
    def test_report_no_leading_zeros_preserved(self, sample_reports):
        result = preserve_identifiers(sample_reports)
        assert result["REPORT_NO"].iloc[0] == "00123"

    def test_report_id_unchanged(self, sample_reports):
        result = preserve_identifiers(sample_reports)
        assert list(result["REPORT_ID"]) == [1, 2, 3]