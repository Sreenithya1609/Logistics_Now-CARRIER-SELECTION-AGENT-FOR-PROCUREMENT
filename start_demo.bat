@echo off
echo ========================================
echo Carrier Selection Agent - Demo Startup
echo ========================================
echo.
echo Starting FastAPI Backend...
start "FastAPI Backend" cmd /k "python run_api.py"
timeout /t 3 /nobreak >nul
echo.
echo Starting Streamlit Dashboard...
start "Streamlit Dashboard" cmd /k "python run_dashboard.py"
echo.
echo ========================================
echo Services Starting...
echo ========================================
echo.
echo FastAPI Backend: http://localhost:8000
echo Streamlit Dashboard: http://localhost:8501
echo.
echo Press any key to stop all services...
pause >nul
echo.
echo Stopping services...
taskkill /FI "WINDOWTITLE eq FastAPI Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Streamlit Dashboard*" /T /F >nul 2>&1
echo Services stopped.
