# URJA-X — Known Issues, Audit Findings, and Data Anomalies

Tracking known defects, data inconsistencies, and report discrepancies. Every entry is investigated and addressed in its designated phase.

---

### KI-001: Substation Proximity Gate Violation in Round-1 Table 9.2
- **Description**: The highway siting gate specifies a hard threshold of substation distance $\le 15$ km. However, in Table 9.2 of the Round-1 report, recommended sites 1–9 show substation distances ranging from 21 km to 40 km (reported mean: 20.79 km).
- **Audit Finding in P1**: OSM power data contains 1.61M transmission towers, but only 265 mapped substations and 5,921 transformers. Rural highways routinely show 30–50 km distances to the nearest mapped substation because rural 33/11 kV distribution feeders are incomplete in OSM.
- **Resolution Implemented (P1)**: Introduced a `grid_data_confidence` flag (`High` $\le 15$ km, `Moderate` 15–30 km, `Low` > 30 km). Sites with `Low` confidence are flagged for local DISCOM verification rather than being blindly rejected. Status: **RESOLVED (FLAGGED)**.

---

### KI-002: Spatial Granularity of VAHAN EV Registrations
- **Description**: The downloaded VAHAN data records EV sales at the State $\times$ Vehicle Category $\times$ Month level. Direct empirical counts for India's 700+ districts do not exist in the raw bundle.
- **Audit Finding in P1**: Verified 5,802,870 BOV registrations across 36 states/UTs from 2014 to May 2026.
- **Resolution Implemented (P1)**: Downscaled state cumulative stock to 735 districts using WorldPop population shares, explicitly tagged with `is_ev_stock_estimated = True`. Optional empirical RTO ingestion tracked in Manual Task M3. Status: **RESOLVED (MODELLED)**.

---

### KI-003: Un-Sourced EVCR Bands and 15:1 Parity Target
- **Description**: The Round-1 report referenced EVCR bands (Critical >150, Transitional 50–150, Adequate $\le 50$) and a 15:1 EV-to-charger parity target without primary literature or regulatory citations.
- **Impact**: At a national ratio of ~146, arbitrary bands classify almost all districts as critical.
- **Mitigation**: Superseded by CAF v1 (Lens A, B, C). All parameters are registered as `ASSUMPTION` in `docs/ASSUMPTIONS.md` until primary BEE/NITI sources are verified (Manual Task M6).

---

### KI-004: Inconsistent Fuel Outlet Counts Across Report Chapters
- **Description**: The Round-1 report cites conflicting numbers of fuel stations: 3,000 sampled in Chapter 1, "13,100+" in Chapter 8, and "80,000+ OMC stations" in Chapter 7.
- **Mitigation (P1)**: Execute an exhaustive Overpass API extraction for all retail fuel outlets across India (`pipeline/overpass_fuel.md` / Manual Task M4) to establish an unambiguous empirical count.

---

### KI-005: Forward-Looking Claims Stated as Completed Facts
- **Description**: Sections in Chapter 8.10 claimed "100% reproducible", "4K video ready", and "Passed" prior to actual live code completion.
- **Mitigation**: URJA-X strictly enforces Rule 15 of `AGENTS.md`. No claims of validation or reproducibility are made unless backed by an executable test or script.

---

### KI-006: Circularity in Remote Siting Algorithm Evaluation
- **Description**: In the Round-1 report, the R2 remote algorithm advantage was partially built into the scoring rubric itself.
- **Mitigation**: Present algorithm benchmarks as indicative; emphasize defensibility, multi-lens evidence, and ground-truth validation over overstated algorithmic superiority.

---

### KI-007: Marginal Quality Score Improvements Over Equal Weights
- **Description**: Complex weighting optimization yielded marginal improvements (0.03–0.42 points) over a simple equal-weighted scheme.
- **Mitigation**: Maintain simple, explainable baseline scoring in CAF v1; conduct Monte Carlo sensitivity testing to demonstrate rank stability.

---

### KI-008: Missing District Administrative Boundary Polygons
- **Description**: `data/raw/` did not contain district boundary shapefiles or GeoJSONs.
- **Resolution Implemented (P1)**: geoBoundaries India ADM2 (735 districts) ingested into `data/raw/EV-Boundaries/` and cleaned. 100% valid geometry, 37 dissolved states created. Status: **RESOLVED**.

---

### KI-009: Lat == Lon Copy-Paste Corruption in 117 Charger Records
- **Description**: In `india_ev_charging_raw.csv`, 117 records have identical latitude and longitude values (e.g. `Lat 27.684776, Lon 27.684776` in Namsai, Arunachal Pradesh), placing chargers in the ocean.
- **Resolution Implemented (P1)**: Scrubbed in `pipeline/02_clean_chargers.py` with `coords_valid = False`. 39,524 valid points retained in `chargers.geojson`. Status: **RESOLVED**.

---

### KI-010: Multi-Gun Duplication (18,337 Records Within 50 Meters)
- **Description**: 18,337 charger entries (46% of raw records) sit within 50 meters of another entry, reflecting multiple connector guns or duplicate reporting across CPOs.
- **Resolution Implemented (P1)**: Haversine BallTree clustering grouped points into 26,073 unique physical station locations (`dedup_group_id`), preserving individual gun capacities while enabling accurate station siting. Status: **RESOLVED**.
