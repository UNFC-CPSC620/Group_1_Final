def product_report_counts(drugs, product_ids, role=None):
    selected = drugs.dropna(
        subset=["REPORT_ID", "DRUG_PRODUCT_ID"]
    )

    selected = selected[
        selected["DRUG_PRODUCT_ID"].isin(product_ids)
    ]

    if role is not None:
        selected = selected[selected["DRUGINVOLV_ENG"] == role]

    counts = selected.groupby("DRUG_PRODUCT_ID")["REPORT_ID"].nunique()

    return {
        product_id: int(counts.get(product_id, 0))
        for product_id in product_ids
    }


def product_reaction_counts(drugs, reactions, product_ids, role=None):
    selected = drugs.dropna(
        subset=["REPORT_ID", "DRUG_PRODUCT_ID"]
    )

    selected = selected[
        selected["DRUG_PRODUCT_ID"].isin(product_ids)
    ]

    if role is not None:
        selected = selected[selected["DRUGINVOLV_ENG"] == role]

    selected = selected[
        ["REPORT_ID", "DRUG_PRODUCT_ID"]
    ].drop_duplicates()

    valid_reactions = reactions[
        ["REPORT_ID", "PT_NAME_ENG"]
    ].dropna().drop_duplicates()

    pairs = selected.merge(
        valid_reactions, on="REPORT_ID", how="inner"
    )

    counts = pairs.groupby(
        ["DRUG_PRODUCT_ID", "PT_NAME_ENG"]
    )["REPORT_ID"].nunique()

    return {
        key: int(value)
        for key, value in counts.items()
    }
