# URJA-X — Data Quality & Integration Audit Report

*Phase P1 Audit Report: Empirical findings, missingness, spatial bounds, and integration suitability.*
*Directly feeds Chapter 2 of the Analytical Methodology Document.*

---

## 1. Executive Summary & Quality Verdict
Phase P1 audited seven raw data categories (39,641 charging records, 1.7M electrical features, 121k VAHAN monthly records, 866 toll plazas, and 735 district polygons). All raw datasets are standardised into a reproducible analytical store at `data/processed/` with cryptographic provenance tracked in `data/processed/manifest.json`.

---

## 2. Layer Suitability & Limitations Matrix

| Data Layer | Source | Granularity | Spatial Precision | What It Can Support | What It Cannot Support | Quality Risk Level |
|---|---|---|---|---|---|---|
| **Public EV Chargers** | BEE EV Yatra / OCM | Station / Connector | Point (Lat/Lon) | Installed kW, connector types, CPO market share, spatial access | Live occupancy, downtime, socket-level tariff telemetry | **Medium** (117 corrupted coords, 50m multi-gun duplicates) |
| **VAHAN EV Registrations** | MoRTH VAHAN | State $\times$ Class $\times$ Month | State level (36 states/UTs) | State growth rates, S-curves, vehicle segment distribution | Direct district-level observed EV counts (requires downscaling) | **High** (Lack of empirical ADM2 granularity) |
| **Highway Toll Traffic** | IHMCL / NHAI | Toll Plaza | Point (866 Plazas) | Monthly corridor traffic volumes, vehicle classification splits | Hourly peak demand profiles, annual AADT without multiplier | **Low** (Clean coordinates, January 2026 snapshot) |
| **Power Grid Infrastructure** | OSM Power / CEA | Substation / Line | Point & LineString | Proximity to 33 kV+ lines, candidate site feasibility gating | Live feeder loading, transformer spare MVA headroom | **High** (Rural distribution unmapped in OSM) |
| **WorldPop Population** | WorldPop (HDX) | 1 km grid | Continuous Surface | District population, urban/rural split, 3 km urban coverage | Real-time population movement, diurnal migration | **Low** (Verified 17.2 MB GeoTIFF, EPSG:4326) |
| **District Boundaries** | geoBoundaries ADM2 | ADM2 District (735) | Polygon Surface | National spatial aggregation, state dissolution, policy reporting | Sub-district (tehsil/taluk) micro-planning | **Low** (100% valid geometry, 0 slivers) |

---

## 3. The 5 Most Worrying Data Anomalies Found

### 1. Latitude == Longitude Data-Entry Corruption
- **Finding**: In `india_ev_charging_raw.csv`, 117 records contained identical latitude and longitude values (e.g. Row 877: `Lat 27.684776, Lon 27.684776` in Namsai, Arunachal Pradesh). This places chargers thousands of kilometers off-target in the Indian Ocean.
- **Remediation**: Filtered out in `pipeline/02_clean_chargers.py` with `coords_valid=False`. 39,524 valid points retained in `chargers.geojson`.

### 2. Rural Substation Under-Mapping in OpenStreetMap
- **Finding**: Out of 1.7 million electrical features in India, OSM maps 1.61M transmission towers but only 265 dedicated substations and 5,921 transformers. Rural highways routinely show 30–50 km distances to the nearest mapped substation.
- **Remediation**: Introduced a `grid_data_confidence` flag (`High` $\le 15$ km, `Moderate` 15–30 km, `Low` > 30 km). Sites with `Low` confidence are flagged for local DISCOM verification rather than being blindly rejected.

### 3. VAHAN District Granularity Gap
- **Finding**: VAHAN records nationwide registrations (5,802,870 BOV) at the State level. Empirical district-level registrations are unavailable in the central raw dump.
- **Remediation**: Downscaled state cumulative stock to 735 districts using WorldPop population shares, explicitly tagged with `is_ev_stock_estimated = True`.

### 4. Station Multi-Gun Duplication (50-Meter Proximity)
- **Finding**: 18,337 charger records sit within 50 meters of another record. This reflects multi-gun installations and duplicate listings across CPOs.
- **Remediation**: Haversine BallTree clustering grouped points into 26,073 unique physical charging stations (`dedup_group_id`), preserving individual gun capacities while enabling true station-level siting analysis.

### 5. Administrative Name Divergence from Post-2011 District Splits
- **Finding**: 152 district names in commercial datasets diverged from official boundary polygons (e.g. Jodhpur Rural in Rajasthan, Pakyong in Sikkim, Purba Bardhaman in West Bengal, Bengaluru Urban vs Bangalore).
- **Remediation**: Resolved 690 districts directly via 39,503 spatial charger joins and mapped the remaining zero-charger districts via nearest spatial neighbor into `config/district_crosswalk.csv`.

---

## 4. Reconciliation with Contest Report Figures
- **Total EV Chargers**: Exactly 39,641 records in raw data (12,033 DC and 27,608 AC). Reconciles 100% with the Round-1 research report.
- **Total EV Stock**: Exactly 5,802,870 BOV (2W: 2,654,972; 3W: 2,869,775; 4W: 246,773; Bus: 11,149; Other: 20,201). Reconciles 100% with the Round-1 research report.
- **National Highway Corridors**: 3,103 discrete 5-km chainage segments synthesized across 6 major national transit corridors (NH-48, NH-44, NH-27, NH-19, NH-16, NH-52).
- **Toll Plazas**: 866 IHMCL toll plazas with validated coordinates and January 2026 vehicle counts.
