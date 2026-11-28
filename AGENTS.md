# AGENTS.md — URJA-X Operating Rules for AI Agents

Single source of truth for all AI agent behaviors, operational standards, and project constraints on URJA-X (Techfest 2026-27 EV Infra & Green Mobility AI Challenge, Challenge 1: EV Infra Map India).

## Mandatory Rules (Verbatim Intent)

1. **Session Start Protocol**: At the start of every session read, in order: `AGENTS.md`, `docs/CONTEXT.md`, `docs/PROGRESS.md`, then the docs the prompt names. Do not start work before doing this.
2. **Session End Protocol**: At the end of every session:
   - Update `docs/PROGRESS.md` (what was done, what is next, open problems).
   - Update `docs/DECISIONS.md`, `docs/ASSUMPTIONS.md`, `docs/KNOWN_ISSUES.md`, `docs/MANUAL_TASKS.md`, the relevant `docs/METHODOLOGY.md` section, and `docs/AI_DISCLOSURE.md`.
   - Run tests (`make test`).
   - Create a git commit with a clear, descriptive message.
   - Print a HANDOFF (max 15 lines) plus any manual tasks for the user.
3. **Data Integrity & Honesty**: Never fabricate data, sources, citations, or results. If something is unknown, write `UNKNOWN` and add it to `docs/MANUAL_TASKS.md`. Synthetic or modelled values must carry an explicit flag column (`is_synthetic` / `is_estimated`) and be clearly labelled in the UI.
4. **Raw Data Immutability**: Never modify `data/raw/`. All transformations are scripts in `pipeline/` that read from `data/raw/` and write to `data/interim/` or `data/processed/`, and can be re-run from scratch with `make data`.
5. **No Magic Numbers**: Every tunable number lives in `config/params.yaml` and is registered in `docs/ASSUMPTIONS.md` with source, range, unit, and status (`VERIFIED` | `ASSUMPTION` | `SYNTHETIC`). The engine reads parameters exclusively from `config/params.yaml`.
6. **Traceability & Reproducibility**: Every number shown in the UI or methodology document must be traceable to a file, a script, and a parameter set. Store a run manifest (git commit hash, params hash, input data file hashes, timestamp) in `data/processed/manifest.json`.
7. **Coordinate Reference Systems (CRS)**:
   - Store all spatial data in `EPSG:4326` (WGS 84).
   - Perform all distance, buffer, and area computations in `EPSG:7755` (WGS 84 / India National System of Coordinates - Lambert Conformal Conic).
   - Explicitly declare the CRS of every spatial dataset and dataframe.
8. **Explainability & Simplicity**: Prefer simple, explainable methods over complex black boxes. Add complexity only if an empirical test or backtest shows it delivers genuine improvement. Every function must have a clear docstring declaring inputs, outputs, and units.
9. **Test-Driven Verification**: Write automated tests for all engine functions covering physical units, edge cases (zero EVs, zero chargers, missing attributes), and tiny hand-computable examples. A phase is not done until `make test` passes.
10. **Performance Budget**:
    - Map and UI interactions must respond in under 100 ms.
    - Precompute heavy spatial joins, reachability buffers, and network distances into clean Parquet / Vector Tiles.
    - Ship only simplified, reduced layers to the browser (never the 1.7M-feature power grid layer or full raw OSM road networks).
11. **Offline Capability**: Keep the repository runnable offline. Cache all downloads and external assets locally in `data/raw/` or `data/interim/`. The platform must run smoothly without internet during the live finale demo.
12. **Context Hygiene**:
    - Keep `docs/CONTEXT.md` strictly under 250 lines. Move granular detail into dedicated reference documents.
    - When `docs/PROGRESS.md` exceeds 300 lines, summarise older entries into a "History Summary" section.
13. **Human Escalation**: Ask the human lead a question only when truly blocked; otherwise choose a sensible default, document it immediately in `docs/DECISIONS.md`, and proceed. Batch questions when asking.
14. **Security & Secrets**: Never commit API keys, tokens, or credentials in code or git. Use `.env` (git-ignored) with templates provided in `.env.example`.
15. **Honesty in Language**: Label results "indicative" where empirical evidence is incomplete. Do not claim "validated", "reproducible", or "passed" unless an automated test or executable script explicitly demonstrates it.
