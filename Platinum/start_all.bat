@echo off
REM AI Employee - Complete System Start (All Components)
echo ============================================================
echo AI Employee System - Starting All Components
echo ============================================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate
echo.

REM Start Gmail Watcher in background
echo [1/3] Starting Gmail Watcher...
start /min python gmail_watcher.py ./AI_Employee_Vault gmail_credentials.json
timeout /t 3 /nobreak >nul

REM Start WhatsApp Watcher in background (optional)
echo [2/3] Starting WhatsApp Watcher...
start /min python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
timeout /t 3 /nobreak >nul

REM Start Orchestrator in foreground
echo [3/3] Starting AI Employee Orchestrator...
echo.
echo ============================================================
echo System is now running!
echo.
echo Components:
echo   ✓ Gmail Watcher - Monitoring for new emails
echo   ✓ WhatsApp Watcher - Monitoring for new messages
echo   ✓ Orchestrator - Processing items
echo.
echo Web Interface: Open new terminal and run:
echo   python approval_web.py
echo   Then visit: http://localhost:5000
echo.
echo Press Ctrl+C to stop the orchestrator
echo (Gmail and WhatsApp watchers will continue running)
echo ============================================================
echo.

REM Start orchestrator in continuous mode
python orchestrator.py ./AI_Employee_Vault --continuous --interval 30

echo.
echo Orchestrator stopped.
echo Gmail and WhatsApp watchers may still be running.
pause
