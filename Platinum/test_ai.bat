@echo off
echo Testing AI Content Generator...
echo.

echo Checking Ollama...
powershell -Command "try { $r = Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -TimeoutSec 10; Write-Host '✓ Ollama: Running' } catch { Write-Host '✗ Ollama: Not Running - Run: ollama serve' }"
echo.

echo Checking Web Server...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:5000' -TimeoutSec 5; Write-Host '✓ Web Server: Running' } catch { Write-Host '✗ Web Server: Not Running - Run: start_fresh.bat' }"
echo.

echo Testing AI Generation (this will take 15-30 seconds)...
echo.

powershell -Command "$r = Invoke-RestMethod -Uri 'http://localhost:5000/generate_ai_content' -Method POST -ContentType 'application/json' -Body '{\"subject\":\"Test Post\"}' -TimeoutSec 90; if($r.status -eq 'success') { Write-Host '✓ SUCCESS!'; Write-Host ''; Write-Host 'Content:'; Write-Host $r.content } else { Write-Host '✗ Error:' $r.error }"

echo.
echo ========================================
echo  Test Complete
echo ========================================
pause
