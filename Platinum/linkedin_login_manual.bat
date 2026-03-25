@echo off
chcp 65001 >nul
title LinkedIn Login - Manual Method

cls
echo ============================================================
echo LINKEDIN LOGIN - MANUAL METHOD
echo ============================================================
echo.
echo LinkedIn blocks automated browsers for security.
echo.
echo BEST METHOD - Manual Login:
echo.
echo   1. Open your regular Chrome browser
echo   2. Go to: https://www.linkedin.com
echo   3. Login with your credentials
echo   4. Stay on LinkedIn for 1 minute
echo   5. Close Chrome
echo   6. Run: quick_start.bat
echo.
echo The LinkedIn watcher will use your saved session.
echo.
echo ============================================================
echo.

set /p choice="Do you want to open Chrome now? (y/n): "
if /i "%choice%"=="y" (
    echo.
    echo Opening Chrome...
    start chrome https://www.linkedin.com/feed/
    echo.
    echo After logging in:
    echo   1. Wait for feed to load
    echo   2. Scroll through feed briefly
    echo   3. Stay for 1 minute
    echo   4. Close Chrome
    echo   5. Run: quick_start.bat
    echo.
) else (
    echo.
    echo Please open Chrome manually and login to LinkedIn.
    echo.
)

pause
