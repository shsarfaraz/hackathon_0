@echo off
chcp 65001 >nul
title Create LinkedIn Opportunity - Test

cls
echo ============================================================
echo CREATE LINKEDIN OPPORTUNITY - TEST
echo ============================================================
echo.
echo This creates a test LinkedIn opportunity.
echo It will appear on the dashboard immediately.
echo.

cd /d "%~dp0"

REM Create filename with timestamp
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set filename=LINKEDIN_Test_%datetime:~0,8%_%datetime:~8,6%.md

REM Create file in Pending_Approval (not Needs_Action)
(
echo ---
echo type: linkedin_opportunity
echo title: Test LinkedIn Opportunity
echo source: Manual Test
echo received: %date% %time%
echo priority: high
echo status: pending
echo ---
echo.
echo # LinkedIn Test Opportunity
echo.
echo ## Description
echo This is a test LinkedIn opportunity created manually.
echo.
echo ## Actions
echo - [ ] Review opportunity
echo - [ ] Approve or Reject
) > "AI_Employee_Vault\Pending_Approval\%filename%"

echo.
echo ============================================================
echo [OK] LinkedIn opportunity created!
echo ============================================================
echo.
echo File: %filename%
echo Location: AI_Employee_Vault\Pending_Approval\
echo.
echo Next steps:
echo   1. Open browser
echo   2. Go to: http://localhost:5000
echo   3. Click "LinkedIn" filter
echo   4. You will see the opportunity
echo   5. Approve or Reject it
echo.
pause
