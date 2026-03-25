@echo off
REM Quick Cleanup - Delete test files directly
echo ============================================================
echo CLEANUP: Deleting Test Files
echo ============================================================
echo.

REM Delete test scripts
del /Q test_3_claim_manager.py 2>nul
del /Q test_4_a2a_messenger.py 2>nul
del /Q test_5_vault_sync.py 2>nul
del /Q cleanup_test_files.py 2>nul
echo ✅ Test scripts deleted

REM Clean vault test data
del /Q AI_Employee_Vault\Inbox\*.md 2>nul
del /Q AI_Employee_Vault\Needs_Action\*.md 2>nul
del /Q AI_Employee_Vault\In_Progress\Cloud\*.md 2>nul
del /Q AI_Employee_Vault\In_Progress\Cloud\*.json 2>nul
del /Q AI_Employee_Vault\In_Progress\Local\*.md 2>nul
del /Q AI_Employee_Vault\Pending_Approval\*.md 2>nul
del /Q AI_Employee_Vault\Approved\*.md 2>nul
del /Q AI_Employee_Vault\Updates\*.md 2>nul
del /Q AI_Employee_Vault\Signals\*_inbox\*.json 2>nul
del /Q AI_Employee_Vault\Audit\Demo\*.json 2>nul
del /Q AI_Employee_Vault\Audit\*.json 2>nul
echo ✅ Vault test data deleted

REM Clean logs
del /Q AI_Employee_Vault\Logs\*.log 2>nul
echo ✅ Log files deleted

echo.
echo ============================================================
echo CLEANUP COMPLETE
echo ============================================================
echo.
pause
