@echo off
chcp 65001 >nul
title Gold Tier AI Employee - Start All Services

cls
echo ============================================================
echo GOLD TIER AI EMPLOYEE - STARTING ALL SERVICES
echo ============================================================
echo.

cd /d "%~dp0"

echo [INFO] Starting Gold Tier AI Employee System...
echo.

REM Check if Flask is installed
py -c "import flask" 2>nul
if errorlevel 1 (
    echo [INFO] Installing Flask...
    py -m pip install flask --quiet
)

echo [INFO] Launching services in separate windows...
echo.

REM Start Gmail Watcher (background mode - just checks for emails)
start "Gmail Watcher" py approve_emails.py --background
timeout /t 2 /nobreak >nul

REM Start WhatsApp Watcher
start "WhatsApp Watcher" py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 3 /nobreak >nul

REM Start LinkedIn Watcher
start "LinkedIn Watcher" py linkedin_watcher.py ./AI_Employee_Vault ./AI_Employee_Vault/linkedin_session
timeout /t 3 /nobreak >nul

REM Start FileSystem Watcher
start "FileSystem Watcher" py filesystem_watcher.py ./AI_Employee_Vault
timeout /t 3 /nobreak >nul

REM Start Orchestrator
start "AI Orchestrator" py orchestrator.py ./AI_Employee_Vault --continuous --interval 30
timeout /t 3 /nobreak >nul

REM Start Web Approval Dashboard in this window
cls
echo ============================================================
echo ALL SERVICES STARTED!
echo ============================================================
echo.
echo Active Services:
echo   [OK] Gmail Watcher (separate window)
echo   [OK] WhatsApp Watcher (separate window)
echo   [OK] LinkedIn Watcher (separate window)
echo   [OK] FileSystem Watcher (separate window)
echo   [OK] AI Orchestrator (separate window)
echo   [OK] Web Approval Dashboard (this window)
echo.
echo Web Dashboard: http://localhost:5000
echo.
echo Check individual windows for logs and status
echo ============================================================
echo.
echo Starting Web Approval Dashboard...
echo Press Ctrl+C to stop the dashboard
echo ============================================================
echo.

py approval_web.py

pause
