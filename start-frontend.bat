@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    Starting Frontend Server Only
echo ========================================
echo.

cd /d "%~dp0frontend"

:: Check if node_modules exists
if not exist "node_modules" (
    echo Installing npm packages...
    call npm install
)

echo.
echo Starting frontend on http://localhost:3000
echo Press Ctrl+C to stop
echo.

npm run dev
