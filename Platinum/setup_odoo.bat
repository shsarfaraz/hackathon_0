@echo off
chcp 65001 >nul
title Odoo Local Setup - Gold Tier

cls
echo ============================================================
echo ODOO LOCAL SETUP - GOLD TIER
echo ============================================================
echo.
echo This will help you setup Odoo locally for FREE.
echo.
echo Steps:
echo   1. Download Odoo from official website
echo   2. Install Odoo on your system
echo   3. Configure database
echo   4. Update odoo_config.json
echo   5. Test connection
echo.
echo ============================================================
echo.

set /p choice="Do you want to open Odoo download page? (y/n): "
if /i "%choice%"=="y" (
    echo.
    echo Opening Odoo download page...
    start https://www.odoo.com/page/download
    echo.
    echo After download:
    echo   1. Run the installer
    echo   2. Use default settings
    echo   3. Install in C:\Program Files\Odoo
    echo   4. After installation, Odoo will open in browser
    echo   5. Create database with name: odoo
    echo   6. Use email: admin@example.com
    echo   7. Use password: admin
    echo.
) else (
    echo.
    echo Please download Odoo from:
    echo   https://www.odoo.com/page/download
    echo.
)

echo ============================================================
echo.
echo After installation, run:
echo   py test_odoo.py
echo.
echo To check if Odoo is running:
echo   Open browser: http://localhost:8069
echo.
pause
