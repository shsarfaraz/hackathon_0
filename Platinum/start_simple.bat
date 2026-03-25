@echo off
chcp 65001 >nul
title Gold Tier AI Employee - Simple Start

echo ============================================================
echo GOLD TIER AI EMPLOYEE - SIMPLE START
echo ============================================================
echo.
echo Starting essential services:
echo   - Gmail Watcher
echo   - WhatsApp Watcher
echo   - Web Approval Dashboard
echo.
echo Open browser: http://localhost:5000
echo ============================================================
echo.

cd /d "%~dp0"

py start_simple.py

pause
