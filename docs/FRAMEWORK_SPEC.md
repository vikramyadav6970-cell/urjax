# Charging Adequacy Framework (CAF) v1
Principle: "sufficient" cannot be learned from data (no labels). It is defined by three transparent benchmarks, each parameterised and sensitivity-tested. ML is used only for forecasting, downscaling and traffic imputation.

Units of analysis: district (ADM2) for national view; 5-km national-highway chainage segments for corridors; 3x3 km grid cells for city drill-down.

LENS A - Capacity adequacy
 Demand_d (kWh/day, public) = sum over vehicle class c of  N[c,d] * e[c] * s[c]
   N = EV stock; e = daily energy use per vehicle (kWh/day); s = share of that energy drawn from public chargers.
 Supply_d (kWh/day) = sum over chargers i of  kW_i * 24 * u_star     (u_star = design utilisation)
   Missing kW is imputed by connector type median and flagged.
 AR_d = Supply_d / Demand_d.  AR = 1 is balanced at design utilisation.
 Default bands (configurable, sliders in UI): Critical < 0.25; Deficient 0.25-0.75; Adequate 0.75-2.0; Surplus > 2.0.
 If Demand_d is below a minimum floor, class = "Low-demand" (do not compute a noisy ratio).
 Also report raw EVs-per-charger and 4W-equivalents-per-charger, so the team's original ratio idea stays visible.

LENS B - Spatial access (policy coverage, independent of EV counts)
 B1 Urban/rural population coverage: share of WorldPop population within r_urban (3 km) of any public charger in urban pixels, and within r_rural (25 km) in rural pixels. Urban vs rural split by a population-density threshold (parameter).
 B2 Highway chainage gaps: for each NH 5-km segment, distance along the corridor to the nearest public charger (fast DC for the heavy-duty rule). Flag > 25 km and > 100 km. (Reference: MoP guidelines 14 Jan 2022 - verify wording against the primary document.)

LENS C - Peer benchmark
 Group districts into peer classes by population density and night-light intensity (tertiles). Compute percentile of AR and of B1 within class. "Bottom quartile of peers" = relative underservice flag.

GAP CLASS (rule matrix, not a black box)
 Class = worst of Lens A band and Lens B compliance. Lens C is evidence/tie-break. Classes: Critical, Underserved, Watch, Adequate, Surplus, Low-demand.

WHERE TO BUILD FIRST
 Need = normalised shortfall (kWh/day deficit and uncovered population).
 Exposure = current EV stock + forecast growth to the planning year.
 Feasibility = grid proximity (33/11 kV substation distance), brownfield (fuel stations) availability.
 Priority = Need x Exposure x Feasibility, AND a 2x2 view: Need (high/low) vs Feasibility (high/low): build now / grid-first / low priority / monitor.

REQUIREMENT ESTIMATE (per geography, per planning year T, per scenario)
 Required capacity kW_req = Demand_d,T / (24 * u_star)
 N_demand = ceil(kW_req / kW_ref) by class (DC fast ref 60 kW; AC ref 7.4 kW) using a DC/AC split parameter.
 N_coverage = chargers needed to satisfy Lens B (greedy max-coverage on uncovered population / corridor gaps).
 N_required = max(N_demand, N_coverage); Additional = max(0, N_required - existing).
 Scenarios: Low / Base / High (EV growth, utilisation, public share).

FORECAST
 EV stock by state x class, monthly 2014-May 2026. Candidates: logistic S-curve with ceiling K = kappa * total fleet; linear trend; ETS. Choose per series by rolling-origin backtest on the last 12 months (report WAPE vs naive). Downscale to districts by share (observed district/RTO data if available; else a documented proxy model from population, night lights, and observed city data), with uncertainty. District EVs are labelled "estimated" unless observed.

VALIDATION
 (1) Forecast backtest. (2) Monte-Carlo sensitivity: sample all parameters within ranges, report rank stability of top-N priority districts and class stability. (3) Face validity: known metros must not be flagged worst; zero-charger districts must be flagged under Lens B. (4) Unit sanity: a hand calculation of the national AR must agree in order of magnitude with the pipeline (rough hand estimate: 0.3-0.7; if the pipeline gives >5 or <0.05, suspect a unit bug). (5) Siting: all selected sites pass hard gates, spacing gates, and reproduce under fixed seeds.
