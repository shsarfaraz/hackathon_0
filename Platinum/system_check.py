"""
Platinum Tier - Complete System Test
Tests all components before starting
"""

import sys
from pathlib import Path

print("=" * 60)
print("PLATINUM TIER - SYSTEM CHECK")
print("=" * 60)
print()

# Test 1: Python version
print("Test 1: Python Version")
print(f"  Python: {sys.version.split()[0]}")
print("  ✅ PASS")
print()

# Test 2: Import tests
print("Test 2: Python Imports")
try:
    import flask
    print("  ✅ Flask OK")
except:
    print("  ❌ Flask MISSING")

try:
    import openai
    print("  ✅ OpenAI OK")
except:
    print("  ❌ OpenAI MISSING")

try:
    from claim_manager import ClaimManager
    print("  ✅ ClaimManager OK")
except:
    print("  ❌ ClaimManager MISSING")

try:
    from a2a_messenger import A2AMessenger
    print("  ✅ A2AMessenger OK")
except:
    print("  ❌ A2AMessenger MISSING")

try:
    from cloud_agent import CloudAgent
    print("  ✅ CloudAgent OK")
except:
    print("  ❌ CloudAgent MISSING")

try:
    from local_agent import LocalAgent
    print("  ✅ LocalAgent OK")
except:
    print("  ❌ LocalAgent MISSING")

print()

# Test 3: File checks
print("Test 3: Core Files")
files_to_check = [
    'gmail_watcher.py',
    'whatsapp_watcher.py',
    'cloud_agent.py',
    'local_agent.py',
    'orchestrator.py',
    'approval_web.py',
    'claim_manager.py',
    'a2a_messenger.py',
    'health_monitor.py',
    'vault_sync.py'
]

for file in files_to_check:
    if Path(file).exists():
        print(f"  ✅ {file}")
    else:
        print(f"  ❌ {file} MISSING")

print()

# Test 4: Directory checks
print("Test 4: Vault Directories")
vault_dirs = [
    'AI_Employee_Vault/Inbox',
    'AI_Employee_Vault/Needs_Action',
    'AI_Employee_Vault/In_Progress/Cloud',
    'AI_Employee_Vault/In_Progress/Local',
    'AI_Employee_Vault/Pending_Approval',
    'AI_Employee_Vault/Approved',
    'AI_Employee_Vault/Done',
    'AI_Employee_Vault/Updates',
    'AI_Employee_Vault/Signals',
    'AI_Employee_Vault/Logs'
]

for dir_path in vault_dirs:
    if Path(dir_path).exists():
        print(f"  ✅ {dir_path}")
    else:
        print(f"  ❌ {dir_path} MISSING")
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"     Created: {dir_path}")

print()

# Test 5: Credentials check
print("Test 5: Credentials")
if Path('.env').exists():
    print("  ✅ .env file exists")
    with open('.env', 'r') as f:
        content = f.read()
        if 'OPENAI_API_KEY' in content and 'sk-' in content:
            print("  ✅ OpenAI API Key configured")
        else:
            print("  ⚠️ OpenAI API Key missing or invalid")
        if 'GEMINI_API_KEY' in content:
            print("  ✅ Gemini API Key configured")
        else:
            print("  ⚠️ Gemini API Key missing")
else:
    print("  ❌ .env file MISSING")

if Path('gmail_credentials.json').exists():
    print("  ✅ Gmail credentials exist")
else:
    print("  ❌ Gmail credentials MISSING")

if Path('gmail_token.json').exists():
    print("  ✅ Gmail token exists")
else:
    print("  ⚠️ Gmail token MISSING (run setup_gmail.py)")

print()

# Test 6: Initialize components
print("Test 6: Component Initialization")
try:
    cm = ClaimManager('./AI_Employee_Vault', 'cloud')
    print("  ✅ ClaimManager (Cloud) initialized")
except Exception as e:
    print(f"  ❌ ClaimManager (Cloud) failed: {e}")

try:
    cm = ClaimManager('./AI_Employee_Vault', 'local')
    print("  ✅ ClaimManager (Local) initialized")
except Exception as e:
    print(f"  ❌ ClaimManager (Local) failed: {e}")

try:
    agent = CloudAgent('./AI_Employee_Vault')
    print("  ✅ CloudAgent initialized")
except Exception as e:
    print(f"  ❌ CloudAgent failed: {e}")

try:
    agent = LocalAgent('./AI_Employee_Vault')
    print("  ✅ LocalAgent initialized")
except Exception as e:
    print(f"  ❌ LocalAgent failed: {e}")

print()
print("=" * 60)
print("SYSTEM CHECK COMPLETE")
print("=" * 60)
print()

input("Press Enter to exit...")
