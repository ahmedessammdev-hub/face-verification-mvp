@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    Face Verification MVP - Setup Script
echo ========================================
echo.

:: ============================================
:: Check and Install Node.js
:: ============================================
echo [1/6] Checking Node.js installation...

where node >nul 2>&1
if %errorlevel% neq 0 (
    echo Node.js is NOT installed.
    echo.
    echo Downloading Node.js LTS...
    echo.
    
    :: Download Node.js installer
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://nodejs.org/dist/v20.11.1/node-v20.11.1-x64.msi' -OutFile '$env:TEMP\nodejs-installer.msi'}"
    
    if exist "%TEMP%\nodejs-installer.msi" (
        echo Installing Node.js...
        msiexec /i "%TEMP%\nodejs-installer.msi" /quiet /norestart
        timeout /t 30 /nobreak >nul
        del "%TEMP%\nodejs-installer.msi" >nul 2>&1
        
        :: Refresh PATH
        set "PATH=%ProgramFiles%\nodejs;%PATH%"
        
        echo Node.js installed successfully!
    ) else (
        echo Failed to download Node.js.
        echo Please install manually from: https://nodejs.org
        pause
        exit /b 1
    )
) else (
    for /f "tokens=*" %%i in ('node -v') do set NODE_VERSION=%%i
    echo Node.js is installed: !NODE_VERSION!
)

:: Verify npm
where npm >nul 2>&1
if %errorlevel% neq 0 (
    echo npm is NOT installed. Please reinstall Node.js.
    pause
    exit /b 1
)

echo.

:: ============================================
:: Check and Install Python
:: ============================================
echo [2/6] Checking Python installation...

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is NOT installed.
    echo.
    echo Downloading Python 3.11...
    echo.
    
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.7/python-3.11.7-amd64.exe' -OutFile '$env:TEMP\python-installer.exe'}"
    
    if exist "%TEMP%\python-installer.exe" (
        echo Installing Python...
        "%TEMP%\python-installer.exe" /quiet InstallAllUsers=1 PrependPath=1
        timeout /t 60 /nobreak >nul
        del "%TEMP%\python-installer.exe" >nul 2>&1
        
        :: Refresh PATH
        set "PATH=%LocalAppData%\Programs\Python\Python311;%LocalAppData%\Programs\Python\Python311\Scripts;%PATH%"
        
        echo Python installed successfully!
    ) else (
        echo Failed to download Python.
        echo Please install manually from: https://python.org
        pause
        exit /b 1
    )
) else (
    for /f "tokens=2 delims= " %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo Python is installed: !PYTHON_VERSION!
)

echo.

:: ============================================
:: Setup Backend
:: ============================================
echo [3/6] Setting up backend...

cd /d "%~dp0backend"

:: Create virtual environment
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Install Python dependencies
echo Installing Python dependencies...
pip install -r requirements.txt --quiet
pip install tf-keras --quiet

if %errorlevel% neq 0 (
    echo Warning: Some pip packages may have failed to install.
)

echo Backend setup complete!
echo.

:: ============================================
:: Setup Frontend
:: ============================================
echo [4/6] Setting up frontend...

cd /d "%~dp0frontend"

:: Install npm packages
if not exist "node_modules" (
    echo Installing npm packages...
    call npm install
) else (
    echo npm packages already installed.
)

echo Frontend setup complete!
echo.

:: ============================================
:: Copy environment file if not exists
:: ============================================
echo [5/6] Checking configuration...

cd /d "%~dp0backend"
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env >nul
)

echo Configuration ready!
echo.

:: ============================================
:: Start the application
:: ============================================
echo [6/6] Starting the application...
echo.
echo ========================================
echo    Starting Face Verification MVP
echo ========================================
echo.

:: Start backend in new window
echo Starting backend server on http://localhost:8000 ...
start "Face Verification - Backend" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --port 8000"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend in new window
echo Starting frontend server on http://localhost:3000 ...
start "Face Verification - Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo ========================================
echo    Servers are starting!
echo ========================================
echo.
echo    Backend API:  http://localhost:8000
echo    API Docs:     http://localhost:8000/docs
echo    Frontend:     http://localhost:3000
echo.
echo    Press any key to open the application...
echo ========================================
echo.

pause >nul

:: Open browser
start http://localhost:3000

echo.
echo Application opened in browser.
echo Close this window or press Ctrl+C to stop.
echo.
pause
