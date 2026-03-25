@echo off
chcp 65001 >nul
title Gold Tier - Quick Start

cls
echo ============================================================
echo GOLD TIER AI EMPLOYEE - QUICK START
echo ============================================================
echo.
echo Starting services...
echo.

cd /d "%~dp0"

REM Kill old processes
taskkill /F /IM python.exe >nul 2>&1
timeout /t 1 /nobreak >nul

REM Start Gmail Watcher (like Silver Tier)
start "Gmail Watcher" py run_gmail_watcher.py
timeout /t 3 /nobreak >nul

REM Start WhatsApp
start "WhatsApp" py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 3 /nobreak >nul

REM LinkedIn Watcher - DISABLED (use manual workflow instead)
REM LinkedIn automation blocked by security

REM Start Orchestrator (Continuous Mode)
start "AI Orchestrator" py orchestrator.py ./AI_Employee_Vault --continuous --interval 30
timeout /t 3 /nobreak >nul

REM Start Dashboard (THIS WINDOW)
cls
echo ============================================================
echo SERVICES STARTED!
echo ============================================================
echo.
echo Active Services:
echo   [OK] Gmail Watcher (separate window - checking every 2 min)
echo   [OK] WhatsApp Watcher (separate window - QR scan required)
echo   [OK] AI Orchestrator (separate window - running every 30 sec)
echo   [OK] Web Dashboard (this window)
echo.
echo Dashboard: http://localhost:5000
echo.
echo Check individual windows for logs
echo ============================================================
echo.
echo Starting Web Dashboard...
echo Press Ctrl+C to stop
echo ============================================================
echo.

py -c "from approval_web import app; app.run(debug=False, port=5000, host='0.0.0.0', threaded=True)"

pause
