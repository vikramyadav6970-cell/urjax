# URJA-X — Build Prompt Pack (Challenge 1: EV Infra Map India)

Date written: 28 Nov 2026 · Finale: 16–18 Dec 2026 (≈18 days left) · Team UrjaX, TF26-EV-0417

How to use this file
1. Read Sections 1–4 yourself (10 min). They explain the plan, the known problems, and what only a human can do.
2. Paste the prompts in Section 5 into your AI IDE agent **one phase at a time, in order**. Never paste two phases together.
3. At the end of every phase, the agent prints a HANDOFF. Do the manual tasks it lists, then start the next phase.
4. If a chat gets long or the agent seems to forget things, open a new chat and paste the **RESUME prompt** (Section 6). All memory lives in files, not in the chat.
5. The demo-video prompt is in a separate file: `URJAX_VIDEO_PROMPT.md`. Use it only after P9.

---

## 1. Time plan (18 days, tight)

| Dates | Phase | Output |
|---|---|---|
| 28–29 Nov | P0 Bootstrap, P1 Data audit + integration | repo, memory files, clean unified data |
| 30 Nov–3 Dec | P2 Baseline + gap engine | district adequacy scores, gaps, sensitivity |
| 3–5 Dec | P3 Forecast + downscaling | 2030 scenarios per state/district |
| 5–8 Dec | P4 Requirement + siting + corridor gaps | charger requirement module, site recommendations |
| 6–9 Dec | P5 API, P6 Map UI | national GIS map live |
| 9–12 Dec | P7 Dashboard + planner module + exports | decision-support dashboard |
| 12–13 Dec | P8 Methodology doc + roadmap | PDF/DOCX methodology |
| 13–14 Dec | P9 Hardening, offline, jury Q&A prep | frozen demo build |
| 14–15 Dec | P10 Video | demo video |
| 15 Dec | Freeze. Only bug fixes. | |

**Cut list if you fall behind** (cut in this order): LLM planner narrator → second/third showcase geography → PDF export polish → city 3×3 km grid drill-down. Never cut: gap engine, forecast with backtest, requirement module, methodology doc.

---

## 2. The solution in one page (answer to "what is the baseline?")

**Your idea** (charger-to-EV ratio → find gaps → ML predicts future need) is the right skeleton. Two problems with it as stated:

1. **Raw EVs-per-charger is misleading in India.** About 95% of the 5.8M BOVs are two- and three-wheelers (Table 1.1 of your report). They charge mostly at home or depots and draw a few kWh/day, while a car on a highway needs a DC fast charger. Counting one e-scooter = one e-bus = one car gives a ratio that says almost every district is "critical". Your report's bands (Critical >150, Transitional 50–150, Adequate ≤50) were not derived from anything, and India's national ratio is already ≈146 (5.8M ÷ 39.6k), so the bands would flag nearly everything.
2. **ML cannot learn "sufficient".** There is no labelled data saying "this district has enough chargers". A model trained on existing chargers would only learn where chargers *already are*, which is the very bias you want to detect. So the baseline must be **defined** by transparent benchmarks, and ML is used only where there is real signal: forecasting EV growth, downscaling state data to districts, and imputing traffic between toll plazas.

**The baseline = the Charging Adequacy Framework (CAF), three independent lenses:**

- **Lens A – Capacity adequacy (physics/demand-based).** Convert EVs into daily *public* charging energy demand (vehicle category × kWh/day × share charged publicly) and compare with supply (installed kW × 24 h × design utilisation). `AR = supply ÷ demand`. AR = 1 means balanced by construction. Bands are policy parameters (sliders in the UI), not learned.
- **Lens B – Spatial access (policy-based).** Share of population within 3 km (urban) / 25 km (rural) of a public charger; highway chainage gaps >25 km and >100 km, following Ministry of Power guidelines (14 Jan 2022). This lens does not depend on EV counts at all, so it catches places with zero EVs *because* there are zero chargers.
- **Lens C – Peer benchmark (relative).** Compare each district with peers of similar urbanisation and economic activity (population density × night lights). Flags "bottom quartile among peers" without any absolute assumption.

**Decision output.** Gap class = worst of Lens A/B with Lens C as supporting evidence. **Where to build first** = Need × Exposure × Feasibility, shown as a 2×2 (Need vs Feasibility) so planners see "build now" vs "strengthen grid first". **How many** = `max(demand-driven requirement, coverage-driven requirement)`, split into DC-fast and AC, for 2026/2028/2030 under Low/Base/High scenarios.

**Defensibility.** Every parameter lives in `ASSUMPTIONS.md` with source or an explicit "ASSUMPTION" label; a Monte-Carlo sensitivity run shows whether district rankings survive parameter changes; the forecast is backtested on the last 12 months of VAHAN data. Judges score "intelligence, transparency and defensibility", not data premium (Techfest brief), so this is the strongest story.

**Keep from your report:** the three-segment idea (Highway / Urban / Remote), hard-exclusion gates, H-Unified gap repair, brownfield-first siting, the electrical sizing equations, Delhi–Jaipur case.
**Change:** add CAF as the missing front end; make weights editable and sensitivity-tested; drop OCPP/OCPI/SCADA/ISO-15118 items from scope (mention only as roadmap); use a simpler stack (React + MapLibre + FastAPI) with precomputed layers so the demo cannot lag.

---

## 3. Problems in the Round-1 report the agent must NOT carry forward

Tell your team to fix these before the jury finds them.

1. **Gate violation in Table 9.2.** The Highway gate says substation ≤ 15 km, yet sites 1–9 show 21–40 km and the text says the mean is 20.79 km. Either OSM substations are incomplete in rural Rajasthan (distances overestimated) or the gate was not applied. P1/P4 must investigate and fix, not copy the table.
2. **"700+ districts" vs data granularity.** VAHAN records in your inventory are state × vehicle-category. District EV counts are therefore *modelled*, unless you obtain RTO/district data (Manual task M3). The UI must label modelled values as "estimated".
3. **EVCR bands and the 15:1 parity target are un-sourced.** Verify against the primary BEE/NITI document before quoting (M7).
4. **Fuel outlets:** report says 3,000 sampled in Ch.1, "13,100+" in Ch.8, "80,000+ OMC stations" in Ch.7. Re-extract the full set and use the real number.
5. **Status claims written as facts** ("100% reproducible", "4K video ready", "Passed") were forward-looking. Only claim what the final build actually verifies.
6. **Remote algorithm win (R2) is partly built into the scoring** (the report admits this). Present as indicative.
7. **Quality-score gains over equal-weight scoring are tiny** (0.03–0.42 points). Do not oversell algorithm superiority; sell the framework, the gap evidence, and the policy compliance.
8. **Dates:** the report's sprint calendar (1 Nov start) has passed. Use the plan in Section 1.

---

## 4. Manual tasks (only a human can do these)

Agent also tracks these in `docs/MANUAL_TASKS.md`.

| ID | When | Task | How |
|---|---|---|---|
| M1 | Before P1 | Create the repo and put raw data in it | `git init urjax`; create `data/raw/` and copy your six folders unchanged: `Electricity-Data`, `EV-Charger`, `EV-NightLights`, `EV-Population`, `EV-Roads`, `EV-Vehicle`. Make a **private** GitHub repo and push daily. Never edit raw files. Large files (rasters, 350 MB grid) → add to `.gitignore` and keep a backup copy on a drive. |
| M2 | Before P1 ends | Get **district boundaries** (not in your folder list) | Download an India ADM2 (district) shapefile/GeoJSON, e.g. DataMeet India maps (Census-2011 districts) or geoBoundaries/GADM ADM2. Save to `data/raw/EV-Boundaries/`. Check the outline of J&K, Ladakh and Arunachal against the Survey of India depiction; this is a government-facing demo. If unsure, post it on the Techfest portal **Doubt** section (rule 11: queries by email are not entertained). Note: 2011 districts ≠ today's districts, so P1 builds a name crosswalk and you review the unmatched list. |
| M3 | During P1–P3 (nice to have) | District-level EV counts | VAHAN dashboard offers state-wise and RTO-wise views. If you can export BOV counts RTO-wise for the 10–15 largest EV states, save to `data/raw/EV-Vehicle/rto/`. Agent will supply an RTO→district template. Without it, district EVs are modelled. |
| M4 | P1 | Full fuel-outlet extraction | Agent writes an Overpass query. If its network is blocked, run it at overpass-turbo.eu, export GeoJSON, save in `data/raw/EV-Roads/fuel/`. |
| M5 | Before P2 | Source the demand parameters | Agent drafts a table of kWh/day and public-charging share per vehicle class. **You** open the cited papers/reports and mark each VERIFIED or ASSUMPTION. Do not present unverified numbers as facts. |
| M6 | Before P2 | Verify policy numbers from primary documents | MoP guidelines 14 Jan 2022 (3 km×3 km grid, 25 km highway, 100 km heavy-duty), PM E-DRIVE charger target (report says 72,300), BEE/NITI EVCR figures. Paste exact clause/page into `ASSUMPTIONS.md`. |
| M7 | Before P3 | **Human gate:** approve `ASSUMPTIONS.md` | Read it with the power-systems teammate. Agent must not continue to forecasting until you write "APPROVED" in `PROGRESS.md`. |
| M8 | Before P4 | Pick the representative geographies | Recommended: (1) national view, (2) **one deep corridor**: NH-48 Delhi–Jaipur, because the jury already saw HW_085, (3) one city, e.g. Bengaluru, (4) optional Bundelkhand. Depth on one beats breadth on four. |
| M9 | P4 | Electrical sizing review | Power-systems teammate checks the sizing equations (transformer, guns, voltage drop). |
| M10 | P6–P7 | Look at the app on your own eyes every day | Run `make dev`, click every feature, report issues to the agent with screenshots. |
| M11 | P8 | Fill team facts and AI disclosure | Rule 6 requires disclosure of AI tools, third-party software and datasets. Agent drafts `AI_DISCLOSURE.md`; you confirm it is complete and true. |
| M12 | P9 | Rehearse on the finale laptop | Run the offline demo with Wi-Fi off. Charge, power plan, backup copy on USB and in the cloud. |
| M13 | P10 | Record voice and screen | Agent gives script and shot list; you record. |

---

## 5. Prompts (paste one at a time)

### P0 — Bootstrap and memory system

````
ROLE
You are the lead engineer on "URJA-X", a nationwide EV charging infrastructure planning platform for the Techfest 2026-27 EV Infra & Green Mobility AI Challenge (Challenge 1: EV Infra Map India; judges include MHI and ICAT officials). The final live demo is 16-18 Dec 2026. Today is 28 Nov 2026. I am a beginner in ML pipelines, so explain choices briefly and keep the code simple and readable.

WHAT YOU MUST BUILD (official deliverables)
1. Functional web platform with a unified view of EV charging infrastructure.
2. Interactive national GIS map: existing chargers, coverage, identified gaps.
3. Analytical methodology document: integration, gap assessment, estimation.
4. Charger requirement estimation and recommendation module for states/districts/cities/corridors.
5. Decision-support dashboard with indicators and planning insights.
6. Demo video for at least one representative geography (separate prompt later).
7. Scalability roadmap for a nationwide planning platform.
Judging: technical robustness 25%, data quality and integration 20%, practical usability 20%, innovation 15%, scalability 10%, communication 10%. Contest rules: synthetic data must be clearly labelled; AI tools, third-party software and external datasets must be disclosed; submissions must be original work.

TASK FOR THIS SESSION (P0): set up the project skeleton and the memory system. Do NOT write analysis code yet.

STEP 1 - Inspect
- List the repo. Confirm data/raw/ exists with Electricity-Data, EV-Charger, EV-NightLights, EV-Population, EV-Roads, EV-Vehicle (and EV-Boundaries if present). Do not open large files fully; only list names, sizes, extensions.
- Read the research report if it is in docs/reference/ (URJA-X_Final_Research_Report.pdf) and the problem statement (MIH_PS_1_compressed.pdf). If they are missing, tell me to add them.

STEP 2 - Create this structure (empty folders get a .gitkeep)
urjax/
  AGENTS.md                single source of truth for agent rules (see Step 3)
  CLAUDE.md, GEMINI.md     one line each: "Read AGENTS.md first and follow it."
  Makefile                 targets: setup, data, baseline, forecast, siting, api, web, dev, test, export
  docs/
    CONTEXT.md             stable project brief (< 250 lines)
    FRAMEWORK_SPEC.md      the analytical framework (Step 4, copy verbatim)
    PROGRESS.md            running log + current phase + next step + HANDOFF
    DECISIONS.md           numbered decision log (date, decision, why, alternatives)
    ASSUMPTIONS.md         parameter registry (name, value, range, unit, source, status VERIFIED|ASSUMPTION|SYNTHETIC, owner)
    DATA_CATALOG.md        one section per dataset (filled in P1)
    KNOWN_ISSUES.md        bugs, data problems, report inconsistencies
    MANUAL_TASKS.md        tasks only the human can do, with exact steps and status
    METHODOLOGY.md         living deliverable, grown chapter by chapter
    SCALABILITY_ROADMAP.md living deliverable (filled in P8)
    AI_DISCLOSURE.md       AI tools, libraries, datasets used (kept current)
    reference/             the two PDFs
  data/raw/ (READ-ONLY, never modify), data/interim/, data/processed/, data/exports/
  pipeline/                numbered scripts 01_..., 02_... each runnable alone and idempotent
  engine/                  pure-Python library: adequacy.py, access.py, peers.py, classify.py, forecast.py, requirement.py, siting/, sizing.py, params.py
  api/                     FastAPI app
  web/                     React + Vite + TypeScript + MapLibre GL JS + Recharts + Tailwind
  tests/
  config/params.yaml       all tunable parameters; engine reads only from here

STEP 3 - Write AGENTS.md with these rules (verbatim intent)
1. At the start of every session read, in order: AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, then the docs the prompt names. Do not start work before doing this.
2. At the end of every session: update PROGRESS.md (what was done, what is next, open problems), DECISIONS.md, ASSUMPTIONS.md, KNOWN_ISSUES.md, MANUAL_TASKS.md, the relevant METHODOLOGY.md section, AI_DISCLOSURE.md; run tests; git commit with a clear message; print a HANDOFF (max 15 lines) plus any manual tasks for me.
3. Never fabricate data, sources, citations, or results. If something is unknown, write UNKNOWN and add it to MANUAL_TASKS.md. Synthetic or modelled values must carry a flag column (is_synthetic / is_estimated) and be labelled in the UI.
4. Never modify data/raw. All transformations are scripts that read raw and write interim/processed, and can be re-run from scratch with `make data`.
5. Every tunable number lives in config/params.yaml and is registered in ASSUMPTIONS.md with source and status. No magic numbers in code.
6. Every number shown in the UI or methodology must be traceable to a file, a script, and a parameter set. Store a run manifest (git hash, params hash, data file hashes, timestamp) in data/processed/manifest.json.
7. CRS: store EPSG:4326; do distance/area work in EPSG:7755 (WGS 84 / India NSF LCC). Say which CRS each file uses.
8. Prefer simple, explainable methods over complex ones. Add complexity only if a test shows it helps. Every function gets a docstring with units.
9. Write tests for engine functions (units, edge cases, tiny hand-computable examples). A phase is not done until `make test` passes.
10. Performance budget: map interactions under 100 ms; precompute heavy things. Ship only reduced layers to the browser (never the 1.7M-feature power layer or the full OSM road network).
11. Keep the repo runnable offline. Cache any downloads in data/raw or data/interim.
12. Context hygiene: keep CONTEXT.md under 250 lines; move detail into the other docs; when PROGRESS.md exceeds 300 lines, summarise old entries into a "History summary" section.
13. Ask me a question only when blocked; otherwise choose a sensible default, log it in DECISIONS.md, and continue. Batch questions.
14. Security: no API keys in code or git; use .env (git-ignored) and .env.example.
15. Honesty in language: label results "indicative" where evidence is weak. Do not claim "validated", "reproducible" or "passed" unless a test or script demonstrates it.

STEP 4 - docs/FRAMEWORK_SPEC.md (copy this text exactly)
-- begin --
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
-- end --

STEP 5 - docs/CONTEXT.md
Write a concise brief containing: goal, deliverables, judging criteria, rules, team (UrjaX: Vikram, Priyansh (leader), Samarth, Niyati, Vishal), dates, data folders and what each is believed to contain (to be confirmed in P1), architecture and chosen stack (Python 3.11, GeoPandas, Shapely 2, rasterio, DuckDB/Parquet, scikit-learn, statsmodels, FastAPI; React+Vite+TS+MapLibre GL JS+Recharts+Tailwind), the framework summary (3 lenses), the phase list P0-P10 with status checkboxes, glossary (BOV, EVCR, AR, CAF, DISCOM, NH, MoP, MHI, ICAT, VAHAN, OMC), and the "known problems in the Round-1 report" list below.
Known report problems: (1) Table 9.2 sites violate the <=15 km substation gate; (2) VAHAN is state x category, so district EVs are modelled unless RTO data exists; (3) EVCR bands and 15:1 target are un-sourced; (4) fuel-outlet counts inconsistent (3,000 / 13,100 / 80,000); (5) status claims in Ch.8.10 were forward-looking; (6) Remote algorithm advantage partly built into scoring; (7) quality-score gains over equal-weights are tiny.

STEP 6 - Seed the other docs
- ASSUMPTIONS.md: a table with the CAF parameters and these STARTING VALUES, each marked ASSUMPTION (no source yet; do not present as fact): per-vehicle daily energy e (kWh/day) 2W 1.2 [0.8-2.0], 3W 6.0 [4-10], 4W 7.0 [5-10], bus 200 [100-300], other 10 [5-20]; public-charging share s: 2W 0.15 [0.05-0.30], 3W 0.15 [0.05-0.30], 4W 0.35 [0.2-0.6], bus 0.05 [0-0.2], other 0.20 [0.05-0.4]; design utilisation u_star 0.15 [0.10-0.25]; r_urban 3 km; r_rural 25 km; urban density threshold 400 persons/km2 [200-1000]; highway gaps 25 km and 100 km; AR bands above; DC/AC split TBD; kW_ref DC 60, AC 7.4. For each, add a "how to verify" note. Search the web for sources where possible and record URLs, but keep status ASSUMPTION until I verify (manual task M5).
- config/params.yaml mirroring the table.
- MANUAL_TASKS.md: create entries M1-M13 as follows: M1 repo and raw data placement; M2 district boundaries; M3 RTO-wise district VAHAN (optional); M4 fuel outlets full extraction; M5 verify demand parameters; M6 verify policy numbers; M7 approve ASSUMPTIONS.md (gate before forecasting); M8 choose representative geographies; M9 electrical sizing review; M10 daily manual click-through; M11 confirm AI disclosure; M12 rehearse on finale laptop offline; M13 record voice/screen. Give each: when, why, exact steps, status.
- METHODOLOGY.md: create the chapter skeleton with headings only: 1 Problem and scope; 2 Data and integration; 3 Baseline framework (CAF); 4 Gap assessment; 5 Forecasting and downscaling; 6 Requirement estimation; 7 Siting and corridor repair; 8 Validation and sensitivity; 9 Limitations and assumptions; 10 Reproducibility; Appendices A assumptions, B data catalog, C AI disclosure. Add a one-line "status" under each heading.
- AI_DISCLOSURE.md: list the AI coding agent used (name it), plus every library and dataset as they get added.
- Makefile with the targets named above (they may be stubs that print "not implemented yet").
- .gitignore (data/raw, data/interim, large rasters, .env, node_modules, venv), .env.example, requirements.txt or pyproject.toml, a Python venv, `make setup` that installs everything. Verify `make setup` and `make test` run (one smoke test is enough).

DEFINITION OF DONE
All files exist and are non-empty where specified; `make setup` and `make test` pass; first git commit made; PROGRESS.md says "P0 done; next P1". Print the HANDOFF and list manual tasks M1, M2, M4 for me to do now.
````

---

### P1 — Data audit, standardisation and integration

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/FRAMEWORK_SPEC.md, docs/MANUAL_TASKS.md. Confirm M1 and M2 are done (data/raw/* and district boundaries). If M2 is missing, continue with everything else and add a loud note to PROGRESS.md.

GOAL (P1): turn the raw folders into one clean, documented, reproducible geospatial database that the rest of the project reads. This phase decides the "Data Quality & Integration" score (20%), so be rigorous and honest about problems.

TASKS
1. AUDIT every file under data/raw (Electricity-Data, EV-Charger, EV-NightLights, EV-Population, EV-Roads, EV-Vehicle, EV-Boundaries). For each dataset write a section in docs/DATA_CATALOG.md: path, format, CRS, row/feature count, bounding box, key columns with dtype, null rates, duplicates, value ranges, temporal coverage, source and licence/attribution (from filenames/metadata; mark UNKNOWN otherwise), and quality problems found. Build the audit with a script (pipeline/01_audit.py) that regenerates a JSON summary, so the catalog is not hand-typed.
2. CHARGERS: standardise state/district/city names; fix coordinates (swapped lat/lon, zeros, points outside India); deduplicate across BEE EV Yatra and Open Charge Map using a distance threshold (e.g. 50 m) plus operator/name similarity; keep a `source` column and a `dedup_group_id`. Standardise charger_type (AC slow / AC fast / DC fast / DC ultra), connector, kW (impute missing from connector type median, flag `kw_imputed`), n_connectors, ownership. Output data/processed/chargers.parquet and chargers.geojson. Report counts before/after dedup (the report says 39,641 records, 12,033 DC and 27,608 AC; reconcile or explain differences).
3. ADMIN BOUNDARIES: load district polygons, repair invalid geometries, simplify a copy for the web (keep an unsimplified copy for analysis), build a state layer. Build a **name crosswalk** between boundary districts and the district names in chargers and VAHAN/OpenCity data (fuzzy matching with rapidfuzz plus manual overrides file config/district_crosswalk.csv). Write the unmatched/ambiguous list to docs/KNOWN_ISSUES.md and to MANUAL_TASKS.md for human review (districts split after 2011 are expected).
4. VEHICLES (VAHAN): clean to a tidy table: state, (district/RTO if present), vehicle_class (map to 2W, 3W, 4W, bus, other), fuel (keep BOV), year, month, count. Build monthly series and cumulative stock per state x class. Check totals against 5,802,870 BOV and the category table in the report; explain differences. Detect the actual granularity. State clearly in DATA_CATALOG whether district-level observed EV counts exist. Also load the city-level OpenCity data if present.
5. POPULATION (WorldPop raster): verify CRS/resolution/nodata; compute district zonal sums and density (use exactextract or rasterstats; document the method); also produce an urban/rural pixel mask using the density threshold parameter; save a reduced-resolution raster or a point grid (e.g. 1 km centroids with population) for access analysis.
6. NIGHT LIGHTS (VIIRS): same checks; district mean/sum radiance and a normalised 0-1 index (log-scaled; state the method).
7. ROADS (OSM/Geofabrik): extract national highways, expressways, trunk roads only (use `ref` like NH-xx, highway=motorway/trunk). Build a clean **corridor layer**: merge to named corridors (NH-44, NH-48, ...), then cut into 5-km chainage segments with a segment_id, corridor, chainage_km, lanes, centroid. Keep a simplified version for the web. Also load toll plazas (IHMCL/NHAI) with the January 2026 counts; keep monthly totals clearly labelled as monthly, not AADT. Fuel stations: if only the 3,000 sample exists, write the Overpass query (pipeline/overpass_fuel.md) for the full set and add M4 status; use what exists meanwhile.
8. ELECTRICITY: reduce the huge power layers to what analysis needs: substations (power=substation) with voltage where available, and transmission/distribution lines >= 33 kV (and 11 kV only if reliable). Build a KD-tree/STRtree and precompute, for every charger, candidate site, road segment and urban grid cell: distance to nearest substation (km) and nearest >=33 kV line. Warn that OSM distribution data is incomplete in rural areas, so distances are upper bounds; add a `grid_data_confidence` flag (e.g. by local substation density) so the siting gate does not unfairly reject sites in poorly mapped areas.
9. INTEGRATE into a DuckDB/Parquet "analysis store" at data/processed/: tables chargers, districts (with population, density, nightlights, existing charger counts/kW by type, EV stock by class [observed or estimated flag], substation stats), corridors_segments (with traffic, nearest charger distance, nearest substation distance), candidate_sites (toll plazas, fuel outlets, NH 5-km nodes, urban grid cells) each with its derived attributes, urban_grid_cells (3x3 km) for big cities only (top ~15 cities by population to bound size).
10. DATA QUALITY REPORT: a single page (docs/DATA_QUALITY_REPORT.md plus figures) with coverage maps, missingness, duplicates, and a table of "what each layer can and cannot support". This feeds METHODOLOGY chapter 2.
11. Fill METHODOLOGY.md chapter 2 and AI_DISCLOSURE.md (datasets, libraries). Register all new parameters (dedup distance, density threshold, chainage length) in ASSUMPTIONS.md/params.yaml.
12. Tests: row counts non-zero, no points outside India's bbox, no invalid geometries, key joins have >= 95% match (or documented), CRS declared, manifest written.

DEFINITION OF DONE
`make data` rebuilds everything from data/raw; tests pass; DATA_CATALOG.md complete; KNOWN_ISSUES.md lists every unmatched name and data gap; PROGRESS.md updated; commit. In the HANDOFF list exactly which of M2, M3, M4 remain and what I should do. Also tell me the 5 most worrying data problems you found.
````

---

### P2 — Baseline, gap assessment and sensitivity (the core)

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/FRAMEWORK_SPEC.md, docs/ASSUMPTIONS.md, docs/DATA_CATALOG.md, docs/KNOWN_ISSUES.md.

GOAL (P2): implement the Charging Adequacy Framework (Lenses A, B, C), the gap classes, the priority index, and the sensitivity analysis. This answers "how does the system know an area is sufficient or needs more?" and must be defensible in front of MHI/ICAT.

IMPORTANT: Demand parameters are still ASSUMPTION unless I have marked them VERIFIED (manual tasks M5/M6). Implement everything parameter-driven so values can change without code changes. Do not hard-code. Show status (VERIFIED/ASSUMPTION) next to every parameter in outputs.

TASKS
1. engine/params.py: load config/params.yaml with validation (ranges), expose a frozen Params object, and a function to sample parameter sets within ranges for Monte Carlo.
2. engine/adequacy.py (Lens A): demand per district from EV stock x e x s; supply per district from chargers (kW x 24 x u_star); AR; bands; Low-demand floor; raw EVCR; 4W-equivalents per charger. Vectorised, unit-tested with a tiny hand-computable example (e.g. 100 2W, 10 4W, 5 chargers of 7.4 kW).
3. engine/access.py (Lens B): B1 population coverage within r_urban/r_rural using the 1 km population grid and a KD-tree on chargers (compute in EPSG:7755); per district percentage plus the list of uncovered population pockets (cluster them; these become "coverage gap polygons/points" for the map). B2 corridor gaps: for each corridor, order chargers by chainage, compute the gap between successive chargers (all chargers for the 25 km rule, DC-fast for the 100 km rule), and output gap intervals (corridor, start_km, end_km, length_km, severity) plus per-segment distance-to-nearest-charger.
4. engine/peers.py (Lens C): peer classes and within-class percentiles.
5. engine/classify.py: gap class via the rule matrix; Need, Exposure, Feasibility, Priority; the 2x2 quadrant label; short human-readable reason string per district ("AR 0.18, 34% of population beyond 3 km; peers' median AR 0.9; grid-ready: yes"). Exposure for now uses current stock; P3 will plug in forecasts, so design the function to accept a stock table for any year.
6. Sensitivity (engine/sensitivity.py): Monte Carlo (e.g. 500 draws) over all parameters within ranges; outputs per district: probability of each class, rank stability of top-N priority, and which parameter drives the most variance (simple one-at-a-time tornado is enough). Write results to data/processed/sensitivity.parquet and figures to docs/figures/.
7. Run the full pipeline nationally (pipeline/20_baseline.py) and write data/processed/district_gap.parquet and geojson, corridor_gaps.parquet, coverage_gap_points.parquet, state_summary.parquet.
8. SANITY CHECKS (must be in tests and printed): a hand estimate of national AR is roughly 0.3-0.7; if your result is >5 or <0.05, find the unit bug before continuing. Known metros must not rank among the worst on Lens A; districts with zero chargers must be flagged by Lens B; compare class distribution with and without Lens B; compute Spearman correlation between existing charger density and demand proxy and discuss it.
9. Write a plain-language "Why is this district flagged?" explanation generator (templated, no LLM) used later by the UI.
10. METHODOLOGY chapters 3, 4 and 8 (sensitivity part): equations, parameter table with status, the reasoning for each lens, why ML is not used to define sufficiency, limitations. Include 3-5 figures (national AR choropleth, corridor gap bars, tornado, class counts). Update ASSUMPTIONS.md, DECISIONS.md.

DEFINITION OF DONE
`make baseline` regenerates outputs; tests pass; a summary table of classes by state is in PROGRESS.md; METHODOLOGY chapters 3-4 drafted; commit. In the HANDOFF give me: the national AR, the 10 highest-priority districts and why, the 5 most parameter-sensitive findings, and manual task M7 (I must approve ASSUMPTIONS.md before P3).
````

---

### P3 — Forecasting and district downscaling

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/FRAMEWORK_SPEC.md, docs/ASSUMPTIONS.md. Check PROGRESS.md for the word APPROVED from manual task M7. If it is missing, stop and ask me to review ASSUMPTIONS.md first.

GOAL (P3): forecast EV stock to 2030 (state x vehicle class) with an honest backtest, downscale to districts with uncertainty, and feed forecasts into the requirement logic. Keep methods simple and explainable. I am a beginner at ML, so explain each method in two sentences in METHODOLOGY chapter 5.

TASKS
1. engine/forecast.py. For each state x class series (monthly cumulative BOV stock, 2014 to May 2026), fit three candidates: (a) logistic S-curve with ceiling K = kappa x total registered fleet of that state/class (kappa is a scenario parameter), (b) linear trend on the recent 24 months, (c) ETS/Holt damped trend (statsmodels). Handle short or zero series (new states, buses) with a fallback to the national class growth shape scaled by state share.
2. Backtest by rolling origin: train through May 2025, test June 2025-May 2026 (also a second origin one year earlier if data allows). Report WAPE and MAPE per model, per class, and for the national total; compare with a naive "last value + last 12-month growth" benchmark. Choose the best model per series by backtest, but prefer the simpler model when errors are within a small margin (log this rule in DECISIONS.md). Save the backtest table and a figure.
3. Uncertainty: residual bootstrap or backtest-error-based prediction intervals. Scenarios for 2028 and 2030: Low (slower adoption, lower kappa), Base, High (aligned with PM E-DRIVE-style acceleration). Scenario multipliers are parameters in params.yaml and ASSUMPTIONS.md, and must be labelled as scenario assumptions, not predictions.
4. Downscaling to districts (engine/downscale.py): if observed district/RTO data exists (manual task M3), use observed shares. Otherwise build a documented proxy model: district share of state stock from population, night-light index, urban share, and calibration against the cities with observed registrations (OpenCity). Validate by leave-one-city-out error. District EV values must carry `is_estimated=True` and an uncertainty band. Do not use existing charger counts as a predictor (circularity: it would hide the gaps we want to find); log this in DECISIONS.md.
5. Plug forecasts into engine/classify.py and engine/requirement.py: Exposure uses forecast growth; the demand side of the requirement estimate uses stock for the planning year T under the chosen scenario.
6. engine/requirement.py (first version): implement N_demand, N_coverage (use a simple greedy max-coverage on uncovered population/corridor gaps for now; P4 will refine siting), N_required, Additional, for any geography (national/state/district) x year x scenario. Output also the required capacity in MW and an indicative investment range using parameters (cost per DC charger, per AC charger, grid cost per km from the report: Rs 15 lakh bay + Rs 12.5 lakh/km for 33 kV, flagged ASSUMPTION until verified). Present costs as indicative ranges.
7. Write data/processed/forecast_state.parquet, forecast_district.parquet, requirement_district_{scenario}_{year}.parquet, backtest.parquet. Add tests: forecast monotonic non-decreasing for cumulative stock, ceilings respected, shares sum to 1 within each state, scenario ordering Low <= Base <= High.
8. METHODOLOGY chapters 5 and 6, plus the validation part of chapter 8 (backtest). Update ASSUMPTIONS, DECISIONS, KNOWN_ISSUES (e.g. series with poor backtest).

DEFINITION OF DONE
`make forecast` works; backtest error reported honestly (even if bad: say which series are unreliable and mark them "indicative"); tests pass; PROGRESS updated; commit. HANDOFF: national 2030 Low/Base/High stock by class, additional chargers required nationally under each scenario, the 5 states with the largest additional requirement, and the weakest-forecast series.
````

---

### P4 — Siting engine, corridor repair, capacity sizing (port from the report, with fixes)

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/FRAMEWORK_SPEC.md, docs/DATA_CATALOG.md, docs/KNOWN_ISSUES.md and the research report in docs/reference/ (Chapters 2, 3, 5, 6, 7, 8.5, 9).

GOAL (P4): given a geography and a number of chargers to add (from the requirement module), recommend WHERE, with explainable scoring, hard gates, and electrical sizing. Reuse the report's design but fix its defects and keep it simple.

TASKS
1. engine/siting/: three segment solvers sharing one interface solve(candidates, N, params) -> ranked sites + reasons:
   - Highway: weighted scoring with the report's Highway weights (traffic 28, charger gap 22, grid 20, corridor tier 12, EV adoption 8, brownfield 5, night lights 3, population 2) + 5 km spacing gate + H-Unified gap repair (if a corridor gap > 100 km remains, insert the best candidate inside the largest gap and drop the weakest elsewhere; up to 2 passes).
   - Urban: weighted scoring or TOPSIS (report's Urban weights) with a 1 km spacing gate; the report found U1 and U2 statistically tied, so implement plain weighted scoring and make TOPSIS optional.
   - Remote: fuel-station (OMC brownfield) greedy that fills the longest charger gaps first, with the report's Remote weights as tie-breakers.
   All weights come from config/params.yaml and are editable in the UI. Report weights are provisional defaults, not "empirically proven": state that in the docs.
2. Hard gates (report Table 3.1) as configurable parameters, applied BEFORE scoring. FIX the defect from report Table 9.2: sites with substation distance above the gate must be rejected, unless `grid_data_confidence` is low, in which case keep them but flag "grid distance uncertain: OSM coverage poor" and require field verification. Never output a site that silently violates a gate. Add a test that proves no output site violates its gates.
3. Candidate generation: NH 5-km nodes, toll plazas, fuel outlets for highways; fuel outlets and grid cells for urban; fuel outlets only for remote. Traffic at candidates with no toll plaza nearby is imputed by inverse-distance weighting from the nearest plazas (document as imputation, with a flag and sensitivity test as in the report).
4. engine/sizing.py: electrical sizing from the report Section 8.5: daily energy = traffic x EV share x top-up probability x charge fraction x battery kWh; number of DC guns from hours and concurrency; transformer size = ceil of (connected kW / power factor) x diversity, snapped to 160/315/500/1000 kVA; grid capex = bay + distance x per-km cost; feeder voltage-drop check; M/M/c queue check that peak utilisation rho <= 0.7. Every constant goes to params.yaml and ASSUMPTIONS.md. Mark them ASSUMPTION until the power-systems teammate verifies (manual task M9). Output a human-readable "turnkey spec" per site, e.g. "4 x 60 kW CCS-2, 315 kVA transformer, grid capex Rs X lakh (indicative)".
5. Corridor module: for any selected corridor and N, recompute gaps before/after, show the before/after maximum gap, traffic captured, compliance with 25 km and 100 km rules, and which gaps cannot be repaired (no feasible candidate) with the reason.
6. Recommendation record schema (one row per recommended site): site_id, lat, lon, segment, rank, score, per-criterion contributions (for explainability), gate results, nearest substation km, grid confidence, brownfield flag, forecast demand, recommended spec, capex range, rationale string, is_estimated flags.
7. Showcase runs: run and save results for the geographies I chose in manual task M8 (default: NH-48 Delhi-Jaipur stretch around Behror-Kotputli, Bengaluru urban, one remote block such as Jhansi-Banda). For the NH-48 corridor reproduce a before/after like the report's HW_085 case but with CORRECT gates; if the numbers differ from the report, record the difference and the reason in KNOWN_ISSUES.md.
8. Tests: gates, spacing, determinism under a fixed seed, sizing arithmetic on hand examples, gap repair never increases the maximum gap, output schema.
9. METHODOLOGY chapter 7 (siting, gates, weights, repair, sizing, limits) plus chapter 6 final form (how requirement and siting connect). Update ASSUMPTIONS, DECISIONS.

DEFINITION OF DONE
`make siting` produces recommendation files for the showcase geographies; tests pass; docs updated; commit. HANDOFF: before/after for the NH-48 case, list of sites with uncertain grid data, and manual task M9 for the power-systems teammate.
````

---

### P5 — Backend API

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/FRAMEWORK_SPEC.md and the engine/ and data/processed/ outputs.

GOAL (P5): a small, fast FastAPI service that serves precomputed layers and recomputes cheap things live (parameter sliders, scenario changes, requirement estimates, siting for a selected geography). Everything must also run offline on a laptop.

TASKS
1. api/main.py with Pydantic schemas, CORS for the dev frontend, OpenAPI docs at /docs. Load data/processed into memory at startup (DuckDB or pandas). Include /health and /manifest (returns run manifest, data versions, parameter hash).
2. Endpoints (versioned /api/v1):
   - GET /layers/chargers (filters: state, type, kW min, operator; return GeoJSON, compact precision), /layers/districts?metric=ar|evcr|coverage|priority|class&scenario=&year=, /layers/states, /layers/corridors, /layers/corridor-gaps, /layers/coverage-gaps, /layers/candidates?segment=, /layers/substations (reduced, zoom-limited).
   - GET /summary/national and /summary/state/{state}: KPIs (chargers, DC/AC, EVs by class, AR, coverage %, classes count, top priorities).
   - GET /districts/{id}: detail with explanation string, lens values, peer percentile, sensitivity probabilities, forecasts.
   - POST /recompute/gap: body = parameter overrides (e_c, s_c, u_star, bands, radii, scenario, year) -> district metrics (vectorised, must answer < 300 ms for ~700 districts; Lens B coverage precomputed per radius and reused).
   - POST /estimate/requirement: geography (national/state/district/corridor), year, scenario, overrides -> required, existing, additional, MW, indicative capex range.
   - POST /siting/recommend: geography, N, segment type, weight overrides -> ranked sites with reasons, gate results, spec (calls engine/siting).
   - GET /export/tender.csv and /export/dpr.pdf for a selected geography (PDF via Jinja2 + WeasyPrint or ReportLab; include assumptions, method note, data sources, date, and the 'indicative' disclaimer).
   - GET /methodology (serves docs/METHODOLOGY.md rendered) and /assumptions (params with status).
3. Response metadata: every response includes `data_version`, `params_hash`, and `is_estimated` flags where relevant.
4. Caching (functools/lru or simple dict) and gzip. Payload budget: chargers layer under about 6 MB gzipped; if larger, provide bbox/zoom filtering.
5. Tests with pytest + httpx for each endpoint (schema, status, edge cases such as unknown district, empty geography, N=0).
6. Document endpoints in docs/API.md (short). Update PROGRESS, DECISIONS, AI_DISCLOSURE.

DEFINITION OF DONE
`make api` starts the server; tests pass; manual check: open /docs and try 3 endpoints; commit. HANDOFF: endpoint list with measured response times.
````

---

### P6 — Frontend part 1: the national interactive GIS map

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/API.md. Use the frontend-design skill or equivalent design guidance if your IDE has one.

GOAL (P6): the interactive national GIS map, the first thing the jury sees. It must feel fast, clear and government-grade, not like a toy.

STACK: React + Vite + TypeScript + MapLibre GL JS + Tailwind. State in Zustand or React context. Talk to the API; configure the base URL in .env.

TASKS
1. App shell: top bar (project name URJA-X, data version badge, mode toggle "Citizen / Planner"), left layer panel, right detail drawer, bottom status bar (current filters, zoom, # visible features). Responsive down to a laptop 1366x768; projector-friendly (large type option).
2. Map layers (toggle + legend + opacity):
   - Existing chargers: clustered points at low zoom, coloured/sized by type (AC / DC fast / ultra), operator filter, power filter, public/private filter.
   - District choropleth with a metric switch: Adequacy Ratio, EVs per charger, population coverage %, Priority index, Gap class. Colour-blind-safe palette; legend shows bands and the parameter status ("assumption-based").
   - Highways with corridor gaps highlighted (25 km and 100 km severities) and chainage tooltips.
   - Coverage-gap pockets (uncovered population clusters).
   - Candidate and recommended sites (appear after a recommendation run).
   - Optional: substations/grid (zoom >= 9 only), night lights, population heat.
   - Basemap: online tiles by default, with an OFFLINE style fallback (state/district outlines only) toggled automatically when the network fails or via ?offline=1.
3. Interactions: hover tooltip; click district -> drawer with class, lens values, plain-language reason, peer percentile, 2030 forecast, requirement estimate, "Recommend sites" button; click charger -> operator, type, kW, connectors; search box (state/district/city/corridor); fly-to; "Reset view"; shareable URL state (layers, metric, geography, scenario).
4. Parameter and scenario controls on the map: scenario (Low/Base/High), planning year (2026/2028/2030), and an "Assumptions" panel with sliders for e, s, u_star and band thresholds that call POST /recompute/gap and update the choropleth live. Show a small "ASSUMPTION" chip near unverified parameters.
5. Honest labelling: modelled district EV counts show an "estimated" badge; a footnote with data sources and dates; map boundary disclaimer text (to be finalised after manual task M2 check).
6. Performance: 60 FPS panning with 40k chargers; use vector layers + clustering; avoid re-rendering the whole React tree on map moves; lazy-load heavy layers.
7. Accessibility and polish: keyboard focus, aria labels, contrast, loading skeletons, error toasts, empty states.
8. Playwright smoke tests: app loads, layers toggle, metric switch changes legend, district click opens the drawer.
9. Update PROGRESS, DECISIONS, AI_DISCLOSURE (list every npm library).

DEFINITION OF DONE
`make dev` starts API + web; Playwright smoke tests pass; screenshots saved in docs/figures/ui/; commit. HANDOFF: list of what to click for the manual check M10, and any visual issues you are unsure about.
````

---

### P7 — Frontend part 2: decision-support dashboard, planner module, exports

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/API.md, docs/FRAMEWORK_SPEC.md.

GOAL (P7): the decision-support dashboard and the Charger Requirement & Recommendation module that MHI, ICAT and state planners would actually use.

TASKS
1. Dashboard page (tab next to the map, sharing state):
   - National KPI cards: public chargers (DC/AC), BOVs by class, national AR, % population within 3 km / 25 km, number of Critical/Underserved districts, additional chargers needed by 2030 (Low/Base/High).
   - Rankings: top/bottom districts by priority and by AR, filterable by state; "Need vs Feasibility" 2x2 scatter with labelled quadrants (build now / grid first / monitor / low priority).
   - Inequality: Lorenz curve and Gini of chargers vs EVs (and vs population) across districts.
   - State drill-down: state profile with adoption trend, forecast fan chart (Low/Base/High with intervals), charger growth needed, class mix.
   - Corridor panel: list of corridors with longest gap, number of >25 km and >100 km gaps, compliance badge.
   - Sensitivity panel: for the selected district, bar showing probability of each class under parameter uncertainty; tornado of parameter influence.
2. Planner module ("Requirement & Recommendations"): choose geography (state/district/city/corridor), year, scenario, optional budget cap or N -> shows required vs existing vs additional (DC/AC), MW, indicative capex range, then "Recommend sites" -> map pins + table with rank, score breakdown (stacked bars), gates passed, grid distance and confidence, brownfield, turnkey spec, rationale. Allow weight sliders per segment type and show how the ranking changes.
3. Before/after comparison for a corridor (max gap, traffic captured, compliance).
4. Export: tender schedule CSV and a one-page DPR-style PDF for the chosen geography (calls the API). PDF has: scope, method note, assumptions with status, data sources, results, caveats, generated-on date.
5. Methodology and Assumptions pages inside the app (render docs/METHODOLOGY.md and the parameter register) so judges can see transparency in the product.
6. Optional ONLY if time remains and P8 not started: "Planner Copilot" panel. A Claude API call receives ONLY structured JSON from our engine (district metrics, reasons, recommendations) and writes a 3-sentence plain-language summary. Never let the model invent numbers: validate that every number in the output appears in the input JSON; fall back to the templated explanation when offline or on failure. Disclose it in AI_DISCLOSURE.md. Do not build this if it risks the demo.
7. Tests: Playwright flows for (a) choose Rajasthan -> see requirement -> recommend 20 highway sites -> export CSV, (b) change u_star slider and see class counts change, (c) offline mode still loads.
8. Update PROGRESS, DECISIONS, AI_DISCLOSURE; save UI screenshots to docs/figures/ui/.

DEFINITION OF DONE
All flows work end-to-end on real outputs; tests pass; exports open correctly; commit. HANDOFF: demo click-path (10 steps) that I can follow, and anything that looks inconsistent between dashboard numbers and methodology numbers.
````

---

### P8 — Analytical methodology document, scalability roadmap, disclosure

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md and ALL of docs/ (METHODOLOGY.md, ASSUMPTIONS.md, DATA_CATALOG.md, DATA_QUALITY_REPORT.md, DECISIONS.md, KNOWN_ISSUES.md, SCALABILITY_ROADMAP.md, AI_DISCLOSURE.md), docs/figures, and the run manifest.

GOAL (P8): finalise the "Analytical methodology document explaining the approach used for integration, gap assessment, and estimation" and the "Scalability roadmap". Both must match what the code actually does. Numbers in the text must be pulled from data/processed outputs by a script, not typed by hand.

TASKS
1. Build docs/build_methodology.py that assembles docs/METHODOLOGY.md with auto-inserted numbers and figures from data/processed (so re-running `make export` keeps the document in sync). Final structure:
   1 Problem, users and scope; 2 Data sources and integration (layers, CRS, cleaning, dedup, name crosswalk, quality, what each layer supports); 3 Baseline framework (CAF) with equations and parameter table incl. VERIFIED/ASSUMPTION status; 4 Gap assessment (lenses, classes, priority index, 2x2); 5 Forecasting and downscaling (methods, backtest table, scenarios); 6 Requirement estimation (equations, example worked by hand for one district); 7 Siting and corridor repair (gates, weights, solvers, sizing, example); 8 Validation and sensitivity (backtest, Monte Carlo, face validity, sanity checks, results); 9 Limitations and open questions (honest: modelled district EVs, OSM grid completeness, single-month traffic, no transformer headroom, assumption-based demand parameters); 10 Reproducibility (manifest, seeds, make targets, how to rerun); Appendix A assumptions register; B data catalog summary; C AI and tool disclosure; D glossary.
2. Include a 1-page executive summary at the top, written for a non-technical official, with 5 key findings drawn from real outputs (national AR, number of underserved districts, longest corridor gaps, 2030 requirement range, most sensitive assumption).
3. Add "How this answers the brief" table mapping each official deliverable to the module, screen, and file.
4. docs/SCALABILITY_ROADMAP.md: phases (a) prototype -> (b) all-India with district RTO data and monthly VAHAN refresh -> (c) live CPO data via OCPI/OCPP and state nodal agency feeds -> (d) DISCOM transformer headroom integration -> (e) tender/DPR integration with PM E-DRIVE and extension to freight corridors and other segments. For each: data, engineering effort, owners (MHI, ICAT, state nodal agencies, DISCOMs, CPOs), risks, and what in today's architecture already supports it (modular engine, params, API versioning). Also: compute scaling (precomputation, tiling), data governance, update cadence, and a cost/effort estimate marked as rough.
5. Finish AI_DISCLOSURE.md: every AI tool, library with version, and dataset with source and licence; synthetic or modelled data listed explicitly.
6. Export METHODOLOGY to PDF and DOCX (pandoc or WeasyPrint) in data/exports/, with a clean cover page: team name, team ID TF26-EV-0417, institution, date. Check the PDF visually (render pages to images and inspect for broken tables/figures).
7. Consistency audit: grep all numbers in METHODOLOGY and in the UI against the manifest; list mismatches and fix. Re-check every claim against the "honesty" rule (15) in AGENTS.md.

DEFINITION OF DONE
`make export` regenerates the PDF/DOCX; consistency audit has zero mismatches; commit. HANDOFF: manual task M11 (I confirm disclosure and team facts) and a list of 5 claims that I should double-check with a human expert.
````

---

### P9 — Hardening, offline demo, jury Q&A rehearsal

````
Read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/KNOWN_ISSUES.md, docs/METHODOLOGY.md.

GOAL (P9): freeze a demo build that cannot fail on stage, and prepare for jury questions.

TASKS
1. Freeze: tag git `demo-freeze-v1`; lock dependency versions (requirements lock, package-lock); write `make demo` (one command that starts API + web in production mode from precomputed data) and `make demo-offline` (no internet required, offline basemap, copies of all layers). Add a `?demo=1` mode that pre-selects the showcase geography and hides unfinished panels.
2. Performance pass: measure map FPS, API latency, initial load; fix anything above budget (map interaction < 100 ms, recompute < 300 ms, first load < 5 s on a laptop).
3. Robustness: graceful errors, no console errors, handle empty states, timeouts, API down (UI shows cached last result), window resize/projector resolution 1920x1080 and 1366x768.
4. Full regression: run all tests, a clean-clone rebuild test (fresh clone -> `make setup && make data && make baseline && make forecast && make siting && make demo`), and report the time it takes and any step needing manual input.
5. Security and hygiene: scan for secrets, licences of data and libraries (note attribution requirements for OSM, WorldPop, VIIRS), remove debug code.
6. Packaging: a `docs/RUNBOOK.md` for the finale (start, stop, backup plan, what to do if the laptop fails: run from USB copy; Docker option if easy), and a `docs/DEMO_SCRIPT.md` with the 10-step click path and what to say in 7 minutes.
7. JURY Q&A PREP: generate docs/JURY_QA.md with at least 40 hard questions a panel of MHI/ICAT officials, power-systems experts and data scientists could ask, each with a short truthful answer that cites the file/section/number backing it. Cover at minimum: why ratio alone is misleading; where thresholds come from and how sensitive results are; why district EVs are estimated and how reliable; forecast backtest errors; how fuel stations were chosen; the substation-distance gate and OSM incompleteness; traffic imputation; why simple weighted scoring beat complex algorithms; what happens in states with sparse data; double counting across data sources; privacy and data licences; how this scales; how it uses MHI/ICAT's own data when available; what is NOT done. For weak spots, answer candidly ("we do not know X; here is how we would find out").
8. Red-team review: act as a sceptical reviewer and list the 10 biggest weaknesses of the product and documents; fix those that take under an hour and log the rest in KNOWN_ISSUES.md as "disclosed limitations".

DEFINITION OF DONE
`make demo-offline` works with Wi-Fi off; all tests pass; RUNBOOK, DEMO_SCRIPT and JURY_QA written; commit and tag. HANDOFF: M12 rehearsal instructions for me and the remaining weaknesses.
````

---

## 6. Reusable prompts

### RESUME prompt (new chat, lost context, or after a break)

````
You are continuing work on the URJA-X project. Before doing anything: read AGENTS.md, docs/CONTEXT.md, docs/PROGRESS.md, docs/KNOWN_ISSUES.md and docs/MANUAL_TASKS.md. Then, in 10 lines max, tell me: which phase we are in, what is done, what is half-done, what is blocked on me, and what you propose to do next. Do not start coding until I say "go". If PROGRESS.md and the actual repo disagree, trust the repo and fix PROGRESS.md.
````

### BUG / CHANGE prompt (use during any phase)

````
Read AGENTS.md and docs/PROGRESS.md. Problem or change request: <describe, paste error or screenshot>. First reproduce it and state the root cause in 3 lines. Then fix it with the smallest change, add or update a test, update DECISIONS.md or KNOWN_ISSUES.md if relevant, and check whether the fix changes any number in METHODOLOGY.md or the UI (if so, regenerate and list the changes). Commit and give me a 5-line summary.
````

### NUMBER-CHECK prompt (before any presentation)

````
Read AGENTS.md. Audit every number that appears in the UI default view, docs/METHODOLOGY.md, docs/DEMO_SCRIPT.md and the slides outline against data/processed/manifest.json and the underlying tables. Produce a table: claim, where it appears, true value, source file, OK/MISMATCH. Fix mismatches in the documents (not by changing data) and list anything that cannot be verified.
````
