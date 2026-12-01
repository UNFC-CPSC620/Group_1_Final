"""Reusable report filters for the dashboard (US-08, refs #8, #28)."""


def apply_filters(reports, drugs, start=None, end=None, products=None,
                  age_groups=None, genders=None, seriousness=None):
    """Return the reports that satisfy every active filter, one row per REPORT_ID."""
    raise NotImplementedError