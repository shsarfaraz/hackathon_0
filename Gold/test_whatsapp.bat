@echo off
chcp 65001 >nul
title WhatsApp Test - Gold Tier

cls
echo ============================================================
echo WHATSAPP TESTING OPTIONS
echo ============================================================
echo.
echo Select test method:
echo.
echo [1] Simulate WhatsApp Message (Instant - No QR Required)
echo [2] Start Real WhatsApp Watcher (Requires QR Scan)
echo [3] Cleanup WhatsApp Data
echo [4] Back to Main Menu
echo.
echo ============================================================
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto simulate
if "%choice%"=="2" goto real
if "%choice%"=="3" goto cleanup
if "%choice%"=="4" goto menu

echo Invalid choice!
timeout /t 2 /nobreak >nul
goto test

:simulate
cls
echo ============================================================
echo SIMULATING WHATSAPP MESSAGE
echo ============================================================
echo.
py test_whatsapp_simulate.py
echo.
echo ============================================================
echo Test message created!
echo ============================================================
echo.
echo File location: AI_Employee_Vault\Needs_Action\
echo.
echo Next steps:
echo   1. Check web dashboard: http://localhost:5000
echo   2. Or run: dir AI_Employee_Vault\Needs_Action
echo.
pause
goto test

:real
cls
echo ============================================================
echo STARTING REAL WHATSAPP WATCHER
echo ============================================================
echo.
echo IMPORTANT: You will need to scan QR code!
echo.
echo Steps:
echo   1. Browser will open with WhatsApp Web
echo   2. Open WhatsApp on your phone
echo   3. Go to: Settings ^> Linked Devices
echo   4. Tap: Link a Device
echo   5. Scan the QR code
echo.
echo Press any key to continue...
pause >nul
echo.
echo Starting WhatsApp Watcher...
py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
goto test

:cleanup
cls
echo ============================================================
echo WHATSAPP CLEANUP
echo ============================================================
echo.
echo This will delete all WhatsApp test data.
echo.
set /p confirm="Are you sure? (y/n): "
if /i "%confirm%"=="y" (
    py clean_whatsapp.py
) else (
    echo Cancelled
)
echo.
pause
goto test

:menu
cd /d "%~dp0"
gold_tier_menu.bat
exit

:test
goto test
