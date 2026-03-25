@echo off
chcp 65001 >nul
title Health Monitor Status Check

echo ============================================================
echo HEALTH MONITOR - STATUS CHECK
echo ============================================================
echo.

cd /d "%~dp0"

echo 1. Log Files:
echo -------------
dir AI_Employee_Vault\Logs\health_monitor_*.log 2>nul | findstr /C:"health_monitor"
if errorlevel 1 (
    echo [ERROR] No log files found!
    echo Health Monitor may not be running.
)
echo.

echo 2. Latest Activity (Last 10 lines):
echo ------------------------------------
powershell -Command "Get-Content AI_Employee_Vault\Logs\health_monitor_20260325.log -Tail 10" 2>nul
if errorlevel 1 (
    echo [INFO] Today's log file not found, checking yesterday...
    powershell -Command "Get-Content AI_Employee_Vault\Logs\health_monitor_20260324.log -Tail 10" 2>nul
)
echo.

echo 3. Service Health (Last Check):
echo --------------------------------
type AI_Employee_Vault\Logs\health_monitor_20260325.log 2>nul | findstr /C:"WARNING" | findstr /C:"unhealthy" | more
echo.

echo 4. Is Health Monitor Running?
echo ------------------------------
tasklist /FI "WINDOWTITLE eq Health Monitor*" 2>nul | findstr /C:"python"
if errorlevel 1 (
    echo [INFO] Health Monitor window not found
    echo It may be running in background or stopped.
    echo.
    echo To start: run start_platinum_all.bat
) else (
    echo [OK] Health Monitor is running!
)
echo.

echo ============================================================
echo STATUS COMPLETE
echo ============================================================
echo.
pause
