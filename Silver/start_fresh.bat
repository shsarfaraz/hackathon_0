@echo off
REM AI Employee - Complete System Reset and Start
echo ============================================================
echo AI Employee System - Complete Reset and Start
echo ============================================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate
echo.

REM Clean up duplicate files
echo Cleaning up duplicate files...
del /q AI_Employee_Vault\Needs_Action\EMAIL_APPROVAL_*.md 2>nul
del /q AI_Employee_Vault\Needs_Action\PLAN_*.md 2>nul
echo Cleanup complete.
echo.

REM Start the orchestrator
echo Starting AI Employee Orchestrator...
echo.
echo ============================================================
echo System is now running!
echo.
echo Web Interface: http://localhost:5000
echo.
echo Press Ctrl+C to stop the system
echo ============================================================
echo.

REM Start orchestrator in continuous mode
python orchestrator.py ./AI_Employee_Vault --continuous --interval 30
