@echo off
echo ============================================================
echo Gmail Token Refresh
echo ============================================================
echo.
echo Target Email: shsarfaraz585@gmail.com
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found!
    echo Please create it first: python -m venv .venv
    pause
    exit /b 1
)

REM Check if credentials file exists
if not exist "gmail_credentials.json" (
    echo [ERROR] gmail_credentials.json not found!
    echo Please download it from Google Cloud Console
    pause
    exit /b 1
)

echo Starting token refresh...
echo.
echo IMPORTANT: Browser will open - SELECT THE CORRECT ACCOUNT:
echo            shsarfaraz585@gmail.com
echo.

REM Run the OAuth flow to refresh token
.venv\Scripts\python.exe setup_gmail.py

echo.
echo ============================================================
echo Token refresh complete!
echo ============================================================
pause
