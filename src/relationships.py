import pandas as pd


def summarize_report_relationships(reports, drugs, reactions):
    result = reports[["REPORT_ID"]].dropna().drop_duplicates().copy()

    drug_counts = drugs.groupby("REPORT_ID").size()
    reaction_counts = reactions.groupby("REPORT_ID").size()

    result["drug_count"] = (
        result["REPORT_ID"]
        .map(drug_counts)
        .fillna(0)
        .astype(int)
    )

    result["reaction_count"] = (
        result["REPORT_ID"]
        .map(reaction_counts)
        .fillna(0)
        .astype(int)
    )

    return result.reset_index(drop=True)