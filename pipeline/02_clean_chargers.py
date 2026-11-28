"""Clean, standardize, impute, and deduplicate public EV chargers.

Implements Task 2 of Phase P1:
- Validates and repairs coordinates (bounds, swapped, lat==lon errors)
- Maps connector types to standard taxonomy (AC slow, AC fast, DC fast, DC ultra)
- Imputes missing kW using connector-type medians (flags kw_imputed)
- Spatial deduplication with 50-meter threshold and CPO clustering
- Outputs data/processed/chargers.parquet and data/processed/chargers.geojson
"""

import json
from pathlib import Path
from typing import Dict, Tuple
import numpy as np
import pandas as pd
import geopandas as gpd
from sklearn.neighbors import BallTree

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = BASE_DIR / "data" / "raw" / "EV-Charger" / "india_ev_charging_raw.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


# Median default power ratings per connector category (kW)
CONNECTOR_MEDIANS: Dict[str, float] = {
    "LEV AC Charge point": 3.3,
    "Bharat AC-001": 10.0,
    "Bharat AC": 10.0,
    "Type-II AC": 7.4,
    "Bharat DC-001": 15.0,
    "CCS": 60.0,
    "CCS-II": 60.0,
    "Combo (CCS-II+CHAdeMO)": 60.0,
    "LEV DC Charge Point (IS-17017-2-7)": 25.0,
    "LEV DC Charge Point (IS-17017-2-6)": 25.0,
    "DEFAULT_DC": 60.0,
    "DEFAULT_AC": 3.3,
}


def classify_charger_type(raw_type: str, kw: float) -> Tuple[str, str]:
    """Classify into standard charger type and power class.

    Returns:
        (category, standardized_type) where category in ['DC', 'AC']
        and standardized_type in ['DC ultra', 'DC fast', 'AC fast', 'AC slow']
    """
    raw_str = str(raw_type).upper()
    is_dc = any(k in raw_str for k in ["DC", "CCS", "CHADEMO"])

    category = "DC" if is_dc else "AC"

    if is_dc:
        if kw >= 120.0:
            std_type = "DC ultra"
        else:
            std_type = "DC fast"
    else:
        if kw >= 7.4:
            std_type = "AC fast"
        else:
            std_type = "AC slow"

    return category, std_type


def clean_chargers() -> pd.DataFrame:
    """Execute charger standardization and deduplication pipeline."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Reading raw chargers from {RAW_CSV}...")
    df = pd.read_csv(RAW_CSV, low_memory=False)
    initial_count = len(df)
    print(f"Initial raw record count: {initial_count}")

    # Standardize string fields
    for col in ["CPO Name", "Govt/Private", "State", "District", "City/Village", "Location"]:
        df[col] = df[col].astype(str).str.strip()

    # Parse and validate coordinates
    lat = pd.to_numeric(df["Latitude"], errors="coerce")
    lon = pd.to_numeric(df["Longitude"], errors="coerce")

    # Detect swapped coordinates
    swapped_mask = (lat >= 68.0) & (lat <= 97.5) & (lon >= 6.5) & (lon <= 37.5)
    lat_fixed = lat.copy()
    lon_fixed = lon.copy()
    lat_fixed[swapped_mask] = lon[swapped_mask]
    lon_fixed[swapped_mask] = lat[swapped_mask]

    # Detect duplicate lat==lon corruption (copy-paste artifact)
    duplicate_coord_mask = np.isclose(lat_fixed, lon_fixed, atol=1e-5)

    # Valid India bbox: [6.5, 37.5] lat, [68.0, 97.5] lon
    valid_coords_mask = (
        (lat_fixed >= 6.5) & (lat_fixed <= 37.5) &
        (lon_fixed >= 68.0) & (lon_fixed <= 97.5) &
        (~duplicate_coord_mask)
    )

    df["latitude_clean"] = lat_fixed
    df["longitude_clean"] = lon_fixed
    df["coords_valid"] = valid_coords_mask
    print(f"Valid coordinates count: {valid_coords_mask.sum()} / {initial_count}")
    print(f"Corrupted coordinates flagged: {(~valid_coords_mask).sum()}")

    # Standardize Power Capacity (kW)
    kw_raw = pd.to_numeric(df["Charger Rating"], errors="coerce")
    kw_conn = pd.to_numeric(df["Connector Rating"], errors="coerce")
    kw_combined = kw_raw.fillna(kw_conn)

    kw_final = []
    kw_imputed_flag = []
    category_list = []
    std_type_list = []

    for idx, row in df.iterrows():
        raw_val = kw_combined.iloc[idx]
        conn_type = str(row["Types of Chargers Installed/ Connector"]).strip()
        
        if pd.isna(raw_val) or raw_val <= 0:
            # Impute from connector type median
            imputed_kw = CONNECTOR_MEDIANS.get(conn_type)
            if imputed_kw is None:
                imputed_kw = CONNECTOR_MEDIANS["DEFAULT_DC"] if "DC" in conn_type.upper() else CONNECTOR_MEDIANS["DEFAULT_AC"]
            kw_final.append(imputed_kw)
            kw_imputed_flag.append(True)
            kw_val = imputed_kw
        else:
            kw_final.append(float(raw_val))
            kw_imputed_flag.append(False)
            kw_val = float(raw_val)

        cat, std_type = classify_charger_type(conn_type, kw_val)
        category_list.append(cat)
        std_type_list.append(std_type)

    df["capacity_kw"] = kw_final
    df["kw_imputed"] = kw_imputed_flag
    df["power_category"] = category_list  # 'DC' or 'AC'
    df["charger_type"] = std_type_list    # 'DC fast', 'DC ultra', 'AC fast', 'AC slow'
    df["n_connectors"] = pd.to_numeric(df["No. of Connector"], errors="coerce").fillna(1).astype(int)

    # Spatial Deduplication (50m proximity clustering on valid coordinates)
    valid_df = df[valid_coords_mask].copy()
    lats = valid_df["latitude_clean"].to_numpy(dtype=float)
    lons = valid_df["longitude_clean"].to_numpy(dtype=float)
    coords_rad = np.radians(np.column_stack([lats, lons]))

    radius_rad = 50.0 / 6371000.0  # 50 meters in radians
    tree = BallTree(coords_rad, metric="haversine")
    clusters = tree.query_radius(coords_rad, r=radius_rad)

    # Assign connected component group IDs
    group_map = {}
    current_group = 0
    for i, neighbors in enumerate(clusters):
        if i not in group_map:
            for n in neighbors:
                group_map[n] = current_group
            current_group += 1

    valid_df["dedup_group_id"] = [group_map.get(i, i) for i in range(len(valid_df))]
    df["dedup_group_id"] = -1
    df.loc[valid_coords_mask, "dedup_group_id"] = valid_df["dedup_group_id"].values

    unique_stations = df.loc[valid_coords_mask, "dedup_group_id"].nunique()
    print(f"Unique charging station locations identified (50m cluster): {unique_stations}")
    print(f"DC chargers: {(df['power_category'] == 'DC').sum()} | AC chargers: {(df['power_category'] == 'AC').sum()}")

    # Export Parquet
    parquet_path = PROCESSED_DIR / "chargers.parquet"
    df.to_parquet(parquet_path, index=False)
    print(f"Exported clean chargers Parquet to {parquet_path}")

    # Export GeoJSON for valid points
    gdf = gpd.GeoDataFrame(
        valid_df,
        geometry=gpd.points_from_xy(valid_df["longitude_clean"], valid_df["latitude_clean"]),
        crs="EPSG:4326"
    )
    geojson_path = PROCESSED_DIR / "chargers.geojson"
    gdf.to_file(geojson_path, driver="GeoJSON")
    print(f"Exported valid chargers GeoJSON ({len(gdf)} features) to {geojson_path}")

    return df


if __name__ == "__main__":
    clean_chargers()
