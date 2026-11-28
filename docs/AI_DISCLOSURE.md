# URJA-X — AI, Software, and Dataset Disclosure

*Compliance with Techfest 2026-27 Contest Rule 6 (Mandatory disclosure of all AI tools, third-party software, and external datasets).*

---

## 1. AI Coding Agents & Assistance

| Tool / Model | Provider | Role / Purpose | Areas of Contribution |
|---|---|---|---|
| Gemini 3.8 Flash | Google DeepMind | Lead Autonomous AI Engineering Agent (Antigravity) | Repository bootstrapping, data pipeline development, analytical engine implementation, automated testing, documentation maintenance. |

*Human oversight declaration: All analytical formulations, assumptions, parameter ranges, and architectural decisions are reviewed, validated, and signed off by Team UrjaX engineers.*

---

## 2. Open-Source Libraries & Frameworks

| Library / Tool | Version | License | Purpose in URJA-X |
|---|---|---|---|
| Python | 3.12.x | PSF | Core programming language |
| GeoPandas | >=0.14.0 | BSD-3-Clause | Vector geospatial processing and geometry manipulation |
| Shapely | >=2.0.0 | BSD-3-Clause | Planar geometry predicates and spatial algorithms |
| rasterio | >=1.3.0 | BSD-3-Clause | Raster processing for WorldPop and VIIRS night lights |
| DuckDB | >=0.10.0 | MIT | In-process analytical database and fast Parquet queries |
| PyArrow | >=15.0.0 | Apache-2.0 | High-performance columnar data interchange |
| scikit-learn | >=1.4.0 | BSD-3-Clause | Spatial clustering, KD-tree indexing, regression utilities |
| statsmodels | >=0.14.0 | BSD-3-Clause | Time-series forecasting (ETS) and econometric models |
| FastAPI | >=0.110.0 | MIT | High-performance asynchronous REST API framework |
| Uvicorn | >=0.28.0 | BSD-3-Clause | ASGI production web server |
| PyYAML | >=6.0.1 | MIT | Configuration and parameter parsing |
| RapidFuzz | >=3.6.0 | MIT | Fuzzy string matching for district name crosswalks |
| Pytest | >=8.0.0 | MIT | Automated testing suite |
| React | 18.x | MIT | Frontend component framework |
| Vite | 5.x | MIT | Frontend build tooling |
| MapLibre GL JS | 4.x | BSD-3-Clause | Interactive WebGL geospatial vector mapping |
| Recharts | 2.x | MIT | Data visualization and responsive charts |
| Tailwind CSS | 3.x | MIT | Utility-first CSS styling framework |

---

## 3. External Datasets & Primary Sources

| Dataset Name | Source / Provider | License / Access | Usage in URJA-X |
|---|---|---|---|
| EV Charging Stations | BEE EV Yatra / Open Charge Map | Public / ODbL | Existing public charging locations, power capacities, connector types |
| VAHAN EV Registrations | MoRTH VAHAN Dashboard | Public Government Data | Monthly historical EV adoption by state and vehicle category (2014–2026) |
| Highway Network & Tolls | OpenStreetMap / IHMCL | ODbL / Open Data | National highway corridors, toll plaza traffic volumes (Jan 2026) |
| Power Transmission & Substations | OpenStreetMap Power / CEA | ODbL / Public Records | 33 kV+ transmission lines, electrical substation locations for grid feasibility |
| WorldPop Population | WorldPop / Univ of Southampton | CC-BY 4.0 | High-resolution 1 km population distribution (`ind_pd_2020_1km.tif`) for spatial access (Lens B) |
| VIIRS Night-Time Lights | Earth Observation Group / NOAA | Public Domain | Nighttime radiance proxy for economic activity and peer grouping (Lens C) |
| Administrative Boundaries | geoBoundaries / Survey of India | Open Data / CC-BY 4.0 | ADM2 district polygons (735 districts) and dissolved state boundaries |
