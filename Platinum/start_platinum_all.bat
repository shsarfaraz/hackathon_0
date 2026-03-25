@echo off
chcp 65001 >nul
title Platinum Tier AI Employee - Start All Services

cls
echo ============================================================
echo PLATINUM TIER AI EMPLOYEE - STARTING ALL SERVICES
echo ============================================================
echo.

cd /d "%~dp0"

echo [INFO] Starting Platinum Tier AI Employee System...
echo.

REM Activate virtual environment
call .venv\Scripts\activate

REM Check if Flask is installed
py -c "import flask" 2>nul
if errorlevel 1 (
    echo [INFO] Installing Flask...
    py -m pip install flask --quiet
)

REM Check if OpenAI is installed
py -c "import openai" 2>nul
if errorlevel 1 (
    echo [INFO] Installing OpenAI...
    py -m pip install openai --quiet
)

echo [INFO] Launching services in separate windows...
echo.

REM Start Gmail Watcher (background mode - checks for emails)
start "Gmail Watcher" .venv\Scripts\python gmail_watcher.py ./AI_Employee_Vault ./gmail_credentials.json
timeout /t 2 /nobreak >nul

REM Start WhatsApp Watcher (local session - secure)
start "WhatsApp Watcher" .venv\Scripts\python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 2 /nobreak >nul

REM Start Cloud Agent (draft-only mode)
start "Cloud Agent" .venv\Scripts\python cloud_agent.py
timeout /t 2 /nobreak >nul

REM Start Local Agent (approvals + final actions)
start "Local Agent" .venv\Scripts\python local_agent.py
timeout /t 2 /nobreak >nul

REM Start Orchestrator (coordinates all agents)
start "AI Orchestrator" .venv\Scripts\python orchestrator.py ./AI_Employee_Vault --continuous --interval 30
timeout /t 2 /nobreak >nul

REM Start Health Monitor
start "Health Monitor" .venv\Scripts\python health_monitor.py
timeout /t 2 /nobreak >nul

REM Start Web Approval Dashboard in this window
cls
echo ============================================================
echo ALL PLATINUM SERVICES STARTED!
echo ============================================================
echo.
echo Active Services:
echo   [OK] Gmail Watcher (separate window)
echo   [OK] Cloud Agent (separate window)
echo   [OK] Local Agent (separate window)
echo   [OK] AI Orchestrator (separate window)
echo   [OK] Health Monitor (separate window)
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

.venv\Scripts\python approval_web.py

pause
