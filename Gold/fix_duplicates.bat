@echo off
chcp 65001 >nul
title Fix Duplicate Issues - Gold Tier

cls
echo ============================================================
echo GOLD TIER - FIX DUPLICATE ISSUES
echo ============================================================
echo.
echo This will:
echo   1. Clear WhatsApp processed messages
echo   2. Clear Gmail processed IDs
echo   3. Move old pending files to Done folder
echo   4. Reset email processed log
echo.
echo This will NOT delete your Approved/Rejected folders!
echo.
echo ============================================================
echo.

set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto end

cd /d "%~dp0"

py fix_duplicates.py

echo.
echo ============================================================
pause

:end
exit
