@echo off
chcp 65001 >nul
title Restore Silver Tier Email & WhatsApp

cls
echo ============================================================
echo RESTORE SILVER TIER EMAIL & WHATSAPP
echo ============================================================
echo.
echo This will copy working Silver Tier files to Gold:
echo   - gmail_watcher.py
echo   - approve_emails.py
echo   - whatsapp_watcher.py
echo   - base_watcher.py
echo   - whatsapp_session/ (folder)
echo   - gmail_processed_ids.json (if exists)
echo   - gmail_token.json (if exists)
echo.
echo Source: E:\GenerativeAI\hackathon_0\Silver
echo Target: E:\GenerativeAI\hackathon_0\Gold
echo ============================================================
echo.

set SILVER=E:\GenerativeAI\hackathon_0\Silver
set GOLD=E:\GenerativeAI\hackathon_0\Gold

REM Check if Silver exists
if not exist "%SILVER%" (
    echo [ERROR] Silver folder not found: %SILVER%
    echo.
    pause
    exit /b 1
)

echo [INFO] Checking Silver Tier files...
echo.

set COPIED=0
set FAILED=0

REM 1. gmail_watcher.py
if exist "%SILVER%\gmail_watcher.py" (
    copy /Y "%SILVER%\gmail_watcher.py" "%GOLD%\gmail_watcher.py" >nul
    if errorlevel 1 (
        echo [FAIL] gmail_watcher.py
        set /a FAILED+=1
    ) else (
        echo [OK] gmail_watcher.py
        set /a COPIED+=1
    )
) else (
    echo [SKIP] gmail_watcher.py (not in Silver)
)

REM 2. approve_emails.py
if exist "%SILVER%\approve_emails.py" (
    copy /Y "%SILVER%\approve_emails.py" "%GOLD%\approve_emails.py" >nul
    if errorlevel 1 (
        echo [FAIL] approve_emails.py
        set /a FAILED+=1
    ) else (
        echo [OK] approve_emails.py
        set /a COPIED+=1
    )
) else (
    echo [SKIP] approve_emails.py (not in Silver)
)

REM 3. whatsapp_watcher.py
if exist "%SILVER%\whatsapp_watcher.py" (
    copy /Y "%SILVER%\whatsapp_watcher.py" "%GOLD%\whatsapp_watcher.py" >nul
    if errorlevel 1 (
        echo [FAIL] whatsapp_watcher.py
        set /a FAILED+=1
    ) else (
        echo [OK] whatsapp_watcher.py
        set /a COPIED+=1
    )
) else (
    echo [SKIP] whatsapp_watcher.py (not in Silver)
)

REM 4. base_watcher.py
if exist "%SILVER%\base_watcher.py" (
    copy /Y "%SILVER%\base_watcher.py" "%GOLD%\base_watcher.py" >nul
    if errorlevel 1 (
        echo [FAIL] base_watcher.py
        set /a FAILED+=1
    ) else (
        echo [OK] base_watcher.py
        set /a COPIED+=1
    )
) else (
    echo [SKIP] base_watcher.py (not in Silver)
)

REM 5. whatsapp_session folder
if exist "%SILVER%\whatsapp_session" (
    xcopy "%SILVER%\whatsapp_session" "%GOLD%\whatsapp_session" /E /I /Y >nul
    if errorlevel 1 (
        echo [FAIL] whatsapp_session folder
        set /a FAILED+=1
    ) else (
        echo [OK] whatsapp_session folder
        set /a COPIED+=1
    )
) else (
    echo [SKIP] whatsapp_session folder (not in Silver)
)

REM 6. gmail_processed_ids.json
if exist "%SILVER%\gmail_processed_ids.json" (
    copy /Y "%SILVER%\gmail_processed_ids.json" "%GOLD%\gmail_processed_ids.json" >nul
    if errorlevel 1 (
        echo [FAIL] gmail_processed_ids.json
        set /a FAILED+=1
    ) else (
        echo [OK] gmail_processed_ids.json
        set /a COPIED+=1
    )
) else (
    echo [INFO] gmail_processed_ids.json (not found, will create new)
)

REM 7. gmail_token.json
if exist "%SILVER%\gmail_token.json" (
    copy /Y "%SILVER%\gmail_token.json" "%GOLD%\gmail_token.json" >nul
    if errorlevel 1 (
        echo [FAIL] gmail_token.json
        set /a FAILED+=1
    ) else (
        echo [OK] gmail_token.json
        set /a COPIED+=1
    )
) else (
    echo [INFO] gmail_token.json (not found)
)

echo.
echo ============================================================
echo COPY COMPLETE!
echo ============================================================
echo.
echo Files copied: %COPIED%
echo Failed: %FAILED%
echo.

if %COPIED% GTR 0 (
    echo NEXT STEPS:
    echo.
    echo 1. Restart all services:
    echo    - Close all Python windows
    echo    - Run: start_working.bat
    echo.
    echo 2. Test email:
    echo    - Run: py approve_emails.py
    echo.
    echo 3. Test WhatsApp:
    echo    - Run: py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
    echo.
    echo 4. Check dashboard:
    echo    - Open: http://localhost:5000
    echo.
) else (
    echo [WARNING] No files were copied!
    echo Check that Silver folder exists and has the files.
    echo.
)

echo ============================================================
pause
