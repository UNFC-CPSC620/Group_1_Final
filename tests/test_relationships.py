import pandas as pd

from src.relationships import summarize_report_relationships


def test_single_report_with_multiple_drugs_and_reactions():
    reports = pd.DataFrame({"REPORT_ID": [101]})
    drugs = pd.DataFrame({"REPORT_ID": [101, 101]})
    reactions = pd.DataFrame({"REPORT_ID": [101, 101, 101]})

    result = summarize_report_relationships(
        reports, drugs, reactions
    )

    assert len(result) == 1
    assert result.iloc[0]["drug_count"] == 2
    assert result.iloc[0]["reaction_count"] == 3


def test_multiple_distinct_reports():
    reports = pd.DataFrame({"REPORT_ID": [101, 102]})
    drugs = pd.DataFrame({"REPORT_ID": [101, 101, 102]})
    reactions = pd.DataFrame({"REPORT_ID": [101, 102, 102]})

    result = summarize_report_relationships(
        reports, drugs, reactions
    ).set_index("REPORT_ID")

    assert len(result) == 2
    assert result.loc[101, "drug_count"] == 2
    assert result.loc[102, "reaction_count"] == 2


def test_duplicate_report_ids():
    reports = pd.DataFrame({"REPORT_ID": [101, 101]})
    drugs = pd.DataFrame({"REPORT_ID": [101]})
    reactions = pd.DataFrame({"REPORT_ID": [101]})

    result = summarize_report_relationships(
        reports, drugs, reactions
    )

    assert len(result) == 1


def test_report_without_related_records():
    reports = pd.DataFrame({"REPORT_ID": [101]})
    drugs = pd.DataFrame({"REPORT_ID": []})
    reactions = pd.DataFrame({"REPORT_ID": []})

    result = summarize_report_relationships(
        reports, drugs, reactions
    )

    assert len(result) == 1
    assert result.iloc[0]["drug_count"] == 0
    assert result.iloc[0]["reaction_count"] == 0


def test_orphan_records_are_excluded():
    reports = pd.DataFrame({"REPORT_ID": [101]})
    drugs = pd.DataFrame({"REPORT_ID": [101, 999]})
    reactions = pd.DataFrame({"REPORT_ID": [101, 999]})

    result = summarize_report_relationships(
        reports, drugs, reactions
    )

    assert set(result["REPORT_ID"]) == {101}
    assert result["drug_count"].sum() == 1
    assert result["reaction_count"].sum() == 1


def test_empty_reports():
    reports = pd.DataFrame({"REPORT_ID": []})
    drugs = pd.DataFrame({"REPORT_ID": [101]})
    reactions = pd.DataFrame({"REPORT_ID": [101]})

    result = summarize_report_relationships(
        reports, drugs, reactions
    )

    assert result.empty
    assert list(result.columns) == [
        "REPORT_ID", "drug_count", "reaction_count"
    ]