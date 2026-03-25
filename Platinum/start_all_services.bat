@echo off
chcp 65001 >nul
title Gold Tier AI Employee - Complete Start

cls
echo ============================================================
echo GOLD TIER AI EMPLOYEE - COMPLETE START
echo ============================================================
echo.
echo Starting ALL Gold Tier services:
echo   1. Gmail Watcher
echo   2. WhatsApp Watcher
echo   3. LinkedIn Watcher
echo   4. FileSystem Watcher
echo   5. AI Employee Orchestrator
echo   6. Web Approval Dashboard
echo.
echo Each service will open in a new window.
echo ============================================================
echo.

cd /d "%~dp0"

REM Create vault directory
if not exist "AI_Employee_Vault" mkdir "AI_Employee_Vault"

echo [START] Launching services...
echo.

REM Start Gmail Watcher
start "Gmail Watcher" py approve_emails.py
timeout /t 3 /nobreak >nul

REM Start WhatsApp Watcher
start "WhatsApp Watcher" py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 3 /nobreak >nul

REM Start LinkedIn Watcher
start "LinkedIn Watcher" py linkedin_watcher.py ./AI_Employee_Vault ./AI_Employee_Vault/linkedin_session
timeout /t 3 /nobreak >nul

REM Start FileSystem Watcher
start "FileSystem Watcher" py filesystem_watcher.py ./AI_Employee_Vault
timeout /t 3 /nobreak >nul

REM Start Orchestrator (continuous mode)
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
