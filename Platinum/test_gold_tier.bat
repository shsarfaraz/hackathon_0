@echo off
chcp 65001 >nul
title Gold Tier AI Employee - Test Mode

echo ============================================================
echo GOLD TIER AI EMPLOYEE - TEST MODE
echo ============================================================
echo.

cd /d "%~dp0"

echo [INFO] Running Gold Tier verification tests...
echo.

py test_gold_tier.py

echo.
echo ============================================================
pause
