# URJA-X — Architecture and Engineering Decision Log

All key design, mathematical, geospatial, and structural decisions are logged here sequentially.

---

### Decision D01: Multi-Agent Memory Architecture & Governance
- **Date**: 2026-11-28 (Session P0)
- **Decision**: Establish `AGENTS.md` as the authoritative single source of truth across all AI assistants (Claude, Gemini, Antigravity). Mirror pointers in `CLAUDE.md` and `GEMINI.md`. All memory resides in persistent files under `docs/` rather than chat contexts.
- **Why**: Prevent context drift, enforce contest compliance rules, ensure strict traceability of parameters, and guarantee seamless session resumption via `RESUME` prompts.
- **Alternatives Considered**: In-chat instructions (discarded due to catastrophic forgetting across context windows).

---

### Decision D02: Python Runtime and Package Management
- **Date**: 2026-11-28 (Session P0)
- **Decision**: Use Python 3.12 with `uv` for lightning-fast, reproducible virtual environment and dependency management.
- **Why**: Python 3.12 has mature, pre-compiled Windows wheels on PyPI for complex C-extensions (`geopandas`, `shapely`, `rasterio`, `duckdb`, `pyarrow`). `uv` installs packages in seconds and operates deterministically.
- **Alternatives Considered**: Conda / Mamba (slower resolution, heavier footprint); Python 3.14 (lacks wheels for scientific and geospatial stack on Windows).

---

### Decision D03: Dual Makefile and Windows Batch Runner
- **Date**: 2026-11-28 (Session P0)
- **Decision**: Provide both a standard POSIX `Makefile` and a native Windows batch wrapper `make.bat`.
- **Why**: Allows users to run `make setup`, `make test`, `make dev` seamlessly in Windows PowerShell, cmd, or Git Bash without requiring third-party make installations.
- **Alternatives Considered**: PowerShell-only scripts (breaks standard contest evaluation instructions expecting `make`).

---

### Decision D04: Strict Raw Data Isolation and Immutability
- **Date**: 2026-11-28 (Session P0)
- **Decision**: All original source datasets reside in `data/raw/` in read-only status. Scripts read from `data/raw/` and write to `data/interim/` or `data/processed/`. `data/raw/` is added to `.gitignore`.
- **Why**: Guaranteed reproducibility from scratch via `make data` and prevention of accidental corruption or data leakage into git.
- **Alternatives Considered**: In-place cleaning (violates data integrity and contest auditability).

---

### Decision D05: Geospatial Coordinate Reference Systems (CRS)
- **Date**: 2026-11-28 (Session P0)
- **Decision**: Store all geospatial layers in `EPSG:4326` (WGS 84 lat/long). Perform all spatial distance buffers, proximity measurements, and polygon areas in `EPSG:7755` (WGS 84 / India National System of Coordinates - Lambert Conformal Conic).
- **Why**: `EPSG:4326` is universally supported by web mapping libraries (MapLibre GL JS). Planar Euclidean calculations in degrees are invalid across India; `EPSG:7755` is the official Survey of India national projection with minimal distortion across the subcontinent.
- **Alternatives Considered**: UTM zones (India spans zones 42N to 46N; requires stitching multiple projections); EPSG:3857 Web Mercator (severe area distortion away from equator).

---

### Decision D06: Baseline Analytical Framing (CAF v1)
- **Date**: 2026-11-28 (Session P0)
- **Decision**: Replace arbitrary EV-to-charger ratio bands with the three-lens Charging Adequacy Framework (CAF v1): Lens A (Energy Capacity Balance), Lens B (Spatial Policy Reach), and Lens C (Peer Quartile Benchmarks).
- **Why**: In India, ~95% of EVs are 2W/3W with distinct home-charging behaviors; raw counts produce false "critical" flags nationwide. ML cannot learn "sufficient" infrastructure without ground-truth labels. Transparent, parameterised benchmarks provide defensive policy insights.
- **Alternatives Considered**: Unsupervised anomaly detection or k-means on existing chargers (merely reproduces historical placement bias).
