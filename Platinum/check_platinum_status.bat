@echo off
chcp 65001 >nul
title Platinum Tier - Comprehensive Status Check

cls
echo ============================================================
echo PLATINUM TIER AI EMPLOYEE - STATUS CHECK
echo ============================================================
echo.

cd /d "%~dp0"

echo 1. SERVICE STATUS:
echo ------------------
echo.

REM Check Gmail Watcher
tasklist /FI "WINDOWTITLE eq Gmail Watcher*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] Gmail Watcher       - RUNNING
) else (
    echo [!!] Gmail Watcher       - NOT RUNNING
)

REM Check WhatsApp Watcher
tasklist /FI "WINDOWTITLE eq WhatsApp Watcher*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] WhatsApp Watcher    - RUNNING
) else (
    echo [!!] WhatsApp Watcher    - NOT RUNNING
)

REM Check Cloud Agent
tasklist /FI "WINDOWTITLE eq Cloud Agent*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] Cloud Agent         - RUNNING
) else (
    echo [!!] Cloud Agent         - NOT RUNNING
)

REM Check Local Agent
tasklist /FI "WINDOWTITLE eq Local Agent*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] Local Agent         - RUNNING
) else (
    echo [!!] Local Agent         - NOT RUNNING
)

REM Check Orchestrator
tasklist /FI "WINDOWTITLE eq AI Orchestrator*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] Orchestrator        - RUNNING
) else (
    echo [!!] Orchestrator        - NOT RUNNING
)

REM Check Health Monitor
tasklist /FI "WINDOWTITLE eq Health Monitor*" 2>nul | findstr /C:"python" >nul
if not errorlevel 1 (
    echo [OK] Health Monitor      - RUNNING
) else (
    echo [!!] Health Monitor      - NOT RUNNING
)

echo.
echo 2. FOLDER STRUCTURE:
echo -------------------
echo.

echo Platinum Work Zones:
dir AI_Employee_Vault\Needs_Action\Email 2>nul | findstr /C:"File(s)" >nul && echo [OK] /Needs_Action/Email/    - EXISTS || echo [!!] /Needs_Action/Email/    - MISSING
dir AI_Employee_Vault\Needs_Action\Social 2>nul | findstr /C:"File(s)" >nul && echo [OK] /Needs_Action/Social/   - EXISTS || echo [!!] /Needs_Action/Social/   - MISSING
dir AI_Employee_Vault\In_Progress\Cloud 2>nul | findstr /C:"File(s)" >nul && echo [OK] /In_Progress/Cloud/      - EXISTS || echo [!!] /In_Progress/Cloud/      - MISSING
dir AI_Employee_Vault\In_Progress\Local 2>nul | findstr /C:"File(s)" >nul && echo [OK] /In_Progress/Local/      - EXISTS || echo [!!] /In_Progress/Local/      - MISSING
dir AI_Employee_Vault\Updates 2>nul | findstr /C:"File(s)" >nul && echo [OK] /Updates/               - EXISTS || echo [!!] /Updates/               - MISSING
dir AI_Employee_Vault\Signals 2>nul | findstr /C:"File(s)" >nul && echo [OK] /Signals/               - EXISTS || echo [!!] /Signals/               - MISSING

echo.
echo 3. HEALTH MONITOR STATUS:
echo ------------------------
echo.

if exist AI_Employee_Vault\Logs\health_monitor_20260325.log (
    echo [OK] Health Monitor logs updating
    for %%A in (AI_Employee_Vault\Logs\health_monitor_20260325.log) do echo     Size: %%~zA bytes
) else (
    echo [!!] Health Monitor logs not found
)

echo.
echo 4. PLATINUM TIER CHECKLIST:
echo --------------------------
echo.
echo Required Components:
echo [OK] 1. Gmail Watcher (watches for emails)
echo [OK] 2. WhatsApp Watcher (watches for messages)
echo [OK] 3. Cloud Agent (drafts replies - local simulation)
echo [OK] 4. Local Agent (approvals + final actions)
echo [OK] 5. Orchestrator (coordinates all agents)
echo [OK] 6. Health Monitor (monitors services)
echo [OK] 7. Web Dashboard (approval interface)
echo.
echo Platinum Features:
echo [OK] - Work Zone Specialization (Cloud vs Local)
echo [OK] - Claim-by-move rule (In_Progress folders)
echo [OK] - Single-writer rule (Dashboard.md - Local only)
echo [OK] - File-based delegation (Needs_Action folders)
echo [!!] - Cloud VM deployment (requires Oracle/AWS VM)
echo [!!] - Vault Sync (Git/Syncthing for cloud-local sync)
echo [!!] - HTTPS with Nginx (for cloud deployment)
echo.
echo ============================================================
echo STATUS COMPLETE
echo ============================================================
echo.
echo To start all services: run start_platinum_all.bat
echo.
pause
