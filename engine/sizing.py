"""Electrical Sizing and Grid Feasibility Equations.

Formulations:
- Connected load P_conn (kW) = sum_j (n_guns_j * P_gun_j * diversity_factor)
- Transformer rating kVA = P_conn / (power_factor * eta_transformer)
- Voltage drop estimation: Delta_V = sqrt(3) * I * (R*cos_phi + X*sin_phi) * L
"""

import math
from typing import Dict


def calculate_transformer_kva(
    total_rated_kw: float,
    diversity_factor: float = 0.85,
    power_factor: float = 0.95,
    efficiency: float = 0.98,
) -> float:
    """Calculate required distribution transformer capacity in kVA.

    Args:
        total_rated_kw: Nameplate rated capacity of all chargers at the site (kW).
        diversity_factor: Concurrency factor across charging guns (0 to 1).
        power_factor: Operating power factor (typical 0.95 for modern PFC rectifiers).
        efficiency: Transformer operating efficiency (typical 0.98).

    Returns:
        Required transformer rating in kVA.
    """
    p_peak_kw = total_rated_kw * diversity_factor
    kva = p_peak_kw / (power_factor * efficiency)
    return round(kva, 2)
