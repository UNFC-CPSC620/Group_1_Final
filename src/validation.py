def validate_primary_key(df, column):
    keys = df[column]

    missing_count = int(keys.isna().sum())

    valid_keys = keys.dropna()
    duplicate_count = int(
        valid_keys.duplicated(keep=False).sum()
    )

    return {
        "missing_count": missing_count,
        "duplicate_count": duplicate_count,
    }


def validate_report_reference(reports, records):
    report_ids = set(reports["REPORT_ID"].dropna())

    record_ids = records["REPORT_ID"]
    missing_count = int(record_ids.isna().sum())

    valid_record_ids = set(record_ids.dropna())
    orphan_ids = valid_record_ids - report_ids

    return {
        "orphan_ids": orphan_ids,
        "missing_count": missing_count,
    }