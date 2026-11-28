# URJA-X — Known Issues, Audit Findings, and Data Anomalies

Tracking known defects, data inconsistencies, and report discrepancies. Every entry is investigated and addressed in its designated phase.

---

### KI-001: Substation Proximity Gate Violation in Round-1 Table 9.2
- **Description**: The highway siting gate specifies a hard threshold of substation distance $\le 15$ km. However, in Table 9.2 of the Round-1 report, recommended sites 1–9 show substation distances ranging from 21 km to 40 km (reported mean: 20.79 km).
- **Root Cause Hypothesis**: OSM power substation data may be incomplete in rural Rajasthan, or the siting algorithm did not strictly enforce the 15 km gate.
- **Resolution Plan (P1/P4)**: Audit substation density, introduce a `grid_data_confidence` flag, and ensure the siting engine enforces or transparently explains substation proximity gates.

---

### KI-002: Spatial Granularity of VAHAN EV Registrations
- **Description**: The downloaded VAHAN data records EV sales at the State $\times$ Vehicle Category $\times$ Month level. Direct empirical counts for India's 700+ districts do not exist in the raw bundle.
- **Impact**: District-level EV fleet counts must be downscaled using transparent proxy models (population, night-time lights, economic indicators).
- **Mitigation**: All district EV counts are labelled `is_estimated = True` in the database and tagged as "estimated" in the UI. Optional RTO data ingestion is tracked in Manual Task M3.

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
- **Mitigation**: Tracked as Manual Task M2. Human lead to place Census 2011 / Survey of India compliant ADM2 boundaries in `data/raw/EV-Boundaries/`.
