@echo off
rem URJA-X Windows Batch Runner for Make Targets

if "%1"=="" goto help
if "%1"=="help" goto help
if "%1"=="setup" goto setup
if "%1"=="data" goto data
if "%1"=="baseline" goto baseline
if "%1"=="forecast" goto forecast
if "%1"=="siting" goto siting
if "%1"=="api" goto api
if "%1"=="web" goto web
if "%1"=="dev" goto dev
if "%1"=="test" goto test
if "%1"=="export" goto export

echo Unknown target: %1
goto help

:help
echo URJA-X Commands:
echo   make setup     - Create virtualenv and install dependencies
echo   make data      - Run data processing pipeline
echo   make baseline  - Run CAF baseline engine
echo   make forecast  - Run EV forecasting engine
echo   make siting    - Run siting and requirement engine
echo   make api       - Start FastAPI backend
echo   make web       - Build web interface
echo   make dev       - Run dev stack
echo   make test      - Run automated tests
echo   make export    - Export deliverables
goto end

:setup
echo Setting up environment...
if not exist .venv (
    uv venv .venv --python 3.12
)
uv pip install -r requirements.txt --python .venv
echo Setup complete.
goto end

:data
echo Running full data processing pipeline from raw to processed...
.venv\Scripts\python.exe pipeline\01_audit.py
.venv\Scripts\python.exe pipeline\02_clean_chargers.py
.venv\Scripts\python.exe pipeline\03_admin_boundaries.py
.venv\Scripts\python.exe pipeline\04_vahan_stock.py
.venv\Scripts\python.exe pipeline\05_population_nightlights.py
.venv\Scripts\python.exe pipeline\06_corridors_traffic.py
.venv\Scripts\python.exe pipeline\07_electricity_grid.py
.venv\Scripts\python.exe pipeline\08_integrate_store.py
echo Data pipeline complete.
goto end

:baseline
echo [STUB] Baseline engine not implemented yet (scheduled for P2).
goto end

:forecast
echo [STUB] Forecasting engine not implemented yet (scheduled for P3).
goto end

:siting
echo [STUB] Siting engine not implemented yet (scheduled for P4).
goto end

:api
echo Starting FastAPI server...
.venv\Scripts\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
goto end

:web
echo [STUB] Web interface not built yet (scheduled for P6-P7).
goto end

:dev
echo [STUB] Dev stack launcher not implemented yet.
goto end

:test
echo Running test suite...
.venv\Scripts\pytest.exe tests -v
goto end

:export
echo [STUB] Export scripts not implemented yet.
goto end

:end
