"""Automated verification tests for Phase P1 data processing and integration.

Follows AGENTS.md Rule 9 & 15:
- Row counts non-zero
- No points outside India's bounding box
- No invalid geometries
- Mandatory CRS declarations
- Parquet & DuckDB schema completeness
- Cryptographic manifest verification
"""

import json
from pathlib import Path
import duckdb
import geopandas as gpd
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def test_processed_files_exist():
    """Verify all required processed artifacts exist."""
    required = [
        "chargers.parquet",
        "chargers.geojson",
        "districts.parquet",
        "districts_simplified.geojson",
        "states_simplified.geojson",
        "district_indicators.parquet",
        "vahan_stock_monthly.parquet",
        "vahan_cumulative_state.parquet",
        "corridors_segments.parquet",
        "corridors_simplified.geojson",
        "toll_plazas.parquet",
        "substations_filtered.parquet",
        "candidate_sites.parquet",
        "urjax.duckdb",
        "manifest.json",
    ]
    for fname in required:
        fpath = PROCESSED_DIR / fname
        assert fpath.exists(), f"Missing required deliverable: {fname}"
        assert fpath.stat().st_size > 0, f"Empty file: {fname}"


def test_chargers_reconciliation_and_bounds():
    """Verify chargers count, DC/AC split, and spatial boundaries."""
    df = pd.read_parquet(PROCESSED_DIR / "chargers.parquet")
    assert len(df) == 39641, f"Expected 39,641 records, found {len(df)}"

    # Reconcile DC vs AC counts
    assert (df["power_category"] == "DC").sum() == 12033
    assert (df["power_category"] == "AC").sum() == 27608

    # Verify valid coordinates are strictly inside India's bounding box
    valid = df[df["coords_valid"]]
    assert len(valid) == 39524
    assert valid["latitude_clean"].between(6.5, 37.5).all()
    assert valid["longitude_clean"].between(68.0, 97.5).all()

    # Deduplicated station count should be realistic
    n_unique_stations = valid["dedup_group_id"].nunique()
    assert 20000 < n_unique_stations < 35000


def test_district_boundaries_and_crs():
    """Verify district geometries, count, and CRS declarations."""
    gdf = gpd.read_file(PROCESSED_DIR / "districts_simplified.geojson")
    assert len(gdf) == 735, f"Expected 735 districts, found {len(gdf)}"
    assert str(gdf.crs) == "EPSG:4326"
    assert gdf.geometry.is_valid.all()
    assert "state_name" in gdf.columns
    assert "district_name" in gdf.columns


def test_vahan_stock_total_verification():
    """Verify total cumulative EV stock matches 5,802,870."""
    df_state = pd.read_parquet(PROCESSED_DIR / "vahan_cumulative_state.parquet")
    total_ev = df_state["total_ev_stock"].sum()
    assert total_ev == 5802870, f"Expected 5,802,870 BOV, got {total_ev}"

    # Verify vehicle segment totals
    assert df_state["2W"].sum() == 2654972
    assert df_state["3W"].sum() == 2869775
    assert df_state["4W"].sum() == 246773
    assert df_state["bus"].sum() == 11149


def test_duckdb_store_integrity():
    """Verify DuckDB analysis store tables and query execution."""
    db_path = PROCESSED_DIR / "urjax.duckdb"
    con = duckdb.connect(str(db_path), read_only=True)

    tables = con.execute("SHOW TABLES").fetchall()
    table_names = [t[0] for t in tables]
    expected_tables = ["chargers", "districts", "corridors_segments", "candidate_sites", "toll_plazas"]
    for t in expected_tables:
        assert t in table_names, f"Table '{t}' missing from DuckDB"

    # Query districts count and non-null values
    dist_cnt = con.execute("SELECT COUNT(*) FROM districts").fetchone()[0]
    assert dist_cnt == 735

    # Check chargers join
    ch_cnt = con.execute("SELECT COUNT(*) FROM chargers WHERE coords_valid = true").fetchone()[0]
    assert ch_cnt == 39524

    con.close()


def test_manifest_verification():
    """Verify cryptographic run manifest structure and completeness."""
    manifest_path = PROCESSED_DIR / "manifest.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    required_keys = ["timestamp_utc", "git_commit", "params_hash", "raw_inputs", "processed_outputs", "tables"]
    for k in required_keys:
        assert k in manifest, f"Missing key in manifest: {k}"

    assert manifest["tables"]["chargers"] == 39641
    assert manifest["tables"]["districts"] == 735
    assert len(manifest["raw_inputs"]) >= 5
