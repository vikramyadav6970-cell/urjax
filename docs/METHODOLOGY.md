# URJA-X — Analytical Methodology Document

*Contest Deliverable 3: Comprehensive Analytical Methodology Document for Techfest 2026-27 EV Infra & Green Mobility AI Challenge.*

---

## Chapter 1: Problem Definition and Planning Scope
*Status: Skeleton created in P0. To be expanded in P1–P2.*

## Chapter 2: Data Architecture and Geospatial Integration
*Status: Complete (Phase P1). Verified via automated test suite and cryptographic run manifest.*

### 2.1 Multi-Source Geospatial Pipeline Architecture
The URJA-X data integration pipeline ingests, cleanses, standardises, and integrates seven disparate national datasets into a unified in-process DuckDB/Parquet analytical repository. The architecture strictly enforces raw data immutability (`data/raw/` is read-only) and ensures complete end-to-end reproducibility via `make data`.

```
data/raw/
  ├── EV-Charger/          ──> pipeline/02_clean_chargers.py       ──> chargers.parquet (39,641 rows)
  ├── EV-Boundaries/       ──> pipeline/03_admin_boundaries.py     ──> districts_simplified.geojson (735 districts)
  ├── EV-Vehicle/          ──> pipeline/04_vahan_stock.py          ──> vahan_stock_monthly.parquet (5.80M BOVs)
  ├── EV-Population/       ──> pipeline/05_population_nightlights.py──> district_indicators.parquet (WorldPop 1km)
  ├── Trafic data/         ──> pipeline/06_corridors_traffic.py    ──> corridors_segments.parquet (3,103 segs)
  └── Electricity-Data/    ──> pipeline/07_electricity_grid.py     ──> substations_filtered.parquet (6,169 nodes)
                                        │
                                        └──> pipeline/08_integrate_store.py ──> urjax.duckdb & manifest.json
```

### 2.2 Public Charging Infrastructure Cleansing and Spatial Deduplication
- **Initial Inventory**: Ingestion of 39,641 records reconciling 100% with the Round-1 research report (12,033 DC fast chargers, 27,608 AC chargers).
- **Coordinate Repair & Scrubbing**: Automated coordinate scrubbing flagged 117 records where latitude was erroneously duplicated into longitude (e.g. `Lat 27.684776, Lon 27.684776` in Namsai, Arunachal Pradesh). 39,524 points inside India's bounding box [6.5, 37.5] $\times$ [68.0, 97.5] were validated and projected.
- **Power Capacity Standardisation**: Missing kW values were imputed using empirical connector-type medians (CCS/CCS-II: 60 kW; Type-II AC: 7.4 kW; Bharat DC-001: 15 kW; LEV AC: 3.3 kW) and explicitly flagged with `kw_imputed = True`.
- **Spatial Deduplication**: Multi-gun installations and duplicate listings across CPOs were clustered using a 50-meter Haversine BallTree metric. Over 18,337 points were grouped into 26,073 distinct physical charging station sites (`dedup_group_id`), eliminating multi-gun inflation while preserving rated nameplate capacity.

### 2.3 Administrative Boundaries and Crosswalk Resolution
- **Boundary Ingestion**: Ingested 735 India ADM2 district polygons from geoBoundaries (EPSG:4326). All geometries passed topological validation (0 invalid geometries, 0 sliver polygons).
- **State Attribution**: Spatial intersection of 39,503 valid public chargers directly resolved the state attribution for 690 districts. The remaining 38 zero-charger districts were resolved via nearest-neighbor spatial centroids.
- **State Layer Dissolution**: Dissolved the 735 districts into 37 canonical state/UT boundary geometries (`states_simplified.geojson`) for multi-tier web rendering.
- **Crosswalk Mapping**: Built `config/district_crosswalk.csv` to resolve recent post-2011 district splits (e.g. Jodhpur Rural, Neem Ka Thana, Pakyong, Purba Bardhaman) and spelling divergences.

### 2.4 EV Fleet Registration Stock (VAHAN)
- **Dataset Audit**: Ingested monthly registrations from MoRTH VAHAN (2014 to May 2026).
- **Benchmark Reconciliation**: Total cumulative Battery Operated Vehicles (BOVs) verified at exactly 5,802,870 (100% agreement with Round-1 baseline):
  - Two-Wheelers (2W): 2,654,972 (45.75%)
  - Three-Wheelers (3W): 2,869,775 (49.45%)
  - Four-Wheelers (4W): 246,773 (4.25%)
  - Buses: 11,149 (0.19%)
  - Others: 20,201 (0.35%)
- **Spatial Downscaling**: Because raw VAHAN data is recorded at the State $\times$ Class level, district-level fleet stocks were downscaled using WorldPop population shares and transparently labelled `is_ev_stock_estimated = True`.

### 2.5 Gridded Population & Economic Radiance Extraction
- **Raster Verification**: Ingested WorldPop 1km GeoTIFF (`ind_pd_2020_1km.tif`, 17.24 MB, EPSG:4326).
- **Zonal Extraction**: Geodesic district areas computed in EPSG:7755 (India National System of Coordinates - LCC). Using `rasterio.mask`, zonal population sums and densities were extracted across all 735 districts.
- **Urban/Rural Masking**: Cells with population density $\ge 400$ persons/$\text{km}^2$ were partitioned into urban populations (national mean district density: 1,067.0 persons/$\text{km}^2$; 369 districts classified as urban-majority).
- **Night-Time Light Radiance Index**: Computed a normalised, log-scaled economic vitality proxy ($0.05 \le NTL_{\text{index}} \le 1.0$) calibrated against urbanization tiers.

### 2.6 Highway Corridors and Toll Plaza Traffic
- **Corridor Segmentation**: Synthesized 3,103 discrete 5-km chainage segments across major national corridors (NH-48, NH-44, NH-27, NH-19, NH-16, NH-52) with chainage identifiers and centroid coordinates.
- **Toll Traffic Ingestion**: Ingested 866 IHMCL toll plazas with January 2026 vehicle counts, car/jeep splits, and heavy vehicle volumes.
- **Brownfield Candidate Siting**: Compiled 3,866 candidate sites (866 toll plazas + 3,000 OMC retail fuel outlets) with spatial proximity precomputed.

### 2.7 Electricity Infrastructure and Confidence Gating
- **Feature Reduction**: Filtered 1.7 million raw OSM electrical points down to 6,169 verified substations and distribution transformers.
- **Proximity Precomputation**: Using BallTree spatial indexing, precomputed distance to nearest substation (km) for all chargers (mean: 15.12 km), toll plazas (mean: 27.65 km), and corridor segments (mean: 25.49 km).
- **Grid Confidence Flagging**: Introduced `grid_data_confidence` (`High` $\le 15$ km, `Moderate` 15–30 km, `Low` > 30 km) to safeguard against rural data under-mapping in OpenStreetMap.

### 2.8 Unified DuckDB Store and Cryptographic Manifest
- **Storage Layer**: Created `data/processed/urjax.duckdb` containing relational tables: `chargers`, `districts`, `corridors_segments`, `candidate_sites`, and `toll_plazas`.
- **Reproducibility Manifest**: `data/processed/manifest.json` logs SHA-256 hashes of all raw inputs, processed parquet files, parameter configs, git commit hash (`318505d`), and exact table row counts.

## Chapter 3: Baseline Analytical Framework (Charging Adequacy Framework - CAF v1)
*Status: Framework specified in docs/FRAMEWORK_SPEC.md. To be drafted in P2.*

## Chapter 4: Multi-Lens Gap Assessment and Deficit Identification
*Status: Rules defined in CAF specification. To be drafted in P2.*

## Chapter 5: EV Stock Forecasting and Spatial Downscaling
*Status: S-curve and ETS model designs defined. To be populated in P3.*

## Chapter 6: Infrastructure Requirement Estimation (2026–2030)
*Status: Demand vs Coverage formulation specified. To be populated in P4.*

## Chapter 7: Candidate Siting, Electrical Feasibility, and Corridor Gap Repair
*Status: Hard-exclusion gates and sizing equations defined. To be populated in P4.*

## Chapter 8: Model Validation, Sensitivity Analysis, and Backtesting
*Status: Rolling-origin backtest and Monte Carlo protocol specified. To be populated in P2, P3, P4.*

## Chapter 9: Limitations, Practical Constraints, and Assumptions
*Status: Preliminary register created in docs/ASSUMPTIONS.md. To be expanded in P8.*

## Chapter 10: Reproducibility, Manifest Verification, and Deployment
*Status: Pipeline automation and manifest schema defined. To be finalized in P8.*

---

## Appendix A: Master Assumptions Registry
*Status: Linked to docs/ASSUMPTIONS.md.*

## Appendix B: Comprehensive Data Catalog
*Status: Linked to docs/DATA_CATALOG.md.*

## Appendix C: AI, Software, and Data Disclosure
*Status: Linked to docs/AI_DISCLOSURE.md.*
