@echo off
REM Ollama Auto-Start Script
REM This ensures Ollama service is always running

REM Check if Ollama is already running
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find "ollama.exe" >nul
if %errorlevel% equ 0 (
    echo Ollama already running
    exit /b 0
)

REM Start Ollama service
echo Starting Ollama...
start "Ollama Service" "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve

REM Wait for Ollama to start
timeout /t 5 /nobreak >nul

REM Verify Ollama started
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find "ollama.exe" >nul
if %errorlevel% equ 0 (
    echo Ollama started successfully
) else (
    echo Failed to start Ollama
)
