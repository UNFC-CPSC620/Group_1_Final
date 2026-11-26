"""KPI functions for the interactive overview dashboard (US-04, refs #4, #19)."""


def summary_kpis(reports, drugs, reactions, start=None, end=None, date_col="DATINTRECEIVED"):
    """Return distinct report counts and drug/reaction record counts.

    Drug and reaction records are counted only for reports inside the
    selected period, so related tables never inflate the report count.
    """
    raise NotImplementedError