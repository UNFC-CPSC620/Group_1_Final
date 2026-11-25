import pandas as pd

from src.validation import (
    validate_primary_key,
    validate_report_reference,
)


def test_valid_primary_key():
    reports = pd.DataFrame({
        "REPORT_ID": [101, 102, 103]
    })

    result = validate_primary_key(reports, "REPORT_ID")

    assert result["missing_count"] == 0
    assert result["duplicate_count"] == 0


def test_duplicate_primary_key():
    reports = pd.DataFrame({
        "REPORT_ID": [101, 101, 103]
    })

    result = validate_primary_key(reports, "REPORT_ID")

    assert result["duplicate_count"] == 2


def test_missing_primary_key():
    reports = pd.DataFrame({
        "REPORT_ID": [101, None, 103]
    })

    result = validate_primary_key(reports, "REPORT_ID")

    assert result["missing_count"] == 1


def test_valid_report_relationship():
    reports = pd.DataFrame({
        "REPORT_ID": [101, 102, 103]
    })

    drugs = pd.DataFrame({
        "REPORT_ID": [101, 102, 102]
    })

    result = validate_report_reference(reports, drugs)

    assert result["orphan_ids"] == set()
    assert result["missing_count"] == 0


def test_orphan_report_relationship():
    reports = pd.DataFrame({
        "REPORT_ID": [101, 102, 103]
    })

    drugs = pd.DataFrame({
        "REPORT_ID": [101, 102, 999]
    })

    result = validate_report_reference(reports, drugs)

    assert result["orphan_ids"] == {999}


def test_missing_foreign_key():
    reports = pd.DataFrame({
        "REPORT_ID": [101, 102, 103]
    })

    drugs = pd.DataFrame({
        "REPORT_ID": [101, None]
    })

    result = validate_report_reference(reports, drugs)

    assert result["missing_count"] == 1