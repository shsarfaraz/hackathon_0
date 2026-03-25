@echo off
REM AI Employee Bronze Tier Startup Script

echo Starting AI Employee System - Bronze Tier
echo ==========================================

REM Check if required directories exist
if not exist "AI_Employee_Vault" (
    echo Creating AI Employee Vault...
    mkdir AI_Employee_Vault
    mkdir AI_Employee_Vault\Inbox
    mkdir AI_Employee_Vault\Needs_Action
    mkdir AI_Employee_Vault\Done
    mkdir AI_Employee_Vault\Pending_Approval
    mkdir AI_Employee_Vault\Approved
    mkdir AI_Employee_Vault\Rejected
    mkdir AI_Employee_Vault\Skills
    mkdir AI_Employee_Vault\Logs
)

REM Start the file system watcher in the background
echo Starting File System Watcher...
start /min python filesystem_watcher.py "AI_Employee_Vault"

REM Wait a moment for the watcher to start
timeout /t 3 /nobreak >nul

REM Start the orchestrator
echo Starting AI Employee Orchestrator...
python orchestrator.py "AI_Employee_Vault" --continuous --interval 30

echo AI Employee System stopped.
pause