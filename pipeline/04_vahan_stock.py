"""Process VAHAN EV fleet registrations into clean monthly series and cumulative stock.

Implements Task 4 of Phase P1:
- Loads data/raw/EV-Vehicle/EV Sales Data.xlsx (sheet: evdb_statewise)
- Maps vehicle categories to standardized taxonomy (2W, 3W, 4W, bus, other)
- Isolates ELECTRIC(BOV) registrations
- Verifies national total matches 5,802,870 BOV
- Aggregates monthly series and cumulative stock per state x class
- Outputs data/processed/vahan_stock_monthly.parquet and vahan_cumulative_state.parquet
"""

from pathlib import Path
from typing import Tuple
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SALES_XLSX = BASE_DIR / "data" / "raw" / "EV-Vehicle" / "EV Sales Data.xlsx"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

CATEGORY_MAP = {
    "2-Wheelers": "2W",
    "3-Wheelers": "3W",
    "4-Wheelers": "4W",
    "Bus": "bus",
    "Others": "other",
}


def process_vahan_stock() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Parse VAHAN Excel, clean categories, compute cumulative stock, and export."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Reading VAHAN registration database from {SALES_XLSX}...")
    df = pd.read_excel(SALES_XLSX, sheet_name="evdb_statewise")
    print(f"Loaded {len(df)} rows from evdb_statewise.")

    # Validate ELECTRIC(BOV) column
    bov_col = "ELECTRIC(BOV)"
    if bov_col not in df.columns:
        raise KeyError(f"Expected column '{bov_col}' not found in VAHAN dataset.")

    total_bov = int(df[bov_col].sum())
    print(f"Total ELECTRIC(BOV) recorded in raw data: {total_bov:,}")
    if total_bov != 5802870:
        print(f"WARNING: Total BOV {total_bov} differs from report benchmark 5,802,870.")
    else:
        print("VERIFIED: Total BOV exactly matches official benchmark (5,802,870).")

    # Standardize dates
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["year"] = df["Date"].dt.year
    df["month"] = df["Date"].dt.month

    # Map vehicle category
    df["vehicle_class"] = df["Vehicle Category"].map(CATEGORY_MAP).fillna("other")
    df["state_name"] = df["State"].astype(str).str.strip()

    # Aggregate monthly series: state x vehicle_class x date
    monthly = df.groupby(["state_name", "vehicle_class", "Date", "year", "month"])[bov_col].sum().reset_index()
    monthly.rename(columns={bov_col: "ev_registrations"}, inplace=True)
    monthly.sort_values(by=["state_name", "vehicle_class", "Date"], inplace=True)

    # Compute cumulative stock per state x class
    monthly["cumulative_ev_stock"] = monthly.groupby(["state_name", "vehicle_class"])["ev_registrations"].cumsum()

    # Export Monthly Series
    monthly_path = PROCESSED_DIR / "vahan_stock_monthly.parquet"
    monthly.to_parquet(monthly_path, index=False)
    print(f"Saved monthly EV series ({len(monthly)} rows) to {monthly_path}")

    # Summary table per state and vehicle class as of latest date (May 2026)
    latest_state = monthly.groupby(["state_name", "vehicle_class"])["cumulative_ev_stock"].last().unstack(fill_value=0)
    latest_state["total_ev_stock"] = latest_state.sum(axis=1)
    latest_state.reset_index(inplace=True)

    cumulative_path = PROCESSED_DIR / "vahan_cumulative_state.parquet"
    latest_state.to_parquet(cumulative_path, index=False)
    print(f"Saved cumulative state EV stock ({len(latest_state)} states) to {cumulative_path}")

    # Log Breakdown by Category
    cat_summary = monthly.groupby("vehicle_class")["ev_registrations"].sum().to_dict()
    print("National EV Stock Breakdown by Category:")
    for cat, cnt in cat_summary.items():
        pct = (cnt / total_bov) * 100.0
        print(f"  {cat}: {cnt:,} ({pct:.2f}%)")

    return monthly, latest_state


if __name__ == "__main__":
    from typing import Tuple
    process_vahan_stock()
