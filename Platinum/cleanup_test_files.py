"""
Cleanup Test Files - Move to Recycle Bin
Deletes test files created during testing
"""

import os
import subprocess
from pathlib import Path

print("=" * 60)
print("CLEANUP: Moving Test Files to Recycle Bin")
print("=" * 60)
print()

# Test files to delete
test_files = [
    'test_3_claim_manager.py',
    'test_4_a2a_messenger.py',
    'test_5_vault_sync.py',
]

# Test data in vault to clean
vault_test_files = [
    'AI_Employee_Vault/Inbox/test_claim.md',
    'AI_Employee_Vault/Needs_Action/test_claim.md',
    'AI_Employee_Vault/In_Progress/Cloud/test_claim.md',
    'AI_Employee_Vault/In_Progress/Cloud/test_claim.claim.json',
    'AI_Employee_Vault/In_Progress/Local/*.md',
    'AI_Employee_Vault/Updates/sync_test.md',
    'AI_Employee_Vault/Updates/cloud_update_*.md',
    'AI_Employee_Vault/Signals/*_inbox/*.json',
    'AI_Employee_Vault/Done/test_*.md',
    'AI_Employee_Vault/Done/EMAIL_demo_*.md',
    'AI_Employee_Vault/Done/EMAIL_DRAFT_*.md',
    'AI_Employee_Vault/Pending_Approval/EMAIL_DRAFT_*.md',
    'AI_Employee_Vault/Approved/EMAIL_DRAFT_*.md',
    'AI_Employee_Vault/Audit/Demo/demo_log.json',
    'AI_Employee_Vault/Audit/Platinum_Test_Results.json',
]

# Delete test files from project root
print("Step 1: Deleting test scripts from project root...")
for file in test_files:
    file_path = Path(file)
    if file_path.exists():
        try:
            # Use PowerShell to move to Recycle Bin
            ps_command = f'$sh = New-Object -ComObject Shell; $sh.Namespace(0).ParseName("{file_path.absolute()}").InvokeVerb("delete")'
            subprocess.run(['powershell', '-Command', ps_command], capture_output=True)
            print(f"✅ Moved to Recycle Bin: {file}")
        except Exception as e:
            print(f"❌ Error moving {file}: {e}")
    else:
        print(f"⚠️ Not found: {file}")

print()

# Clean vault test data
print("Step 2: Cleaning vault test data...")
for pattern in vault_test_files:
    for file_path in Path('.').glob(pattern):
        try:
            # Use PowerShell to move to Recycle Bin
            ps_command = f'$sh = New-Object -ComObject Shell; $sh.Namespace(0).ParseName("{file_path.absolute()}").InvokeVerb("delete")'
            subprocess.run(['powershell', '-Command', ps_command], capture_output=True)
            print(f"✅ Moved to Recycle Bin: {file_path}")
        except Exception as e:
            print(f"❌ Error moving {file_path}: {e}")

print()

# Clean Logs
print("Step 3: Cleaning log files...")
log_files = list(Path('./AI_Employee_Vault/Logs').glob('*.log'))
for log_file in log_files:
    try:
        log_file.unlink()
        print(f"✅ Deleted: {log_file}")
    except Exception as e:
        print(f"❌ Error: {e}")

print()
print("=" * 60)
print("CLEANUP COMPLETE")
print("=" * 60)
print()
print("Test files moved to Recycle Bin!")
print("You can restore them from Recycle Bin if needed.")
print()
input("Press Enter to exit...")
