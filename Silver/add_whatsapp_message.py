#!/usr/bin/env python3
"""
Quick WhatsApp Message Entry
Run this when you receive an important WhatsApp message
"""

from pathlib import Path
from datetime import datetime
import sys

def add_whatsapp_message():
    print()
    print("=" * 60)
    print("Add WhatsApp Message to Approval Dashboard")
    print("=" * 60)
    print()
    
    # Get sender
    sender = input("Sender (name/number): ").strip()
    if not sender:
        print("❌ Sender is required!")
        return
    
    # Get message
    print()
    print("Message content:")
    message = input("> ").strip()
    if not message:
        print("❌ Message is required!")
        return
    
    # Create file
    vault_path = Path('./AI_Employee_Vault/Pending_Approval')
    vault_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().isoformat()
    sender_clean = "".join(c for c in sender if c.isalnum() or c in (' ', '-', '_')).rstrip()[:30]
    
    filename = f'WHATSAPP_{sender_clean}_{int(datetime.now().timestamp())}.md'
    filepath = vault_path / filename
    
    content = f"""---
type: whatsapp_message
from: {sender}
received: {timestamp}
priority: high
status: pending
---

# WhatsApp Message

## From
{sender}

## Message
{message}

## Received
{timestamp}

## Actions
- [ ] Review and respond
- [ ] Mark as done

"""
    
    filepath.write_text(content, encoding='utf-8')
    
    print()
    print("=" * 60)
    print("✅ Message added to Pending Approval!")
    print("=" * 60)
    print()
    print(f"File: {filename}")
    print()
    print("Next steps:")
    print("1. Open dashboard: http://localhost:5000")
    print("2. Click on 📱 WhatsApp tab")
    print("3. Review and Approve the message")
    print()

if __name__ == "__main__":
    add_whatsapp_message()
