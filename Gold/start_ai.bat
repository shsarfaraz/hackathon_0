@echo off
echo ========================================
echo  AI Employee - Starting Services
echo ========================================
echo.

echo [1/3] Starting Ollama Service...
start "Ollama Service" "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve
timeout /t 5 /nobreak >nul
echo ✓ Ollama Service started
echo.

echo [2/3] Loading AI Model (phi3 - FAST)...
echo     Model: phi3 (1.8GB, fastest)
echo     First time: Will download (5-10 min)
echo     Next times: Instant load
start "AI Model" cmd /k ""C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" run phi3"
timeout /t 3 /nobreak >nul
echo ✓ Model loading in background
echo.

echo [3/3] Starting Web Server...
cd E:\GenerativeAI\hackathon_0\Gold
.venv\Scripts\activate
python approval_web.py

echo.
echo ========================================
echo  Server Stopped
echo ========================================
