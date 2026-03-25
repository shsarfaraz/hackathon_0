@echo off
chcp 65001 >nul
title Start Odoo with Wkhtmltopdf

echo ============================================================
echo STARTING ODOO WITH WKHTMLTOPDF
echo ============================================================
echo.

REM Set wkhtmltopdf path
set WKHTMLTOPDF_PATH=C:\Program Files\Odoo 19.0.20260308\thirdparty\wkhtmltopdf.exe

REM Check if exists
if exist "%WKHTMLTOPDF_PATH%" (
    echo [OK] Wkhtmltopdf found: %WKHTMLTOPDF_PATH%
) else (
    echo [ERROR] Wkhtmltopdf not found!
    echo Please check: C:\Program Files\Odoo 19.0.20260308\thirdparty\
    pause
    exit /b 1
)

REM Start Odoo with config
echo.
echo Starting Odoo...
echo.

cd /d "C:\Program Files\Odoo 19.0.20260308\server"
start "Odoo Server" "C:\Program Files\Odoo 19.0.20260308\python\python.exe" "odoo-bin" --config="%APPDATA%\odoo\odoo.conf"

echo Odoo started!
echo.
echo Open browser: http://localhost:8069
echo.
echo ============================================================

timeout /t 5 >nul
start http://localhost:8069
