# URJA-X — Assumptions Registry & Parameter Catalog

All tunable parameters for the Charging Adequacy Framework (CAF), forecasting, sizing, and siting are registered here.
In accordance with Rule 5 of `AGENTS.md`, **no magic numbers exist in code**. Code reads solely from `config/params.yaml`.

Status Legend:
- `VERIFIED`: Confirmed against authoritative primary source (gazette, policy document, peer-reviewed paper).
- `ASSUMPTION`: Indicative working value, subject to sensitivity testing and team review (Manual Task M5/M6).
- `SYNTHETIC`: Model-generated or imputed value.

---

## 1. Demand Parameters (Lens A)

| Parameter | Key in YAML | Default Value | Plausible Range | Unit | Status | Source & URL | How to Verify (M5) |
|---|---|---|---|---|---|---|---|
| 2W Daily Energy | `demand.e_daily_kwh.2W` | 1.2 | [0.8, 2.0] | kWh/day | ASSUMPTION | NITI Aayog / WRI Handbook on EV Charging Infrastructure Implementation (2021) [URL](https://www.niti.gov.in) | Check average daily commute distance (25–35 km) $\times$ specific consumption (35–45 Wh/km) for leading Indian 2Ws (Ola, Ather). |
| 3W Daily Energy | `demand.e_daily_kwh.3W` | 6.0 | [4.0, 10.0] | kWh/day | ASSUMPTION | NITI Aayog / BEE Guidelines [URL](https://beeindia.gov.in) | Verify commercial e-auto / e-rickshaw daily run (70–100 km) $\times$ 60–80 Wh/km. |
| 4W Daily Energy | `demand.e_daily_kwh.4W` | 7.0 | [5.0, 10.0] | kWh/day | ASSUMPTION | NITI Aayog / BEE Handbook [URL](https://www.niti.gov.in) | Check private & commercial car daily travel (35–50 km) $\times$ 140–160 Wh/km (e.g. Nexon EV). |
| Bus Daily Energy | `demand.e_daily_kwh.bus` | 200.0 | [100.0, 300.0] | kWh/day | ASSUMPTION | RMI India / NITI Aayog Lighthouse Discom Programme [URL](https://rmi.org) | Compare city bus route schedules (150–200 km/day) $\times$ 1.1–1.3 kWh/km. |
| Other Daily Energy | `demand.e_daily_kwh.other` | 10.0 | [5.0, 20.0] | kWh/day | ASSUMPTION | Team heuristic for LCVs and miscellaneous EVs | Check light commercial vehicle (Tata Ace EV) operational logs. |
| 2W Public Charging Share | `demand.public_share.2W` | 0.15 | [0.05, 0.30] | fraction | ASSUMPTION | Industry consensus (home charging dominates 2W) | Survey data from CEEW / ICCT on residential vs opportunity charging. |
| 3W Public Charging Share | `demand.public_share.3W` | 0.15 | [0.05, 0.30] | fraction | ASSUMPTION | Industry consensus (depot/home dominant) | Check dedicated swapping vs public plug-in usage for e-rickshaws. |
| 4W Public Charging Share | `demand.public_share.4W` | 0.35 | [0.20, 0.60] | fraction | ASSUMPTION | ICCT India EV charging study / NITI Aayog | Fleet/cab aggregation share (fleet 4Ws use fast chargers; private 4Ws charge at home). |
| Bus Public Charging Share | `demand.public_share.bus` | 0.05 | [0.00, 0.20] | fraction | ASSUMPTION | MoHUA / STU operational guidelines | State Transport Undertaking (STU) buses charge 95%+ at dedicated overnight depots. |
| Other Public Charging Share | `demand.public_share.other` | 0.20 | [0.05, 0.40] | fraction | ASSUMPTION | Commercial fleet assumption | Delivery fleet charging patterns. |

---

## 2. Supply & Adequacy Benchmark Parameters (Lens A)

| Parameter | Key in YAML | Default Value | Plausible Range | Unit | Status | Source & URL | How to Verify (M6) |
|---|---|---|---|---|---|---|---|
| Design Utilisation ($u^*$) | `supply.design_utilisation` | 0.15 | [0.10, 0.25] | fraction (0–1) | ASSUMPTION | IEA Global EV Outlook / Indian CPO estimates | 0.15 corresponds to 3.6 hours of active rated charging per 24-hour day. Verify against commercial CPO break-even metrics. |
| Min Demand Floor | `supply.min_demand_floor_kwh` | 50.0 | [10.0, 200.0] | kWh/day | ASSUMPTION | Statistical stabilization threshold | Districts below this daily energy requirement are categorized as "Low-demand" to avoid division by near-zero. |
| AR Critical Threshold | `bands.ar_critical` | 0.25 | [0.10, 0.50] | ratio | ASSUMPTION | CAF v1 specification | Sliders in UI. Deficient supply below 25% of balanced capacity. |
| AR Deficient Threshold | `bands.ar_deficient` | 0.75 | [0.50, 0.90] | ratio | ASSUMPTION | CAF v1 specification | Supply between 25% and 75% of design balance. |
| AR Adequate Threshold | `bands.ar_adequate` | 2.00 | [1.50, 3.00] | ratio | ASSUMPTION | CAF v1 specification | Supply between 75% and 200% of design balance. |
| AR Surplus Threshold | `bands.ar_surplus` | 2.00 | [1.50, 4.00] | ratio | ASSUMPTION | CAF v1 specification | Supply exceeding 200% of design balance. |

---

## 3. Spatial Policy Access Parameters (Lens B)

| Parameter | Key in YAML | Default Value | Plausible Range | Unit | Status | Source & URL | How to Verify (M6) |
|---|---|---|---|---|---|---|---|
| Urban Reach Radius ($r_{\text{urban}}$) | `spatial.r_urban_km` | 3.0 | [1.0, 5.0] | km | ASSUMPTION | MoP Charging Infrastructure Guidelines (14 Jan 2022), Clause 3.1 [URL](https://powermin.gov.in) | "At least one charging station should be available in an area of 3 km $\times$ 3 km grid." |
| Rural Reach Radius ($r_{\text{rural}}$) | `spatial.r_rural_km` | 25.0 | [15.0, 50.0] | km | ASSUMPTION | MoP Guidelines (14 Jan 2022), Clause 3.2 [URL](https://powermin.gov.in) | Highway & rural settlement access benchmark. |
| Urban Density Cutoff | `spatial.urban_density_threshold` | 400.0 | [200.0, 1000.0] | persons/km² | ASSUMPTION | Census of India / Ministry of Housing & Urban Affairs definition | Standard threshold classifying WorldPop 1 km² grid cells into urban vs rural. |
| Charger Dedup Radius | `spatial.dedup_distance_meters` | 50.0 | [20.0, 100.0] | meters | ASSUMPTION | Spatial clustering benchmark | Merges multi-gun connectors and cross-CPO station duplicates within 50 meters into a single physical station location. |
| Highway Segment Length | `corridors.segment_length_km` | 5.0 | [2.0, 10.0] | km | ASSUMPTION | Spatial discretization choice | Standard chainage step for national corridor analysis. |
| Highway Standard Gap | `corridors.gap_threshold_standard_km` | 25.0 | [20.0, 30.0] | km | ASSUMPTION | MoP Guidelines (14 Jan 2022), Clause 3.2 [URL](https://powermin.gov.in) | "At least one charging station on both sides of the highway at every 25 km." |
| Highway Heavy-Duty Gap | `corridors.gap_threshold_heavyduty_km` | 100.0 | [80.0, 120.0] | km | ASSUMPTION | MoP Guidelines (14 Jan 2022), Clause 3.3 [URL](https://powermin.gov.in) | "At least one fast charging station for long range/heavy-duty EVs at every 100 km (one on each side)." |

---

## 4. Hardware Sizing & Requirement Parameters

| Parameter | Key in YAML | Default Value | Plausible Range | Unit | Status | Source & URL | How to Verify (M9) |
|---|---|---|---|---|---|---|---|
| DC Fast Reference Power | `hardware.kw_ref_dc` | 60.0 | [50.0, 150.0] | kW | ASSUMPTION | Standard dual-gun CCS2 Indian public fast charger | Review BEE / CEA standard specifications. |
| AC Reference Power | `hardware.kw_ref_ac` | 7.4 | [3.3, 22.0] | kW | ASSUMPTION | Standard Type-2 AC single/dual gun public charger | Standard residential/commercial AC wallbox rating. |
| Public DC/AC Split Ratio | `hardware.dc_share` | 0.60 | [0.40, 0.80] | fraction | ASSUMPTION | Highway & commercial corridor planning target | Check PM E-DRIVE tender allocation between DC fast and AC chargers. |
| Max Substation Siting Distance | `siting.max_substation_dist_km` | 15.0 | [5.0, 25.0] | km | ASSUMPTION | Table 9.2 gate from Round-1 report | Evaluate rural grid extension cost and drop-out thresholds. |

---

## 5. Forecasting Parameters

| Parameter | Key in YAML | Default Value | Plausible Range | Unit | Status | Source & URL | How to Verify (M7) |
|---|---|---|---|---|---|---|---|
| Fleet Saturation Ceiling ($\kappa$) | `forecast.saturation_kappa` | 0.40 | [0.20, 0.60] | fraction of total fleet | ASSUMPTION | Logistic S-curve adoption ceiling | National target of 30% by 2030 (EV30@30). |
| Backtest Horizon Months | `forecast.backtest_months` | 12 | [6, 24] | months | ASSUMPTION | Rolling-origin evaluation protocol | VAHAN data held out for WAPE evaluation against naive trend. |
| Target Planning Years | `forecast.target_years` | [2026, 2028, 2030] | - | years | VERIFIED | Official Challenge timeline & PM E-DRIVE horizon | Contest requirement. |
