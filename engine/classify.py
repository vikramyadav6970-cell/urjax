"""Integrated Gap Classification Matrix.

Combines Lens A band and Lens B spatial compliance into a robust, non-black-box classification.
Classes: Critical, Underserved, Watch, Adequate, Surplus, Low-demand.
"""

from typing import Optional


def determine_gap_class(
    lens_a_band: str,
    urban_coverage_pct: float,
    rural_coverage_pct: float,
    peer_percentile: Optional[float] = None,
) -> str:
    """Classify district gap status using transparent rule matrix.

    Args:
        lens_a_band: Adequacy band from Lens A ('Critical', 'Deficient', 'Adequate', 'Surplus', 'Low-demand').
        urban_coverage_pct: Population coverage percentage in urban zones.
        rural_coverage_pct: Population coverage percentage in rural zones.
        peer_percentile: Optional percentile relative to peer cohort (0-100).

    Returns:
        Gap classification: 'Critical', 'Underserved', 'Watch', 'Adequate', 'Surplus', 'Low-demand'.
    """
    if lens_a_band == "Low-demand":
        # Low demand with zero coverage should still be flagged under Lens B
        if urban_coverage_pct < 20.0 and rural_coverage_pct < 20.0:
            return "Watch"
        return "Low-demand"

    # Rule: worst of Lens A band and Lens B coverage
    spatial_critical = (urban_coverage_pct < 30.0) or (rural_coverage_pct < 10.0)
    spatial_deficient = (urban_coverage_pct < 60.0) or (rural_coverage_pct < 30.0)

    if lens_a_band == "Critical" or spatial_critical:
        return "Critical"
    elif lens_a_band == "Deficient" or spatial_deficient:
        return "Underserved"
    elif lens_a_band == "Adequate":
        if peer_percentile is not None and peer_percentile < 25.0:
            return "Watch"
        return "Adequate"
    elif lens_a_band == "Surplus":
        return "Surplus"

    return "Watch"
