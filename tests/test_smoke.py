"""Smoke tests and hand-computable unit tests for URJA-X analytical engine.

Follows AGENTS.md Rule 9: write tests for engine functions with units,
edge cases, and tiny hand-computable examples.
"""

import pytest
from engine.params import load_params
from engine.adequacy import (
    calculate_daily_demand_kwh,
    calculate_daily_supply_kwh,
    compute_adequacy_ratio,
)
from engine.access import evaluate_population_coverage, flag_highway_gaps
from engine.classify import determine_gap_class
from engine.sizing import calculate_transformer_kva
from engine.requirement import estimate_charger_requirement


def test_params_loader():
    """Verify parameters load properly from config/params.yaml."""
    params = load_params()
    assert isinstance(params, dict)
    required_keys = ["demand", "supply", "bands", "spatial", "corridors", "hardware", "forecast", "crs"]
    for key in required_keys:
        assert key in params, f"Missing required parameter section: {key}"

    assert params["supply"]["design_utilisation"] == 0.15
    assert params["spatial"]["r_urban_km"] == 3.0
    assert params["spatial"]["r_rural_km"] == 25.0


def test_lens_a_hand_calculation():
    """Verify Lens A capacity adequacy calculation against hand calculation.

    Hand-computable scenario:
      Fleet: 1000 2Ws, 100 4Ws
      2W: 1.2 kWh/day * 0.15 public share = 0.18 kWh/day/vehicle -> 180 kWh/day
      4W: 7.0 kWh/day * 0.35 public share = 2.45 kWh/day/vehicle -> 245 kWh/day
      Total Demand = 425.0 kWh/day

      Supply: Two 60 kW DC fast chargers = 120 kW
      At u* = 0.15: 120 * 24 * 0.15 = 432.0 kWh/day

      Adequacy Ratio AR = 432.0 / 425.0 = 1.0165 -> Adequate (0.75 <= AR <= 2.0)
    """
    fleet = {"2W": 1000, "4W": 100}
    e_daily = {"2W": 1.2, "4W": 7.0}
    s_public = {"2W": 0.15, "4W": 0.35}

    demand = calculate_daily_demand_kwh(fleet, e_daily, s_public)
    assert abs(demand - 425.0) < 1e-4

    supply = calculate_daily_supply_kwh(total_kw_installed=120.0, design_utilisation=0.15)
    assert abs(supply - 432.0) < 1e-4

    ar, band = compute_adequacy_ratio(supply, demand)
    assert ar is not None
    assert abs(ar - 1.0165) < 1e-3
    assert band == "Adequate"


def test_lens_a_edge_cases():
    """Verify edge cases: low-demand floor and critical band."""
    # Scenario: Demand below floor (e.g. 20 kWh/day < 50 kWh/day floor)
    ar, band = compute_adequacy_ratio(supply_kwh_day=100.0, demand_kwh_day=20.0, min_demand_floor_kwh=50.0)
    assert ar is None
    assert band == "Low-demand"

    # Scenario: High demand, severe deficit -> Critical
    ar, band = compute_adequacy_ratio(supply_kwh_day=100.0, demand_kwh_day=1000.0)
    assert ar == 0.1
    assert band == "Critical"


def test_spatial_access_and_gaps():
    """Verify Lens B population coverage and corridor gap detection."""
    coverage = evaluate_population_coverage(
        covered_urban_pop=80000,
        total_urban_pop=100000,
        covered_rural_pop=30000,
        total_rural_pop=50000,
    )
    assert coverage["urban_coverage_pct"] == 80.0
    assert coverage["rural_coverage_pct"] == 60.0
    assert coverage["total_coverage_pct"] == 73.33

    # Segment gap flags: 5 segments with distances [15 km, 28 km, 110 km, 10 km, 85 km]
    distances = [15.0, 28.0, 110.0, 10.0, 85.0]
    gaps = flag_highway_gaps(distances, threshold_standard_km=25.0, threshold_heavyduty_km=100.0)
    assert gaps["total_segments"] == 5
    assert gaps["standard_gap_violations"] == 3  # 28, 110, 85 > 25
    assert gaps["heavyduty_gap_violations"] == 1  # 110 > 100


def test_gap_classification():
    """Verify integrated rule matrix classification."""
    assert determine_gap_class("Critical", urban_coverage_pct=90.0, rural_coverage_pct=80.0) == "Critical"
    assert determine_gap_class("Adequate", urban_coverage_pct=25.0, rural_coverage_pct=5.0) == "Critical"
    assert determine_gap_class("Adequate", urban_coverage_pct=85.0, rural_coverage_pct=75.0) == "Adequate"
    assert determine_gap_class("Adequate", urban_coverage_pct=85.0, rural_coverage_pct=75.0, peer_percentile=15.0) == "Watch"
    assert determine_gap_class("Low-demand", urban_coverage_pct=80.0, rural_coverage_pct=80.0) == "Low-demand"


def test_electrical_sizing():
    """Verify transformer kVA sizing equation."""
    # 120 kW total rated, diversity 0.85, PF 0.95, efficiency 0.98
    # P_peak = 120 * 0.85 = 102 kW
    # kVA = 102 / (0.95 * 0.98) = 102 / 0.931 = 109.56 kVA
    kva = calculate_transformer_kva(120.0, diversity_factor=0.85, power_factor=0.95, efficiency=0.98)
    assert abs(kva - 109.56) < 0.1


def test_requirement_estimation():
    """Verify future charger requirement calculations."""
    req = estimate_charger_requirement(
        forecast_demand_kwh_day=1000.0,
        existing_chargers=2,
        design_utilisation=0.15,
        kw_ref_dc=60.0,
        kw_ref_ac=7.4,
        dc_share=0.60,
        min_coverage_chargers=3,
    )
    assert req["required_capacity_kw"] == round(1000.0 / (24 * 0.15), 2)
    assert req["n_required"] >= req["n_demand"]
    assert req["additional_needed"] == req["n_required"] - 2
