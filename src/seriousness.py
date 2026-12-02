import pandas as pd


def seriousness_summary(reports):
    """Count distinct reports per SERIOUSNESS_ENG value, with proportions."""
    if "REPORT_ID" not in reports.columns:
        raise ValueError("Missing required column 'REPORT_ID'")
    if "SERIOUSNESS_ENG" not in reports.columns:
        raise ValueError("Missing required column 'SERIOUSNESS_ENG'")

    per_report = reports[["REPORT_ID", "SERIOUSNESS_ENG"]].dropna(subset=["REPORT_ID"])
    per_report = per_report.drop_duplicates(subset="REPORT_ID", keep="first")
    denominator = len(per_report)
    if denominator == 0:
        return pd.DataFrame(columns=["category", "report_count", "proportion", "denominator"])

    labels = per_report["SERIOUSNESS_ENG"].astype("string").str.strip()
    labels = labels.mask(labels.isna() | (labels == ""), "Unknown")
    counts = labels.value_counts()

    summary = pd.DataFrame({
        "category": counts.index.astype(object),
        "report_count": counts.to_numpy(dtype="int64"),
    })
    summary["proportion"] = summary["report_count"] / denominator
    summary["denominator"] = denominator

    is_unknown = summary["category"] == "Unknown"
    known = summary[~is_unknown].sort_values(["report_count", "category"], ascending=[False, True])
    return pd.concat([known, summary[is_unknown]], ignore_index=True)


def outcome_summary(reports):
    """Count distinct reports per OUTCOME_ENG value, with proportions."""
    if "REPORT_ID" not in reports.columns:
        raise ValueError("Missing required column 'REPORT_ID'")
    if "OUTCOME_ENG" not in reports.columns:
        raise ValueError("Missing required column 'OUTCOME_ENG'")

    per_report = reports[["REPORT_ID", "OUTCOME_ENG"]].dropna(subset=["REPORT_ID"])
    per_report = per_report.drop_duplicates(subset="REPORT_ID", keep="first")
    denominator = len(per_report)
    if denominator == 0:
        return pd.DataFrame(columns=["category", "report_count", "proportion", "denominator"])

    labels = per_report["OUTCOME_ENG"].astype("string").str.strip()
    labels = labels.mask(labels.isna() | (labels == ""), "Unknown")
    counts = labels.value_counts()

    summary = pd.DataFrame({
        "category": counts.index.astype(object),
        "report_count": counts.to_numpy(dtype="int64"),
    })
    summary["proportion"] = summary["report_count"] / denominator
    summary["denominator"] = denominator

    is_unknown = summary["category"] == "Unknown"
    known = summary[~is_unknown].sort_values(["report_count", "category"], ascending=[False, True])
    return pd.concat([known, summary[is_unknown]], ignore_index=True)