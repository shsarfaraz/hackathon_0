#!/usr/bin/env python3
"""
Simulate WhatsApp Message Test
Creates a fake WhatsApp message to test the workflow
"""

from pathlib import Path
from datetime import datetime
import time

def create_test_message():
    print("=" * 60)
    print("WhatsApp Message Simulator")
    print("=" * 60)
    print()
    
    # Create test message
    vault_path = Path('./AI_Employee_Vault/Needs_Action')
    vault_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().isoformat()
    
    content = f"""---
type: whatsapp_message
from: +923001234567
received: {timestamp}
priority: high
status: pending
keywords_matched: urgent, invoice
---

# WhatsApp Message

## From
+923001234567 (Test Contact)

## Message
urgent: Bhai, please send me the invoice for last month. I need it for accounting.

## Timestamp
{timestamp}

## Actions
- [ ] Review and respond
- [ ] Generate invoice
- [ ] Send via email
- [ ] Mark as done
"""
    
    filename = f'WHATSAPP_Test_User_{int(time.time())}.md'
    filepath = vault_path / filename
    filepath.write_text(content, encoding='utf-8')
    
    print("[OK] Created test WhatsApp message:")
    print(f"  File: {filename}")
    print(f"  Location: AI_Employee_Vault/Needs_Action/")
    print()
    print("Next steps:")
    print("1. Check the file:")
    print(f"   notepad {filepath}")
    print()
    print("2. Run orchestrator to process it:")
    print("   python orchestrator.py ./AI_Employee_Vault")
    print()
    print("3. Or move to Done manually:")
    print(f"   move {filepath} AI_Employee_Vault\\Done\\")
    print()
    print("=" * 60)

if __name__ == "__main__":
    create_test_message()
