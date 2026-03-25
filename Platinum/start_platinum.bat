@echo off
REM Platinum Tier Quick Start Script
REM Tests Cloud Agent, Local Agent, and Demo locally

echo ============================================================
echo Platinum Tier AI Employee - Quick Start
echo ============================================================
echo.

REM Check if Python is installed
py --version >nul 2>&1
if %errorlevel% == 0 (
    echo Python found!
    py --version
    echo.
    goto check_venv
)

echo Python is NOT installed!
echo.
echo Please install Python from: https://www.python.org/downloads/
echo.
pause
exit /b

:check_venv
REM Check if virtual environment exists
if exist ".venv\Scripts\python.exe" (
    echo Virtual environment already exists!
    echo.
    goto menu
)

echo Creating virtual environment...
py -m venv .venv
if %errorlevel% == 0 (
    echo Virtual environment created successfully!
    echo.
    goto install_deps
) else (
    echo Failed to create virtual environment.
    echo.
    echo You can still run the demo without venv using:
    echo   py platinum_demo_standalone.py
    echo.
    goto menu
)

:install_deps
echo Installing dependencies...
call .venv\Scripts\activate
py -m pip install -q pyyaml psutil requests
echo Dependencies installed!
echo.

:menu
echo ============================================================
echo Platinum Tier Components
echo ============================================================
echo.
echo 1. Run Platinum Demo (Recommended - No dependencies needed)
echo 2. Run Complete Test Suite (Requires dependencies)
echo 3. Start Cloud Agent (Simulated)
echo 4. Start Local Agent (Simulated)
echo 5. Start Vault Sync (Simulated)
echo 6. Start Health Monitor (Simulated)
echo 7. Start A2A Messenger (Simulated)
echo 8. Exit
echo.

set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto demo
if "%choice%"=="2" goto test
if "%choice%"=="3" goto cloud
if "%choice%"=="4" goto local
if "%choice%"=="5" goto sync
if "%choice%"=="6" goto health
if "%choice%"=="7" goto a2a
if "%choice%"=="8" goto end

echo Invalid choice. Please try again.
echo.
goto menu

:demo
echo.
echo Running Platinum Tier Demo (Standalone - No dependencies)...
echo.
py platinum_demo_standalone.py
goto end

:test
echo.
echo Running Complete Test Suite...
echo.
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py test_platinum_tier.py
) else (
    echo Running without virtual environment...
    py test_platinum_tier.py
)
goto end

:cloud
echo.
echo Starting Cloud Agent (will run for 60 seconds)...
echo Press Ctrl+C to stop early.
echo.
set AGENT_TYPE=cloud
timeout /t 2 /nobreak >nul
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py cloud_agent.py
) else (
    py cloud_agent.py
)
goto end

:local
echo.
echo Starting Local Agent (will run for 60 seconds)...
echo Press Ctrl+C to stop early.
echo.
set AGENT_TYPE=local
timeout /t 2 /nobreak >nul
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py local_agent.py
) else (
    py local_agent.py
)
goto end

:sync
echo.
echo Starting Vault Sync (will run for 60 seconds)...
echo Press Ctrl+C to stop early.
echo.
set AGENT_TYPE=cloud
timeout /t 2 /nobreak >nul
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py vault_sync.py
) else (
    py vault_sync.py
)
goto end

:health
echo.
echo Starting Health Monitor (will run for 60 seconds)...
echo Press Ctrl+C to stop early.
echo.
timeout /t 2 /nobreak >nul
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py health_monitor.py
) else (
    py health_monitor.py
)
goto end

:a2a
echo.
echo Starting A2A Messenger (will run for 60 seconds)...
echo Press Ctrl+C to stop early.
echo.
set AGENT_TYPE=cloud
timeout /t 2 /nobreak >nul
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate
    py a2a_messenger.py
) else (
    py a2a_messenger.py
)
goto end

:end
echo.
echo ============================================================
echo Platinum Tier Quick Start Complete
echo ============================================================
echo.
echo To learn more, read:
echo   - PLATINUM_README.md (Architecture)
echo   - PLATINUM_SUBMISSION_STATUS.md (Submission details)
echo   - GOLD_TO_PLATINUM_UPGRADE.md (Upgrade summary)
echo   - TESTING_COMPLETE.md (Test results)
echo.
pause
