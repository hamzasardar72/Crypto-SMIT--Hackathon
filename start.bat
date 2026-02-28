@echo off
echo ===================================================
echo   Real-Time Crypto Analytics Platform Launcher
echo   (Zero-Setup Local SQLite Version)
echo ===================================================

echo [1/3] Setting up Python Virtual Environment...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat

echo [2/3] Installing Dependencies (please wait)...
python -m pip install --upgrade pip > nul 2>&1
pip install -r requirements.txt > nul 2>&1

echo [3/3] Launching Modules...
echo Starting ETL Background Orchestrator in a new window...
start "Crypto ETL Orchestrator" cmd /k "venv\Scripts\activate.bat && python main.py"

echo Starting Streamlit Dashboard in a new window...
start "Crypto Dashboard UI" cmd /k "venv\Scripts\activate.bat && streamlit run dashboard/dashboard.py"

echo.
echo ===================================================
echo   SUCCESS! The platform is now running automatically.
echo   - Local SQLite database will populate within 30 seconds.
echo   - Your browser will open the Streamlit dashboard automatically.
echo ===================================================
pause
