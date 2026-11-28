"""Charging Adequacy Framework (CAF) Lens A: Capacity Adequacy.

Formulation:
  Demand_d (kWh/day, public) = sum_c ( N[c, d] * e[c] * s[c] )
  Supply_d (kWh/day) = sum_i ( kW_i * 24 * u_star )
  AR_d = Supply_d / Demand_d

Bands:
  Critical: AR < 0.25
  Deficient: 0.25 <= AR < 0.75
  Adequate: 0.75 <= AR <= 2.00
  Surplus: AR > 2.00
  Low-demand: If Demand_d < min_demand_floor_kwh
"""

from typing import Dict, Tuple


def calculate_daily_demand_kwh(
    fleet_stock: Dict[str, float],
    daily_energy_kwh: Dict[str, float],
    public_share: Dict[str, float],
) -> float:
    """Calculate daily public charging energy demand for a geography.

    Args:
        fleet_stock: Vehicle count N[c] per vehicle class c (2W, 3W, 4W, bus, other).
        daily_energy_kwh: Average daily energy usage e[c] in kWh/day per vehicle.
        public_share: Fraction s[c] (0 to 1) of daily energy drawn from public chargers.

    Returns:
        Total public charging demand in kWh/day. Units: kWh/day.
    """
    total_kwh = 0.0
    for category, count in fleet_stock.items():
        e = daily_energy_kwh.get(category, 0.0)
        s = public_share.get(category, 0.0)
        total_kwh += float(count) * float(e) * float(s)
    return total_kwh


def calculate_daily_supply_kwh(
    total_kw_installed: float,
    design_utilisation: float = 0.15,
) -> float:
    """Calculate effective daily energy supply capacity at design utilisation.

    Args:
        total_kw_installed: Total rated power capacity of public chargers in kW. Units: kW.
        design_utilisation: Design utilisation factor u_star (fraction 0-1, e.g. 0.15 = 3.6 h/day).

    Returns:
        Effective daily supply in kWh/day. Units: kWh/day.
    """
    return float(total_kw_installed) * 24.0 * float(design_utilisation)


def compute_adequacy_ratio(
    supply_kwh_day: float,
    demand_kwh_day: float,
    min_demand_floor_kwh: float = 50.0,
    bands: Dict[str, float] | None = None,
) -> Tuple[float | None, str]:
    """Compute Adequacy Ratio (AR) and classify into policy bands.

    Args:
        supply_kwh_day: Effective daily supply in kWh/day.
        demand_kwh_day: Daily public demand in kWh/day.
        min_demand_floor_kwh: Threshold below which district is flagged "Low-demand".
        bands: Dictionary with band cutoffs (ar_critical, ar_deficient, ar_adequate, ar_surplus).

    Returns:
        Tuple of (adequacy_ratio, band_classification).
        If demand is below floor, adequacy_ratio is None and class is 'Low-demand'.
    """
    if bands is None:
        bands = {
            "ar_critical": 0.25,
            "ar_deficient": 0.75,
            "ar_adequate": 2.00,
            "ar_surplus": 2.00,
        }

    if demand_kwh_day < min_demand_floor_kwh:
        return None, "Low-demand"

    ar = supply_kwh_day / demand_kwh_day

    if ar < bands["ar_critical"]:
        band = "Critical"
    elif ar < bands["ar_deficient"]:
        band = "Deficient"
    elif ar <= bands["ar_adequate"]:
        band = "Adequate"
    else:
        band = "Surplus"

    return round(ar, 4), band
