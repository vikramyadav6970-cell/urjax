"""Audit every raw dataset under data/raw/ and generate summary report.

Outputs data/interim/data_audit_summary.json for automated ingestion into DATA_CATALOG.md.
"""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import geopandas as gpd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
INTERIM_DIR = BASE_DIR / "data" / "interim"


def get_file_size_mb(path: Path) -> float:
    """Return size of file in Megabytes."""
    return round(path.stat().st_size / (1024 * 1024), 3)


def audit_csv(path: Path, max_rows: int = 100000) -> Dict[str, Any]:
    """Audit tabular CSV file."""
    try:
        df_head = pd.read_csv(path, nrows=max_rows, low_memory=False)
        total_rows = sum(1 for _ in open(path, "r", encoding="utf-8", errors="ignore")) - 1
        null_rates = {col: round(float(df_head[col].isna().mean()), 4) for col in df_head.columns}
        
        # Check coordinates if latitude/longitude present
        bbox = None
        lat_cols = [c for c in df_head.columns if "lat" in c.lower()]
        lon_cols = [c for c in df_head.columns if "lon" in c.lower() or "lng" in c.lower()]
        if lat_cols and lon_cols:
            lat = pd.to_numeric(df_head[lat_cols[0]], errors="coerce").dropna()
            lon = pd.to_numeric(df_head[lon_cols[0]], errors="coerce").dropna()
            if not lat.empty and not lon.empty:
                bbox = {
                    "min_lat": float(lat.min()),
                    "max_lat": float(lat.max()),
                    "min_lon": float(lon.min()),
                    "max_lon": float(lon.max()),
                }

        return {
            "format": "CSV",
            "size_mb": get_file_size_mb(path),
            "rows": total_rows,
            "columns": list(df_head.columns),
            "null_rates": null_rates,
            "bbox": bbox,
            "status": "VALID",
        }
    except Exception as e:
        return {"format": "CSV", "size_mb": get_file_size_mb(path), "error": str(e), "status": "ERROR"}


def audit_geojson(path: Path) -> Dict[str, Any]:
    """Audit geospatial GeoJSON file."""
    try:
        gdf = gpd.read_file(path)
        bounds = gdf.total_bounds.tolist() if not gdf.empty else []
        return {
            "format": "GeoJSON",
            "size_mb": get_file_size_mb(path),
            "features": len(gdf),
            "crs": str(gdf.crs) if gdf.crs else "UNKNOWN",
            "columns": [c for c in gdf.columns if c != "geometry"],
            "geom_types": gdf.geom_type.value_counts().to_dict(),
            "bbox": {
                "min_lon": round(bounds[0], 4),
                "min_lat": round(bounds[1], 4),
                "max_lon": round(bounds[2], 4),
                "max_lat": round(bounds[3], 4),
            } if len(bounds) == 4 else None,
            "status": "VALID",
        }
    except Exception as e:
        return {"format": "GeoJSON", "size_mb": get_file_size_mb(path), "error": str(e), "status": "ERROR"}


def audit_excel(path: Path) -> Dict[str, Any]:
    """Audit Excel workbook."""
    try:
        xl = pd.ExcelFile(path)
        sheets = {}
        for name in xl.sheet_names:
            df = pd.read_excel(xl, sheet_name=name, nrows=100)
            sheets[name] = {
                "sample_rows": len(df),
                "columns": list(df.columns),
            }
        return {
            "format": "Excel",
            "size_mb": get_file_size_mb(path),
            "sheet_names": xl.sheet_names,
            "sheets": sheets,
            "status": "VALID",
        }
    except Exception as e:
        return {"format": "Excel", "size_mb": get_file_size_mb(path), "error": str(e), "status": "ERROR"}


def run_audit() -> Dict[str, Any]:
    """Execute full audit of raw folder."""
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    summary: Dict[str, Any] = {}

    print("Auditing EV-Charger...")
    charger_csv = RAW_DIR / "EV-Charger" / "india_ev_charging_raw.csv"
    if charger_csv.exists():
        summary["chargers_raw"] = audit_csv(charger_csv)

    print("Auditing EV-Boundaries...")
    boundary_geojson = RAW_DIR / "EV-Boundaries" / "geoBoundaries-IND-ADM2.geojson"
    boundary_simplified = RAW_DIR / "EV-Boundaries" / "geoBoundaries-IND-ADM2_simplified.geojson"
    if boundary_geojson.exists():
        summary["boundaries_full"] = audit_geojson(boundary_geojson)
    if boundary_simplified.exists():
        summary["boundaries_simplified"] = audit_geojson(boundary_simplified)

    print("Auditing EV-Vehicle...")
    sales_xlsx = RAW_DIR / "EV-Vehicle" / "EV Sales Data.xlsx"
    if sales_xlsx.exists():
        summary["vahan_sales_excel"] = audit_excel(sales_xlsx)

    print("Auditing Trafic data...")
    traffic_csv = RAW_DIR / "Trafic data" / "ihmcl_jan_2026_matched_traffic.csv"
    if traffic_csv.exists():
        summary["ihmcl_traffic"] = audit_csv(traffic_csv)

    print("Auditing Electricity-Data...")
    elec_pts = RAW_DIR / "Electricity-Data" / "Points" / "india_electricity_final.csv"
    elec_lines = RAW_DIR / "Electricity-Data" / "Transmission-Lines" / "india_transmission_lines.geojson"
    if elec_pts.exists():
        summary["electricity_points"] = audit_csv(elec_pts, max_rows=10000)
    if elec_lines.exists():
        summary["electricity_lines"] = audit_geojson(elec_lines)

    output_path = INTERIM_DIR / "data_audit_summary.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Audit summary written successfully to {output_path}")
    return summary


if __name__ == "__main__":
    run_audit()
