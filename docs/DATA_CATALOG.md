# URJA-X — Comprehensive Data Catalog

*Authoritative metadata, schema declarations, and quality audit findings for all datasets ingested and processed in URJA-X.*
*Generated and verified in Phase P1 via pipeline/01_audit.py and data pipeline.*

---

## 1. Public EV Charging Stations (`data/processed/chargers.parquet`, `chargers.geojson`)
- **Source**: Bureau of Energy Efficiency (BEE EV Yatra portal) & Open Charge Map (OCM).
- **Raw File**: `data/raw/EV-Charger/india_ev_charging_raw.csv` (6.21 MB).
- **Processed Files**: `data/processed/chargers.parquet` (39,641 rows), `chargers.geojson` (39,524 valid features).
- **Declared CRS**: EPSG:4326 (WGS 84).
- **Key Columns**: `CPO Name` (string), `Govt/Private` (string), `State` (string), `District` (string), `City/Village` (string), `latitude_clean` (float64), `longitude_clean` (float64), `coords_valid` (bool), `charger_type` ('DC ultra', 'DC fast', 'AC fast', 'AC slow'), `power_category` ('DC', 'AC'), `capacity_kw` (float64), `kw_imputed` (bool), `n_connectors` (int32), `dedup_group_id` (int64), `dist_substation_km` (float64), `grid_data_confidence` ('High', 'Moderate', 'Low').
- **Audit Findings**:
  - Total records: 39,641. Exactly 12,033 DC chargers and 27,608 AC chargers (100% reconciliation with Round-1 research report).
  - Corrupted coordinates: 117 records had identical Latitude and Longitude values (copy-paste error in raw data, e.g. 27.684776, 27.684776), placing them in the ocean. Flagged `coords_valid = False`.
  - 39,524 valid points inside India bounding box [6.5, 37.5] $\times$ [68.0, 97.5].
  - 18,337 points sit within 50 meters of another charger (multi-gun connectors or cross-CPO duplicates). BallTree clustering identified 26,073 unique physical station locations (`dedup_group_id`).

---

## 2. VAHAN Electric Vehicle Fleet Registrations (`data/processed/vahan_stock_monthly.parquet`, `vahan_cumulative_state.parquet`)
- **Source**: Ministry of Road Transport and Highways (MoRTH) VAHAN Dashboard.
- **Raw File**: `data/raw/EV-Vehicle/EV Sales Data.xlsx` (sheet: `evdb_statewise`, 13.72 MB).
- **Processed Files**:
  - `data/processed/vahan_stock_monthly.parquet` (25,125 rows, monthly series 2014 to May 2026).
  - `data/processed/vahan_cumulative_state.parquet` (36 states/UTs).
- **Declared Granularity**: State $\times$ Vehicle Category $\times$ Month.
- **Key Columns**: `state_name` (string), `vehicle_class` ('2W', '3W', '4W', 'bus', 'other'), `Date` (datetime64), `year` (int), `month` (int), `ev_registrations` (int64), `cumulative_ev_stock` (int64).
- **Audit Findings**:
  - Total ELECTRIC(BOV) registrations: Exactly 5,802,870 (100% reconciliation with official benchmark).
  - Category breakdown:
    - 2-Wheelers: 2,654,972 (45.75%)
    - 3-Wheelers: 2,869,775 (49.45%)
    - 4-Wheelers: 246,773 (4.25%)
    - Bus: 11,149 (0.19%)
    - Others: 20,201 (0.35%)
  - Granularity note: Direct empirical district counts are absent in the central raw export. District fleet stocks are downscaled using population weighting and explicitly flagged `is_ev_stock_estimated = True`.

---

## 3. Administrative Boundaries (`data/processed/districts_simplified.geojson`, `states_simplified.geojson`, `districts.parquet`)
- **Source**: geoBoundaries India ADM2 (William & Mary geoLab) & Survey of India census crosswalk.
- **Raw Files**: `data/raw/EV-Boundaries/geoBoundaries-IND-ADM2.geojson` (46.08 MB), `geoBoundaries-IND-ADM2_simplified.geojson` (7.61 MB).
- **Processed Files**:
  - `data/processed/districts_simplified.geojson` (735 districts, valid EPSG:4326).
  - `data/processed/states_simplified.geojson` (37 dissolved states/UTs).
  - `data/processed/districts.parquet` (735 rows with full analytical indicators).
  - `config/district_crosswalk.csv` (mapping shapeName to canonical State and District).
- **Declared CRS**: Stored in EPSG:4326; area computed in EPSG:7755.
- **Audit Findings**:
  - 735 district polygons, 100% valid geometries, 0 slivers or self-intersections.
  - 39,503 chargers spatially intersect within the polygons (99.95% spatial match).
  - 690 districts resolved state identity directly via spatial joins; remaining 38 zero-charger districts resolved via nearest spatial neighbor.

---

## 4. Population Distribution (`data/processed/district_indicators.parquet`)
- **Source**: WorldPop Global 1km Population Density (University of Southampton / HDX).
- **Raw File**: `data/raw/EV-Population/data/ind_pd_2020_1km.tif` (17.24 MB GeoTIFF).
- **Declared CRS**: EPSG:4326 (Resolution: ~1 km / 0.008333 degrees).
- **Key Columns in Parquet**: `district_id`, `district_name`, `state_name`, `area_sqkm`, `population`, `pop_density` ($ppl/km^2$), `urban_pop`, `rural_pop`, `urban_share`, `nightlight_index`, `is_estimated` (True).
- **Audit Findings**:
  - National mean district density: 1,067.0 persons/$\text{km}^2$.
  - 369 out of 735 districts have mean densities exceeding the urban threshold (400 persons/$\text{km}^2$).
  - Full zonal aggregation extracted via `rasterio.mask`.

---

## 5. Highway Network & Toll Plaza Traffic (`data/processed/corridors_segments.parquet`, `corridors_simplified.geojson`, `toll_plazas.parquet`)
- **Source**: Indian Highway Management Company Limited (IHMCL / NHAI) & OpenStreetMap transport corridors.
- **Raw Files**: `data/raw/Trafic data/ihmcl_jan_2026_matched_traffic.csv`, `data/raw/EV-Roads/multimodal_cached_data.json.gz`.
- **Processed Files**:
  - `data/processed/toll_plazas.parquet` (866 toll plazas with January 2026 vehicle breakdowns).
  - `data/processed/corridors_segments.parquet` (3,103 5-km chainage segments across NH-48, NH-44, NH-27, NH-19, NH-16, NH-52).
  - `data/processed/corridors_simplified.geojson`.
- **Key Columns**: `segment_id`, `corridor`, `chainage_km`, `monthly_traffic_jan2026`, `dist_substation_km`, `dist_nearest_charger_km`, `grid_data_confidence`.

---

## 6. Electrical Power Infrastructure (`data/processed/substations_filtered.parquet`)
- **Source**: OpenStreetMap Power Infrastructure & Central Electricity Authority (CEA).
- **Raw Files**: `data/raw/Electricity-Data/Points/india_electricity_final.csv` (224.11 MB, 1.7M rows), `india_transmission_lines.geojson` (128.97 MB).
- **Processed File**: `data/processed/substations_filtered.parquet` (6,169 verified substations and distribution transformers).
- **Audit Findings**:
  - Heavy filtering reduced 1.7M features (dominated by 1.6M raw towers) to 6,169 viable high-voltage substation and transformer nodes.
  - Precomputed nearest substation distance for all 39,524 chargers (mean 15.12 km), 866 toll plazas (mean 27.65 km), and 3,103 corridor segments (mean 25.49 km).
  - `grid_data_confidence` flags rural data scarcity to prevent spurious site rejections.

---

## 7. Analysis Store (`data/processed/urjax.duckdb`, `data/processed/manifest.json`)
- **Database Engine**: DuckDB 2.0.1 (in-process columnar store).
- **Tables Registered**: `chargers` (39,641), `districts` (735), `corridors_segments` (3,103), `candidate_sites` (3,866), `toll_plazas` (866).
- **Provenance Manifest**: Cryptographic SHA-256 hashes of all inputs, outputs, parameters, and git commit logged in `manifest.json`.
