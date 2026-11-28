# URJA-X — Project Brief & Context

## 1. Goal & Event
URJA-X is a nationwide EV charging infrastructure planning platform engineered for the Techfest 2026-27 EV Infra & Green Mobility AI Challenge (Challenge 1: EV Infra Map India). 
The solution is judged by Ministry of Heavy Industries (MHI) and International Centre for Automotive Technology (ICAT) officials.
- Current Date: 28 Nov 2026
- Final Live Demo: 16–18 Dec 2026 (≈18 days)

## 2. Team UrjaX (TF26-EV-0417)
- Priyansh (Team Leader)
- Vikram (Lead Engineer)
- Samarth
- Niyati
- Vishal

## 3. Official Deliverables
1. Functional web platform with a unified view of nationwide EV charging infrastructure.
2. Interactive national GIS map: existing chargers, coverage buffers, and identified gaps.
3. Analytical methodology document: data integration, gap assessment, and demand estimation.
4. Charger requirement estimation and recommendation module (states / districts / cities / corridors).
5. Decision-support dashboard with key indicators and spatial planning insights.
6. Demo video for at least one representative showcase geography.
7. Scalability roadmap for an operational nationwide planning platform.

## 4. Judging Criteria & Rules
- Criteria: Technical Robustness (25%), Data Quality & Integration (20%), Practical Usability (20%), Innovation (15%), Scalability (10%), Communication (10%).
- Rules: Synthetic or modelled data must be explicitly labelled; all AI tools, third-party libraries, and external datasets must be formally disclosed; submissions must be original work.

## 5. System Architecture & Chosen Stack
- Backend & Engine: Python (3.11/3.12), GeoPandas, Shapely 2, rasterio, DuckDB, PyArrow (Parquet), scikit-learn, statsmodels, FastAPI, Uvicorn, PyYAML.
- Frontend & UI: React 18, Vite, TypeScript, MapLibre GL JS, Recharts, Tailwind CSS.
- Storage & Precomputation: Analytical DuckDB/Parquet store with precomputed GeoJSON/vector tiles (<100 ms interaction target).

## 6. Data Directory Inventory (Believed Contents, To Confirm in P1)
- `data/raw/Electricity-Data`: Substations, transmission lines (33 kV+), power grid geojson/csv.
- `data/raw/EV-Charger`: BEE EV Yatra and Open Charge Map station locations, connector types, kW capacities.
- `data/raw/EV-NightLights`: VIIRS night-time lights radiance data / Earth Engine export scripts.
- `data/raw/EV-Population`: WorldPop population density rasters / zonal scripts.
- `data/raw/EV-Roads`: National highway alignments (OSM/Geofabrik), corridor geometry, sample fuel outlets.
- `data/raw/EV-Vehicle`: VAHAN monthly EV registrations (state x vehicle category 2014–2026).
- `data/raw/Trafic data`: IHMCL / NHAI monthly toll plaza traffic counts (Jan 2026).
- `data/raw/EV-Boundaries`: District (ADM2) boundaries (Missing in initial drop, Manual Task M2).

## 7. Analytical Framework (CAF v1: Three Lenses)
- Lens A (Capacity Adequacy): Compares daily public EV charging demand ($kWh/day$) with supply ($kW \times 24 \times u^*$). Metric: Adequacy Ratio $AR = \text{Supply} / \text{Demand}$.
- Lens B (Spatial Access): Policy-based coverage independent of EV stock. B1: Population within 3 km (urban) / 25 km (rural) of charger. B2: NH 5-km corridor gaps (>25 km and >100 km, MoP 2022).
- Lens C (Peer Benchmark): Groups districts by population density and night lights (tertiles). Ranks districts by relative percentiles within peer cohorts.
- Gap Classification: Worst of Lens A and Lens B, supported by Lens C.
- Prioritization: $\text{Need} \times \text{Exposure} \times \text{Feasibility}$ with a 2x2 action matrix.

## 8. Phases & Status
- [x] P0: Bootstrap, memory system, project skeleton (Current)
- [ ] P1: Data audit, standardisation, crosswalks & integration
- [ ] P2: Baseline CAF engine, district adequacy scores & sensitivity
- [ ] P3: EV stock forecasting (2030) & spatial downscaling
- [ ] P4: Charger requirement module & corridor siting repair
- [ ] P5: FastAPI backend implementation & layer serving
- [ ] P6: Interactive MapLibre GIS frontend
- [ ] P7: Decision-support dashboard, scenario sliders & exports
- [ ] P8: Methodology document & scalability roadmap
- [ ] P9: Hardening, offline packaging & jury Q&A preparation
- [ ] P10: Video recording & final submission freeze

## 9. Known Problems in Round-1 Report (Do NOT Carry Forward)
1. Substation Gate Violation in Table 9.2: Highway gate specifies substation $\le 15$ km, but reported sites show 21–40 km (mean 20.79 km). P1/P4 must audit rural OSM substation coverage and repair siting logic.
2. District EV Granularity: VAHAN raw data is state $\times$ category; district EV counts are modelled unless RTO data is ingested (M3). Modelled figures must be flagged as "estimated".
3. Un-sourced Targets: EVCR threshold bands and 15:1 EV-to-charger target lack formal citations. Verify against primary BEE/NITI documents before quoting.
4. Fuel Outlet Count Inconsistency: Report cited 3,000 (sample), 13,100+ (Ch. 8), and 80,000+ (Ch. 7). Full national extraction must be executed via Overpass (M4).
5. Forward-Looking Claims as Facts: Claims of "100% reproducible" and "passed" were premature. URJA-X claims only what tests demonstrate.
6. Remote Algorithm Win: R2 performance advantage was partially built into the evaluation scoring. Present as indicative.
7. Marginal Quality Score Gains: Weights optimization yielded tiny gains (0.03–0.42 points). Prioritize transparent policy benchmarks over algorithmic hype.

## 10. Glossary
- BOV: Battery Operated Vehicle (official VAHAN classification for EVs)
- EVCR: Electric Vehicle to Charger Ratio
- AR: Adequacy Ratio ($\text{Supply } kWh / \text{Demand } kWh$)
- CAF: Charging Adequacy Framework (Lens A, B, C)
- DISCOM: Distribution Company (power utility)
- NH: National Highway
- MoP: Ministry of Power (Government of India)
- MHI: Ministry of Heavy Industries (Government of India)
- ICAT: International Centre for Automotive Technology
- VAHAN: National vehicle registry portal of MoRTH
- OMC: Oil Marketing Company (IOCL, BPCL, HPCL)
