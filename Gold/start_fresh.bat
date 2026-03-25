@echo off
title AI Employee - Starting...

cls
echo ============================================================
echo AI EMPLOYEE - Starting All Services
echo ============================================================
echo.

cd /d "%~dp0"

echo Stopping old processes...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo Done!
echo.

echo [1/4] Starting Gmail Watcher...
start "Gmail" py run_gmail_watcher.py
timeout /t 2 /nobreak >nul
echo ✓ Gmail Started
echo.

echo [2/4] Starting WhatsApp Watcher...
start "WhatsApp" py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 2 /nobreak >nul
echo ✓ WhatsApp Started
echo.

echo [3/4] Starting AI Orchestrator...
start "Orchestrator" py orchestrator.py ./AI_Employee_Vault --continuous --interval 30
timeout /t 2 /nobreak >nul
echo ✓ Orchestrator Started
echo.

echo [4/4] Starting Web Dashboard...
echo.
echo ============================================================
echo All Services Started!
echo ============================================================
echo.
echo Dashboard: http://localhost:5000
echo AI Content Generator: Powered by OpenAI GPT-3.5
echo.

REM Start web server using virtual environment Python directly
.venv\Scripts\python.exe -c "from approval_web import app; app.run(debug=False, port=5000, host='0.0.0.0', threaded=True)"

pause
