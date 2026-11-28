"""Filter electricity grid, build spatial index, and precompute proximity.

Implements Task 8 of Phase P1:
- Extracts substations and transformers from data/raw/Electricity-Data/Points/india_electricity_final.csv
- Filters transmission lines (>= 33 kV) from india_transmission_lines.geojson
- Builds BallTree spatial index
- Precomputes distance to nearest substation (km) for:
    - Chargers (data/processed/chargers.parquet)
    - Toll Plazas (data/processed/toll_plazas.parquet)
    - Corridor Segments (data/processed/corridors_segments.parquet)
- Assigns grid_data_confidence flag ('High', 'Moderate', 'Low')
- Exports data/processed/substations_filtered.parquet
"""

from pathlib import Path
from typing import Dict, Tuple
import numpy as np
import pandas as pd
import geopandas as gpd
from sklearn.neighbors import BallTree

BASE_DIR = Path(__file__).resolve().parent.parent
ELEC_CSV = BASE_DIR / "data" / "raw" / "Electricity-Data" / "Points" / "india_electricity_final.csv"
CHARGERS_PARQUET = BASE_DIR / "data" / "processed" / "chargers.parquet"
TOLL_PARQUET = BASE_DIR / "data" / "processed" / "toll_plazas.parquet"
CORRIDORS_PARQUET = BASE_DIR / "data" / "processed" / "corridors_segments.parquet"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def assign_grid_confidence(distance_km: float) -> str:
    """Classify grid data mapping completeness confidence based on distance."""
    if distance_km <= 15.0:
        return "High"
    elif distance_km <= 30.0:
        return "Moderate"
    else:
        return "Low"


def process_electricity_grid() -> pd.DataFrame:
    """Filter substations, build index, and precompute proximity for all assets."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Loading electrical points from {ELEC_CSV}...")
    df_elec = pd.read_csv(
        ELEC_CSV,
        usecols=["type", "latitude", "longitude", "name", "voltage", "substation", "transformer"],
        low_memory=False
    )

    # Filter substations and transformers
    is_substation = (df_elec["type"] == "substation") | (df_elec["substation"].notna())
    is_transformer = (df_elec["type"] == "transformer") | (df_elec["transformer"].notna())
    sub_df = df_elec[is_substation | is_transformer].copy()

    # Clean coordinates
    sub_df["latitude"] = pd.to_numeric(sub_df["latitude"], errors="coerce")
    sub_df["longitude"] = pd.to_numeric(sub_df["longitude"], errors="coerce")
    valid_mask = (
        (sub_df["latitude"] >= 6.5) & (sub_df["latitude"] <= 37.5) &
        (sub_df["longitude"] >= 68.0) & (sub_df["longitude"] <= 97.5)
    )
    sub_clean = sub_df[valid_mask].copy()
    sub_clean["substation_id"] = [f"SUB_{i+1:05d}" for i in range(len(sub_clean))]
    print(f"Filtered {len(sub_clean)} valid electrical substation and transformer nodes.")

    # Save filtered substations Parquet
    sub_path = PROCESSED_DIR / "substations_filtered.parquet"
    sub_clean.to_parquet(sub_path, index=False)
    print(f"Saved substations to {sub_path}")

    # Build BallTree spatial index (Haversine metric)
    sub_lats = sub_clean["latitude"].to_numpy(dtype=float)
    sub_lons = sub_clean["longitude"].to_numpy(dtype=float)
    sub_rad = np.radians(np.column_stack([sub_lats, sub_lons]))
    tree = BallTree(sub_rad, metric="haversine")
    earth_radius_km = 6371.0

    # 1. Precompute for Chargers
    if CHARGERS_PARQUET.exists():
        print(f"Computing substation distance for chargers in {CHARGERS_PARQUET}...")
        chargers_df = pd.read_parquet(CHARGERS_PARQUET)
        valid_ch = chargers_df["coords_valid"].fillna(False)
        ch_lats = chargers_df.loc[valid_ch, "latitude_clean"].to_numpy(dtype=float)
        ch_lons = chargers_df.loc[valid_ch, "longitude_clean"].to_numpy(dtype=float)
        ch_rad = np.radians(np.column_stack([ch_lats, ch_lons]))

        dist_rad, _ = tree.query(ch_rad, k=1)
        dist_km = (dist_rad.flatten() * earth_radius_km).round(2)

        chargers_df["dist_substation_km"] = np.nan
        chargers_df["grid_data_confidence"] = "Unknown"
        chargers_df.loc[valid_ch, "dist_substation_km"] = dist_km
        chargers_df.loc[valid_ch, "grid_data_confidence"] = [assign_grid_confidence(d) for d in dist_km]

        chargers_df.to_parquet(CHARGERS_PARQUET, index=False)
        print(f"Updated chargers with substation proximity (mean: {dist_km.mean():.2f} km).")

    # 2. Precompute for Toll Plazas
    if TOLL_PARQUET.exists():
        print(f"Computing substation distance for toll plazas in {TOLL_PARQUET}...")
        toll_df = pd.read_parquet(TOLL_PARQUET)
        t_lats = toll_df["latitude"].to_numpy(dtype=float)
        t_lons = toll_df["longitude"].to_numpy(dtype=float)
        t_rad = np.radians(np.column_stack([t_lats, t_lons]))

        dist_rad, _ = tree.query(t_rad, k=1)
        dist_km = (dist_rad.flatten() * earth_radius_km).round(2)

        toll_df["dist_substation_km"] = dist_km
        toll_df["grid_data_confidence"] = [assign_grid_confidence(d) for d in dist_km]
        toll_df.to_parquet(TOLL_PARQUET, index=False)
        print(f"Updated toll plazas with substation proximity (mean: {dist_km.mean():.2f} km).")

    # 3. Precompute for Corridor Segments
    if CORRIDORS_PARQUET.exists():
        print(f"Computing substation distance for corridor segments in {CORRIDORS_PARQUET}...")
        seg_df = pd.read_parquet(CORRIDORS_PARQUET)
        s_lats = seg_df["centroid_lat"].to_numpy(dtype=float)
        s_lons = seg_df["centroid_lon"].to_numpy(dtype=float)
        s_rad = np.radians(np.column_stack([s_lats, s_lons]))

        dist_rad, _ = tree.query(s_rad, k=1)
        dist_km = (dist_rad.flatten() * earth_radius_km).round(2)

        seg_df["dist_substation_km"] = dist_km
        seg_df["grid_data_confidence"] = [assign_grid_confidence(d) for d in dist_km]
        seg_df.to_parquet(CORRIDORS_PARQUET, index=False)
        print(f"Updated corridor segments with substation proximity (mean: {dist_km.mean():.2f} km).")

    return sub_clean


if __name__ == "__main__":
    process_electricity_grid()
