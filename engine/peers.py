"""Charging Adequacy Framework (CAF) Lens C: Peer Benchmark.

Groups districts into peer classes by population density and night-time lights intensity (tertiles).
Identifies districts falling in the bottom quartile of their peer cohort.
"""

from typing import Dict, List
import numpy as np


def assign_peer_classes(
    densities: List[float],
    nightlights: List[float],
) -> List[str]:
    """Assign districts to 3x3 peer tertile bins (Low/Med/High Density x Low/Med/High NTL).

    Args:
        densities: Population density values (persons/km^2).
        nightlights: Mean VIIRS night light radiance values.

    Returns:
        List of peer cohort labels (e.g., 'D1_N1', 'D3_N3').
    """
    d_tertiles = np.quantile(densities, [1 / 3, 2 / 3])
    n_tertiles = np.quantile(nightlights, [1 / 3, 2 / 3])

    cohorts = []
    for d, n in zip(densities, nightlights):
        d_bin = "D1" if d <= d_tertiles[0] else ("D2" if d <= d_tertiles[1] else "D3")
        n_bin = "N1" if n <= n_tertiles[0] else ("N2" if n <= n_tertiles[1] else "N3")
        cohorts.append(f"{d_bin}_{n_bin}")
    return cohorts


def compute_peer_percentiles(
    values: List[float],
    cohorts: List[str],
) -> List[float]:
    """Compute intra-cohort percentile rank for each district.

    Args:
        values: Metric values (e.g., Adequacy Ratio or Coverage %).
        cohorts: Corresponding cohort label for each item.

    Returns:
        List of percentile ranks (0.0 to 100.0) relative to peers.
    """
    cohort_vals: Dict[str, List[float]] = {}
    for v, c in zip(values, cohorts):
        cohort_vals.setdefault(c, []).append(v)

    percentiles = []
    for v, c in zip(values, cohorts):
        peers = np.array(cohort_vals[c])
        pct = float(np.mean(peers <= v) * 100.0)
        percentiles.append(round(pct, 2))
    return percentiles
