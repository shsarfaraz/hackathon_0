@echo off
chcp 65001 >nul
title Install Odoo - Complete Setup

cls
echo ============================================================
echo ODOO INSTALLATION - COMPLETE SETUP
echo ============================================================
echo.
echo This will guide you through Odoo installation for local use.
echo.
echo Steps:
echo   1. Download Odoo installer
echo   2. Install Odoo
echo   3. Create database
echo   4. Install Invoicing app
echo   5. Create test invoice
echo.
echo ============================================================
echo.

set /p choice="Do you want to download Odoo now? (y/n): "
if /i "%choice%"=="y" (
    echo.
    echo Opening Odoo download page...
    start https://github.com/odoo/odoo/releases/download/17.0/odoo_17.0.latest.exe
    echo.
    echo OR use direct download:
    start https://www.odoo.com/page/download
    echo.
    echo After download:
    echo   1. Run odoo_17.0.latest.exe
    echo   2. Click Next - Next - Install
    echo   3. Wait for installation (5 minutes)
    echo   4. Odoo will open in browser automatically
    echo.
) else (
    echo.
    echo Please download Odoo from:
    echo   https://www.odoo.com/page/download
    echo.
    echo OR GitHub:
    echo   https://github.com/odoo/odoo/releases
    echo.
)

echo ============================================================
echo.
echo After installation:
echo   1. Open browser: http://localhost:8069
echo   2. Create database: odoo
echo   3. Email: admin@example.com
echo   4. Password: admin
echo   5. Install "Invoicing" app
echo.
echo Then run:
echo   py create_odoo_invoice.py
echo.
pause
