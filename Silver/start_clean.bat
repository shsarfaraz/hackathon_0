@echo off
REM Clean Start for AI Employee - Gmail + WhatsApp + Dashboard
REM Use this for fresh start every time

echo ============================================================
echo AI Employee - Clean Start
echo ============================================================
echo.

REM Activate virtual environment
call .venv\Scripts\activate

echo [1/5] Cleaning old data...
del AI_Employee_Vault\Pending_Approval\WHATSAPP*.md 2>nul
del AI_Employee_Vault\Pending_Approval\EMAIL*.md 2>nul
del AI_Employee_Vault\Approved\WHATSAPP*.md 2>nul
del AI_Employee_Vault\Approved\EMAIL*.md 2>nul
del AI_Employee_Vault\Needs_Action\WHATSAPP*.md 2>nul
del AI_Employee_Vault\Needs_Action\EMAIL*.md 2>nul
del whatsapp_session\processed*.json 2>nul
echo     Done!

echo.
echo [2/5] Starting Gmail Watcher...
start "Gmail Watcher" python gmail_watcher.py ./AI_Employee_Vault gmail_credentials.json
timeout /t 3 /nobreak >nul
echo     Gmail Watcher started!

echo.
echo [3/5] Starting Dashboard...
start "Dashboard" python approval_web.py
timeout /t 3 /nobreak >nul
echo     Dashboard started at http://localhost:5000

echo.
echo [4/6] Starting WhatsApp Watcher...
start "WhatsApp Watcher" python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
echo     WhatsApp Watcher started!

echo.
echo [5/6] Starting Orchestrator (processes approved emails)...
start "Orchestrator" python orchestrator.py ./AI_Employee_Vault --continuous --interval 30
echo     Orchestrator started!

echo.
echo [6/6] Opening Dashboard in browser...
timeout /t 2 /nobreak >nul
start http://localhost:5000

echo.
echo ============================================================
echo System is now running!
echo.
echo Dashboard: http://localhost:5000
echo.
echo Components:
echo   ✓ Gmail Watcher - Monitoring emails
echo   ✓ WhatsApp Watcher - Monitoring messages
echo   ✓ Orchestrator - Processing approved items (auto-reply)
echo   ✓ Dashboard - Approve/Reject items
echo.
echo To test:
echo   1. Send WhatsApp message OR Email with keywords:
echo      urgent, asap, invoice, payment, help, problem, question, need, now
echo   2. Wait 2-3 minutes
echo   3. Refresh dashboard (Ctrl + Shift + R)
echo   4. Click Approve button
echo   5. Orchestrator will automatically send reply!
echo ============================================================
echo.
pause
