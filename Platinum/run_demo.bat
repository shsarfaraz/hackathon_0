@echo off
REM Quick Platinum Demo Runner - Standalone Version
REM Runs the Platinum Demo without any dependencies

echo ============================================================
echo Platinum Tier Demo - Quick Runner
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% == 0 (
    echo Using Python: 
    python --version
    echo.
    goto run_demo
)

py --version >nul 2>&1
if %errorlevel% == 0 (
    echo Using Python (py command): 
    py --version
    echo.
    goto run_demo_py
)

echo Python is NOT installed!
echo.
echo Please install Python 3.13+ from: https://www.python.org/downloads/
echo.
echo Or use Microsoft Store: Search for "Python 3.13"
echo.
echo Alternative: Install via winget (PowerShell):
echo   winget install Python.Python.3.13
echo.
pause
exit /b

:run_demo
echo Running Platinum Tier Demo (Standalone - No dependencies)...
echo.
python platinum_demo_standalone.py
goto end

:run_demo_py
echo Running Platinum Tier Demo (Standalone - No dependencies)...
echo.
py platinum_demo_standalone.py
goto end

:end
echo.
echo ============================================================
echo Demo Complete!
echo ============================================================
echo.
echo For more information, read:
echo   - PLATINUM_README.md (Architecture)
echo   - PLATINUM_SUBMISSION_STATUS.md (Submission)
echo   - GOLD_TO_PLATINUM_UPGRADE.md (Upgrade Summary)
echo.
echo Demo files created in: AI_Employee_Vault\
echo   - Inbox\
echo   - In_Progress\Cloud\
echo   - In_Progress\Local\
echo   - Pending_Approval\
echo   - Approved\
echo   - Done\
echo   - Updates\
echo   - Audit\Demo\demo_log.json
echo.
pause
