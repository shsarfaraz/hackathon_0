@echo off
chcp 65001 >nul
title Create LinkedIn Opportunity

cls
echo ============================================================
echo CREATE LINKEDIN OPPORTUNITY
echo ============================================================
echo.
echo This will create a LinkedIn opportunity on the dashboard.
echo.

set /p title="Enter opportunity title: "
set /p source="Enter source (person/company): "
set /p desc="Enter brief description: "

cd /d "%~dp0"

REM Get timestamp
for %%a in (%TIME: =0%) do set time2=%%a
set filename=LINKEDIN_%date:~-4,4%%date:~-7,2%%date:~-10,2%_%time2:~0,2%%time2:~3,2%%time2:~6,2%.md

REM Create file in Pending_Approval folder
(
echo ---
echo type: linkedin_opportunity
echo title: %title%
echo source: %source%
echo received: %date% %time%
echo priority: medium
echo status: pending
echo ---
echo.
echo # LinkedIn Opportunity
echo.
echo ## Source
echo %source%
echo.
echo ## Description
echo %desc%
echo.
echo ## Actions
echo - [ ] Review opportunity
echo - [ ] Take action
) > "AI_Employee_Vault\Pending_Approval\%filename%"

echo.
echo ============================================================
echo [OK] Created successfully!
echo ============================================================
echo.
echo File: %filename%
echo Location: AI_Employee_Vault\Pending_Approval\
echo.
echo Next steps:
echo   1. Open: http://localhost:5000
echo   2. Click "LinkedIn" filter
echo   3. Approve or Reject
echo.
echo NOTE: Orchestrator will process this file.
echo       Check dashboard quickly!
echo.
pause
