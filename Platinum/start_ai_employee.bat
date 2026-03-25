@echo off
REM AI Employee - Auto-Start Script for Windows
REM Silver Tier Requirement: Basic Scheduling

echo Starting AI Employee Services...

REM Check if in virtual environment
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Start Gmail Watcher
echo Starting Gmail Watcher...
start "Gmail Watcher" python gmail_watcher.py ./AI_Employee_Vault gmail_credentials.json

REM Wait for Gmail watcher to initialize
timeout /t 5 /nobreak >nul

REM Start Orchestrator
echo Starting Orchestrator...
start "Orchestrator" python orchestrator.py ./AI_Employee_Vault --continuous --interval 30

REM Wait for orchestrator to initialize
timeout /t 5 /nobreak >nul

REM Start LinkedIn Poster (optional)
if exist "linkedin_poster.py" (
    echo Starting LinkedIn Poster...
    start "LinkedIn Poster" python linkedin_poster.py ./AI_Employee_Vault
)

echo.
echo =======================================
echo AI Employee Services Started!
echo =======================================
echo.
echo Running services:
echo   - Gmail Watcher (checking every 2 min)
echo   - Orchestrator (processing every 30 sec)
echo   - LinkedIn Poster (checking every hour)
echo.
echo To stop: Close all Python windows or press Ctrl+C in each
echo.
echo Logs: AI_Employee_Vault\Logs\
echo =======================================

REM Keep this window open
pause
