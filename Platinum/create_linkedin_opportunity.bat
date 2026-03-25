@echo off
chcp 65001 >nul
title Create LinkedIn Opportunity

cls
echo ============================================================
echo CREATE LINKEDIN OPPORTUNITY
echo ============================================================
echo.
echo This creates a LinkedIn opportunity in Needs_Action folder.
echo You can then approve/reject it from the dashboard.
echo.

set /p title="Enter opportunity title: "
set /p source="Enter source (person/company name): "
set /p preview="Enter brief description: "

cd /d "%~dp0"

REM Create filename with timestamp
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set filename=LINKEDIN_%title:~0,20%_%datetime:~0,8%.md

REM Create file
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
echo %preview%
echo.
echo ## Actions
echo - [ ] Review opportunity
echo - [ ] Take action
) > "AI_Employee_Vault\Needs_Action\%filename%"

echo.
echo ============================================================
echo [OK] LinkedIn opportunity created!
echo ============================================================
echo.
echo File: %filename%
echo Location: AI_Employee_Vault\Needs_Action\
echo.
echo Next steps:
echo   1. Open dashboard: http://localhost:5000
echo   2. Filter by LinkedIn
echo   3. Approve or reject
echo.
pause
