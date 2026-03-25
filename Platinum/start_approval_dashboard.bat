@echo off
chcp 65001 >nul
title AI Employee - Web Approval Dashboard

echo ============================================================
echo AI Employee - Web Approval Dashboard (Gold Tier)
echo ============================================================
echo.

cd /d "%~dp0"

echo [INFO] Starting Web Approval Server...
echo.
echo Open your browser and visit:
echo   http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

py approval_web.py

pause
