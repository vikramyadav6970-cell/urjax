# URJA-X Makefile
# Pure makefile supporting POSIX and Windows (via make.bat / Git Bash)

PYTHON ?= .venv/Scripts/python
UV ?= uv
PYTEST ?= .venv/Scripts/pytest

.PHONY: help setup data baseline forecast siting api web dev test export clean

help:
	@echo "URJA-X Build & Execution Commands:"
	@echo "  make setup     - Create virtualenv and install dependencies"
	@echo "  make data      - Run data processing pipeline from raw to processed"
	@echo "  make baseline  - Compute CAF baseline scores and gap classes"
	@echo "  make forecast  - Run EV stock forecasting models and backtests"
	@echo "  make siting    - Run charger requirement and corridor siting engine"
	@echo "  make api       - Start FastAPI backend server"
	@echo "  make web       - Build and launch frontend UI"
	@echo "  make dev       - Run full stack in local development mode"
	@echo "  make test      - Run automated test suite"
	@echo "  make export    - Export summary datasets and reports"

setup:
	@echo "Setting up environment..."
	@if [ ! -d ".venv" ]; then $(UV) venv .venv --python 3.12; fi
	$(UV) pip install -r requirements.txt --python .venv
	@echo "Setup complete."

data:
	@echo "Running full data processing pipeline from raw to processed..."
	$(PYTHON) pipeline/01_audit.py
	$(PYTHON) pipeline/02_clean_chargers.py
	$(PYTHON) pipeline/03_admin_boundaries.py
	$(PYTHON) pipeline/04_vahan_stock.py
	$(PYTHON) pipeline/05_population_nightlights.py
	$(PYTHON) pipeline/06_corridors_traffic.py
	$(PYTHON) pipeline/07_electricity_grid.py
	$(PYTHON) pipeline/08_integrate_store.py
	@echo "Data pipeline complete."

baseline:
	@echo "Computing CAF baseline..."
	@echo "[STUB] Baseline engine not implemented yet (scheduled for P2)."

forecast:
	@echo "Computing EV forecasts..."
	@echo "[STUB] Forecasting engine not implemented yet (scheduled for P3)."

siting:
	@echo "Computing requirement and siting..."
	@echo "[STUB] Siting engine not implemented yet (scheduled for P4)."

api:
	@echo "Starting FastAPI server..."
	$(PYTHON) -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

web:
	@echo "Building and launching web interface..."
	@echo "[STUB] Web interface not built yet (scheduled for P6-P7)."

dev:
	@echo "Launching development stack..."
	@echo "[STUB] Dev stack launcher not implemented yet."

test:
	@echo "Running test suite..."
	$(PYTEST) tests -v

export:
	@echo "Exporting deliverables..."
	@echo "[STUB] Export scripts not implemented yet."

clean:
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
