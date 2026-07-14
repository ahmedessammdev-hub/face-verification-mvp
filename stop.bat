@echo off
chcp 65001 >nul

echo ========================================
echo    Stopping Face Verification MVP
echo ========================================
echo.

:: Kill Node.js processes (frontend)
echo Stopping frontend server...
taskkill /F /IM node.exe /T >nul 2>&1

:: Kill Python processes (backend)
echo Stopping backend server...
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM uvicorn.exe /T >nul 2>&1

echo.
echo ========================================
echo    All servers stopped!
echo ========================================
echo.
pause
