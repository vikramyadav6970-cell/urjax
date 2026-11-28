"""Charging Adequacy Framework (CAF) Lens B: Spatial Access.

B1: Share of population within r_urban (3 km) in urban pixels, and r_rural (25 km) in rural pixels.
B2: Highway chainage gaps (>25 km and >100 km).
"""

from typing import Dict, List


def evaluate_population_coverage(
    covered_urban_pop: float,
    total_urban_pop: float,
    covered_rural_pop: float,
    total_rural_pop: float,
) -> Dict[str, float]:
    """Calculate population coverage shares for urban and rural domains.

    Args:
        covered_urban_pop: Urban population residing within r_urban of a public charger.
        total_urban_pop: Total urban population in the analysis unit.
        covered_rural_pop: Rural population residing within r_rural of a public charger.
        total_rural_pop: Total rural population in the analysis unit.

    Returns:
        Dictionary with urban_coverage_pct, rural_coverage_pct, total_coverage_pct.
    """
    u_pct = (covered_urban_pop / total_urban_pop * 100.0) if total_urban_pop > 0 else 100.0
    r_pct = (covered_rural_pop / total_rural_pop * 100.0) if total_rural_pop > 0 else 100.0
    tot_pop = total_urban_pop + total_rural_pop
    tot_cov = covered_urban_pop + covered_rural_pop
    tot_pct = (tot_cov / tot_pop * 100.0) if tot_pop > 0 else 100.0

    return {
        "urban_coverage_pct": round(u_pct, 2),
        "rural_coverage_pct": round(r_pct, 2),
        "total_coverage_pct": round(tot_pct, 2),
    }


def flag_highway_gaps(
    segment_distances_km: List[float],
    threshold_standard_km: float = 25.0,
    threshold_heavyduty_km: float = 100.0,
) -> Dict[str, int]:
    """Flag highway segments violating MoP 2022 corridor gap standards.

    Args:
        segment_distances_km: Distance along corridor to nearest charger for each segment (km).
        threshold_standard_km: Standard threshold (25 km).
        threshold_heavyduty_km: Heavy-duty DC fast threshold (100 km).

    Returns:
        Dictionary counting standard_gap_violations and heavyduty_gap_violations.
    """
    standard_violations = sum(1 for d in segment_distances_km if d > threshold_standard_km)
    heavyduty_violations = sum(1 for d in segment_distances_km if d > threshold_heavyduty_km)

    return {
        "total_segments": len(segment_distances_km),
        "standard_gap_violations": standard_violations,
        "heavyduty_gap_violations": heavyduty_violations,
    }
