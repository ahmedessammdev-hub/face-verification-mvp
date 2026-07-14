@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    Starting Backend Server Only
echo ========================================
echo.

cd /d "%~dp0backend"

:: Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Check if packages are installed
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing dependencies...
    pip install -r requirements.txt --quiet
    pip install tf-keras --quiet
)

echo.
echo Starting backend on http://localhost:8000
echo Press Ctrl+C to stop
echo.

uvicorn app.main:app --reload --port 8000
