@echo off
chcp 65001 >nul
title Gold Tier AI Employee - Quick Start Menu

:menu
cls
echo ============================================================
echo GOLD TIER AI EMPLOYEE - QUICK START MENU
echo ============================================================
echo.
echo Select an option:
echo.
echo [1] Start ALL Services (Recommended)
echo [2] Start Web Approval Dashboard Only
echo [3] Start Gmail Watcher Only
echo [4] Start WhatsApp Watcher Only
echo [5] Test WhatsApp (Simulate)
echo [6] Run Gold Tier Tests
echo [7] View System Status
echo [8] Fix Duplicate Issues
echo [9] Exit
echo.
echo ============================================================
set /p choice="Enter your choice (1-9): "

if "%choice%"=="1" goto start_all
if "%choice%"=="2" goto start_web
if "%choice%"=="3" goto start_gmail
if "%choice%"=="4" goto start_whatsapp
if "%choice%"=="5" goto test_whatsapp
if "%choice%"=="6" goto test
if "%choice%"=="7" goto status
if "%choice%"=="8" goto fix_dup
if "%choice%"=="9" goto end

echo Invalid choice!
timeout /t 2 /nobreak >nul
goto menu

:start_all
cls
echo Starting ALL Gold Tier Services...
echo.
start_all_services.bat
goto menu

:start_web
cls
echo Starting Web Approval Dashboard...
echo.
echo Open browser: http://localhost:5000
echo.
py approval_web.py
goto menu

:start_gmail
cls
echo Starting Gmail Watcher...
echo.
py approve_emails.py
goto menu

:start_whatsapp
cls
echo Starting WhatsApp Watcher...
echo.
echo NOTE: You will need to scan QR code with your phone
echo.
py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
goto menu

:test_whatsapp
cls
test_whatsapp.bat
goto menu

:test
cls
echo Running Gold Tier Tests...
echo.
py test_gold_tier.py
echo.
echo ============================================================
pause
goto menu

:status
cls
echo ============================================================
echo SYSTEM STATUS
echo ============================================================
echo.
cd /d "%~dp0"
echo Checking Gold Tier files...
echo.

set files=orchestrator.py approval_web.py ceo_briefing_generator.py error_recovery.py audit_logger.py approve_emails.py clean_whatsapp.py linkedin_watcher.py filesystem_watcher.py start_all_services.py

for %%f in (%files%) do (
    if exist "%%f" (
        echo [OK] %%f
    ) else (
        echo [MISSING] %%f
    )
)

echo.
echo Checking directories...
echo.
if exist "AI_Employee_Vault" (
    echo [OK] AI_Employee_Vault
) else (
    echo [MISSING] AI_Employee_Vault
)

echo.
echo ============================================================
pause
goto menu

:fix_dup
cls
echo Fixing duplicate issues...
echo.
fix_duplicates.bat
goto menu

:end
exit
