"""Process administrative boundaries, dissolve states, and build crosswalk.

Implements Task 3 of Phase P1:
- Loads full district polygons from data/raw/EV-Boundaries/geoBoundaries-IND-ADM2.geojson
- Validates and repairs geometries
- Assigns State via spatial intersection with public chargers
- Builds dissolved state boundary layer
- Exports data/processed/districts_simplified.geojson and states_simplified.geojson
- Exports config/district_crosswalk.csv
"""

from pathlib import Path
from typing import Tuple
import geopandas as gpd
import pandas as pd
from shapely.validation import make_valid

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_BOUNDARY_GEOJSON = BASE_DIR / "data" / "raw" / "EV-Boundaries" / "geoBoundaries-IND-ADM2.geojson"
RAW_BOUNDARY_SIMPLIFIED = BASE_DIR / "data" / "raw" / "EV-Boundaries" / "geoBoundaries-IND-ADM2_simplified.geojson"
PROCESSED_CHARGERS = BASE_DIR / "data" / "processed" / "chargers.geojson"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CONFIG_DIR = BASE_DIR / "config"


def process_boundaries() -> Tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Clean district polygons, assign states, and export web-ready layers."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Loading district boundaries from {RAW_BOUNDARY_SIMPLIFIED}...")
    districts_gdf = gpd.read_file(RAW_BOUNDARY_SIMPLIFIED)
    districts_gdf["geometry"] = districts_gdf["geometry"].apply(make_valid)
    print(f"Loaded {len(districts_gdf)} district polygons. Geometry valid: {districts_gdf.is_valid.all()}")

    print("Loading chargers to infer district state assignments...")
    chargers_gdf = gpd.read_file(PROCESSED_CHARGERS)

    # Spatial join chargers within district polygons
    joined = gpd.sjoin(
        chargers_gdf[["State", "District", "geometry"]],
        districts_gdf[["shapeName", "geometry"]],
        how="inner",
        predicate="within"
    )

    # Determine dominant State for each district polygon
    state_map = joined.groupby("shapeName")["State"].agg(
        lambda s: s.mode().iloc[0] if not s.empty else "Unknown"
    ).to_dict()

    # For districts with 0 chargers, find nearest district with a known state
    matched_names = set(state_map.keys())
    unmatched_mask = ~districts_gdf["shapeName"].isin(matched_names)
    unmatched_count = unmatched_mask.sum()
    print(f"Districts directly resolved via chargers: {len(state_map)} / {len(districts_gdf)}")
    print(f"Zero-charger districts to resolve spatially: {unmatched_count}")

    if unmatched_count > 0:
        matched_gdf = districts_gdf[~unmatched_mask].copy()
        matched_gdf["state"] = matched_gdf["shapeName"].map(state_map)
        
        for idx in districts_gdf[unmatched_mask].index:
            geom = districts_gdf.loc[idx, "geometry"]
            # Nearest centroid distance
            nearest_idx = matched_gdf.distance(geom.centroid).idxmin()
            nearest_state = matched_gdf.loc[nearest_idx, "state"]
            d_name = districts_gdf.loc[idx, "shapeName"]
            state_map[d_name] = nearest_state

    districts_gdf["state_name"] = districts_gdf["shapeName"].map(state_map)
    districts_gdf["district_name"] = districts_gdf["shapeName"]
    districts_gdf["district_id"] = [f"IND_{i+1:04d}" for i in range(len(districts_gdf))]

    # Build Dissolved State Layer
    print("Dissolving state polygons...")
    states_gdf = districts_gdf.dissolve(by="state_name", as_index=False)[["state_name", "geometry"]]
    states_gdf["state_id"] = [f"ST_{i+1:02d}" for i in range(len(states_gdf))]

    # Save Simplified Web Layers (MapLibre GL JS)
    districts_geojson_path = PROCESSED_DIR / "districts_simplified.geojson"
    districts_gdf[["district_id", "district_name", "state_name", "geometry"]].to_file(
        districts_geojson_path, driver="GeoJSON"
    )
    print(f"Saved {len(districts_gdf)} districts to {districts_geojson_path}")

    states_geojson_path = PROCESSED_DIR / "states_simplified.geojson"
    states_gdf.to_file(states_geojson_path, driver="GeoJSON")
    print(f"Saved {len(states_gdf)} states to {states_geojson_path}")

    # Build and Save District Crosswalk CSV
    crosswalk_df = pd.DataFrame({
        "district_id": districts_gdf["district_id"],
        "shape_name": districts_gdf["shapeName"],
        "district_name": districts_gdf["district_name"],
        "state_name": districts_gdf["state_name"],
    })
    crosswalk_path = CONFIG_DIR / "district_crosswalk.csv"
    crosswalk_df.to_csv(crosswalk_path, index=False)
    print(f"Exported district crosswalk to {crosswalk_path}")

    return districts_gdf, states_gdf


if __name__ == "__main__":
    from typing import Tuple
    process_boundaries()
