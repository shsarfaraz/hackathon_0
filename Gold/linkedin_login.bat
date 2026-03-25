@echo off
chcp 65001 >nul
title LinkedIn First-Time Login

cls
echo ============================================================
echo LINKEDIN FIRST-TIME LOGIN
echo ============================================================
echo.
echo This will open LinkedIn in a browser window.
echo.
echo Steps:
echo   1. Browser will open automatically
echo   2. Go to: https://www.linkedin.com/feed/
echo   3. Login with your credentials
echo   4. Wait for feed to load completely
echo   5. Keep browser open for 30 seconds (session will save)
echo   6. Then close browser manually
echo.
echo Session will be saved to:
echo   AI_Employee_Vault\linkedin_session\
echo.
echo After login, use quick_start.bat for automatic monitoring.
echo ============================================================
echo.

set /p confirm="Ready to open LinkedIn? (y/n): "
if /i not "%confirm%"=="y" exit /b

cd /d "%~dp0"

echo.
echo [INFO] Opening LinkedIn browser...
echo [INFO] Please login and wait 30 seconds before closing.
echo.

REM Run LinkedIn login script
py linkedin_login.py

echo.
echo ============================================================
echo.
echo Login process completed!
echo.
echo Next steps:
echo   1. Run: quick_start.bat
echo   2. LinkedIn watcher will now monitor automatically
echo.
echo ============================================================
pause
