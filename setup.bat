@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    Face Verification MVP - Full Setup
echo ========================================
echo.
echo This script will install all dependencies.
echo It may take a few minutes...
echo.

:: ============================================
:: Check and Install Node.js
:: ============================================
echo [1/5] Checking Node.js...

where node >nul 2>&1
if %errorlevel% neq 0 (
    echo Node.js not found. Installing...
    
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://nodejs.org/dist/v20.11.1/node-v20.11.1-x64.msi' -OutFile '$env:TEMP\nodejs.msi'}"
    
    if exist "%TEMP%\nodejs.msi" (
        msiexec /i "%TEMP%\nodejs.msi" /quiet /norestart
        timeout /t 30 /nobreak >nul
        del "%TEMP%\nodejs.msi" >nul 2>&1
        set "PATH=%ProgramFiles%\nodejs;%PATH%"
        echo Node.js installed!
    ) else (
        echo Failed to install Node.js. Please install manually.
        pause
        exit /b 1
    )
) else (
    for /f "tokens=*" %%i in ('node -v') do echo Node.js !%%i! found.
)

:: ============================================
:: Check and Install Python
:: ============================================
echo [2/5] Checking Python...

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found. Installing...
    
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.7/python-3.11.7-amd64.exe' -OutFile '$env:TEMP\python.exe'}"
    
    if exist "%TEMP%\python.exe" (
        "%TEMP%\python.exe" /quiet InstallAllUsers=1 PrependPath=1
        timeout /t 60 /nobreak >nul
        del "%TEMP%\python.exe" >nul 2>&1
        set "PATH=%LocalAppData%\Programs\Python\Python311;%LocalAppData%\Programs\Python\Python311\Scripts;%PATH%"
        echo Python installed!
    ) else (
        echo Failed to install Python. Please install manually.
        pause
        exit /b 1
    )
) else (
    echo Python found.
)

:: ============================================
:: Setup Backend
:: ============================================
echo [3/5] Setting up backend...

cd /d "%~dp0backend"

if not exist "venv" (
    python -m venv venv
)

call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
pip install tf-keras --quiet

if not exist ".env" (
    copy .env.example .env >nul
)

echo Backend ready!

:: ============================================
:: Setup Frontend
:: ============================================
echo [4/5] Setting up frontend...

cd /d "%~dp0frontend"
call npm install

echo Frontend ready!

:: ============================================
:: Done
:: ============================================
echo [5/5] Setup complete!
echo.

cd /d "%~dp0"

echo ========================================
echo    Setup Complete!
echo ========================================
echo.
echo To start the application:
echo    - Double click: start.bat
echo.
echo To start servers individually:
echo    - Backend only:  start-backend.bat
echo    - Frontend only: start-frontend.bat
echo.
echo To stop all servers:
echo    - Double click: stop.bat
echo.
echo ========================================
echo.
pause
