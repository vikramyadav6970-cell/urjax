"""Charger Requirement Estimation Module.

Computes required capacity (kW) and charger counts for a given planning horizon.
Formulation:
  kW_req = Demand_d,T / (24 * u_star)
  N_demand = ceil(kW_req / kW_ref) split by DC/AC
  N_coverage = chargers required to satisfy Lens B spatial access
  N_required = max(N_demand, N_coverage)
  Additional = max(0, N_required - existing)
"""

import math
from typing import Dict


def estimate_charger_requirement(
    forecast_demand_kwh_day: float,
    existing_chargers: int,
    design_utilisation: float = 0.15,
    kw_ref_dc: float = 60.0,
    kw_ref_ac: float = 7.4,
    dc_share: float = 0.60,
    min_coverage_chargers: int = 1,
) -> Dict[str, int | float]:
    """Estimate required charger additions to satisfy future demand and policy coverage.

    Args:
        forecast_demand_kwh_day: Projected daily charging energy demand (kWh/day).
        existing_chargers: Current number of installed public chargers.
        design_utilisation: Target utilisation factor u_star (0.15 default).
        kw_ref_dc: Reference power for DC fast chargers (kW).
        kw_ref_ac: Reference power for AC chargers (kW).
        dc_share: Target share of DC fast chargers (fraction 0-1).
        min_coverage_chargers: Minimum chargers required by spatial coverage benchmark.

    Returns:
        Dictionary with required kW, N_demand, N_required, and additional chargers needed.
    """
    kw_req = forecast_demand_kwh_day / (24.0 * design_utilisation)

    # Blended average power capacity per charger
    blended_kw = (dc_share * kw_ref_dc) + ((1.0 - dc_share) * kw_ref_ac)
    n_demand = math.ceil(kw_req / blended_kw) if blended_kw > 0 else 0

    n_required = max(n_demand, min_coverage_chargers)
    additional = max(0, n_required - existing_chargers)

    n_dc = math.ceil(n_required * dc_share)
    n_ac = n_required - n_dc

    return {
        "required_capacity_kw": round(kw_req, 2),
        "n_demand": n_demand,
        "n_coverage": min_coverage_chargers,
        "n_required": n_required,
        "n_dc": n_dc,
        "n_ac": n_ac,
        "existing_chargers": existing_chargers,
        "additional_needed": additional,
    }
