# URJA-X — Data Catalog

*Comprehensive inventory and metadata for all raw and processed datasets.*
*Full automated schema audit and quality metrics will be generated in Phase P1 by `pipeline/01_audit.py`.*

---

## 1. Raw Datasets Inventory (`data/raw/`)

### 1.1 EV Chargers (`data/raw/EV-Charger/`)
- **Believed Content**: Public EV charging locations across India, operator names, connector types, rated kW capacities, addresses.
- **Key Files**: `india_ev_charging_raw.csv` (~6.2 MB), `urja_ev_bundle.js` (~6.2 MB).
- **Sources**: BEE EV Yatra portal, Open Charge Map (OCM).
- **Expected CRS**: EPSG:4326 (WGS 84).
- **Status in P0**: Staged in `data/raw/EV-Charger/`. P1 will audit duplicates, missing kW, and swapped coordinates.

### 1.2 Electric Power Infrastructure (`data/raw/Electricity-Data/`)
- **Believed Content**: High-voltage electrical substations, transmission lines ($\ge 33$ kV), power grid networks.
- **Key Files**: `india_electricity_final.csv` (~224 MB), `india_transmission_lines.geojson` (~129 MB).
- **Sources**: OpenStreetMap Power features, Central Electricity Authority (CEA) records.
- **Expected CRS**: EPSG:4326.
- **Status in P0**: Staged in `data/raw/Electricity-Data/`. Precomputation of substation KD-tree scheduled for P1.

### 1.3 EV Registrations & Fleet Stock (`data/raw/EV-Vehicle/`)
- **Believed Content**: Monthly historical EV registrations across Indian states by vehicle category (2W, 3W, 4W, Bus, Other) from 2014 to May 2026.
- **Key Files**: `EV Sales Data.xlsx` (~13.7 MB), 100+ CSV state breakdowns.
- **Source**: MoRTH VAHAN Dashboard.
- **Granularity**: State $\times$ Vehicle Category $\times$ Month.
- **Status in P0**: Staged in `data/raw/EV-Vehicle/`. District counts are modelled/estimated unless RTO data (M3) is provided.

### 1.4 Highway Road Network & Tolls (`data/raw/EV-Roads/` & `data/raw/Trafic data/`)
- **Believed Content**: National Highway alignments, expressway corridors, wayside amenities, toll plaza traffic volumes.
- **Key Files**: `ev_corridors_map.html`, `ihmcl_jan_2026_matched_traffic.csv` (~0.16 MB).
- **Sources**: OpenStreetMap, IHMCL / NHAI.
- **Status in P0**: Staged in `data/raw/`. 5-km chainage segmentation and Overpass fuel outlet extraction (M4) scheduled for P1.

### 1.5 Population Distribution (`data/raw/EV-Population/`)
- **Believed Content**: High-resolution 1 km gridded population density surface of India.
- **Key Scripts**: `download_worldpop.py`, `population_table_viewer.py`.
- **Source**: WorldPop (University of Southampton).
- **Status in P0**: Scripts staged; raster download and zonal aggregation scheduled for P1.

### 1.6 Night-Time Lights (`data/raw/EV-NightLights/`)
- **Believed Content**: VIIRS Day/Night Band (DNB) night-time light radiance composited across India.
- **Key Scripts**: `gee_export_india_ntl.js`, `nightlights_table_viewer.py`.
- **Source**: NOAA / Earth Observation Group via Google Earth Engine.
- **Status in P0**: Staged; economic activity proxy normalization scheduled for P1.

### 1.7 District Administrative Boundaries (`data/raw/EV-Boundaries/`)
- **Believed Content**: India ADM2 (district) boundary polygons.
- **Status in P0**: **MISSING** in initial download. Tracked under Manual Task M2.

---

## 2. Processed Datasets Specification (`data/processed/`)
*To be generated during P1–P4.*
- `chargers.parquet`: Cleaned, deduplicated public chargers with imputed kW and connector taxonomy.
- `districts.parquet`: Unified district table with population, nightlights, EV stock, existing chargers, and substation statistics.
- `corridors_segments.parquet`: 5-km highway segments with traffic volume, nearest charger distance, and nearest substation distance.
- `candidate_sites.parquet`: Filtered brownfield sites (fuel outlets, toll plazas, corridor nodes) passing hard gates.
- `manifest.json`: Cryptographic hashes of all inputs, scripts, parameters, and outputs.
