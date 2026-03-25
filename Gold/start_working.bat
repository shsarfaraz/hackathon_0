@echo off
chcp 65001 >nul
title Gold Tier AI Employee - START ALL SERVICES

cls
echo ============================================================
echo GOLD TIER AI EMPLOYEE - STARTING ALL SERVICES
echo ============================================================
echo.

cd /d "%~dp0"

REM Check Flask
py -c "import flask" 2>nul
if errorlevel 1 (
    echo [INFO] Installing Flask...
    py -m pip install flask --quiet
)

echo [INFO] Starting services in separate windows...
echo.

REM 1. Gmail Watcher (background check)
start "Gmail Watcher" py approve_emails.py --background
timeout /t 2 /nobreak >nul

REM 2. WhatsApp Watcher
start "WhatsApp Watcher" py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 3 /nobreak >nul

REM 3. LinkedIn Watcher
start "LinkedIn Watcher" py linkedin_watcher.py ./AI_Employee_Vault ./AI_Employee_Vault/linkedin_session
timeout /t 3 /nobreak >nul

REM 4. FileSystem Watcher
start "FileSystem Watcher" py filesystem_watcher.py ./AI_Employee_Vault
timeout /t 3 /nobreak >nul

REM 5. Orchestrator
start "AI Orchestrator" py orchestrator.py ./AI_Employee_Vault --continuous --interval 30
timeout /t 3 /nobreak >nul

REM 6. Web Approval Dashboard (THIS WINDOW)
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
echo Check individual windows for logs
echo ============================================================
echo.
echo Starting Web Approval Dashboard...
echo Press Ctrl+C to stop
echo ============================================================
echo.

py approval_web.py

pause
