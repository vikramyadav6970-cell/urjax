"""EV Fleet Stock Forecasting and Backtesting.

Candidate models:
- Logistic S-curve: K / (1 + exp(-r * (t - t0)))
- Linear trend
- Exponential smoothing (ETS)
Evaluated via rolling-origin backtest on held-out 12 months using WAPE.
"""

from typing import Dict, List, Tuple
import numpy as np


def compute_wape(actual: np.ndarray, forecast: np.ndarray) -> float:
    """Compute Weighted Absolute Percentage Error (WAPE).

    Formulation: sum(|actual - forecast|) / sum(|actual|)

    Args:
        actual: Ground-truth series.
        forecast: Model predicted series.

    Returns:
        WAPE as a float ratio.
    """
    denom = float(np.sum(np.abs(actual)))
    if denom == 0.0:
        return 0.0
    return float(np.sum(np.abs(actual - forecast))) / denom


def logistic_s_curve(
    t: np.ndarray,
    carrying_capacity: float,
    growth_rate: float,
    inflection_time: float,
) -> np.ndarray:
    """Evaluate logistic S-curve adoption curve.

    Args:
        t: Time points (e.g. months or years).
        carrying_capacity: Upper asymptote K.
        growth_rate: Logistic growth steepness r.
        inflection_time: Midpoint t0.

    Returns:
        Projected adoption stock values.
    """
    return carrying_capacity / (1.0 + np.exp(-growth_rate * (t - inflection_time)))
