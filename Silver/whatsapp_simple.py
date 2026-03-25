#!/usr/bin/env python3
"""
Simple WhatsApp Integration - Manual Forward Method
This is more reliable than browser automation

How it works:
1. Forward WhatsApp messages to a special email number
2. Gmail watcher will pick them up
3. AI Employee will process them

OR use WhatsApp Business API (Twilio) for automation
"""

import json
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_whatsapp_message_manually():
    """
    Manually create a WhatsApp message action file
    Use this when you receive an important WhatsApp message
    """
    print("=" * 60)
    print("Create WhatsApp Action File (Manual)")
    print("=" * 60)
    print()
    
    # Get sender
    sender = input("Sender name/number: ").strip()
    if not sender:
        print("Sender is required!")
        return None
    
    # Get message
    print("\nMessage content:")
    message = input("> ").strip()
    if not message:
        print("Message is required!")
        return None
    
    # Keywords to check
    keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'problem', 'question', 'need', 'now']
    matched = [kw for kw in keywords if kw in message.lower()]
    
    # Create action file
    vault_path = Path('./AI_Employee_Vault/Needs_Action')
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
keywords_matched: {', '.join(matched) if matched else 'manual'}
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
- [ ] Mark as done after handling
"""
    
    filepath.write_text(content, encoding='utf-8')
    
    print()
    print("-" * 60)
    print(f"Created: {filename}")
    print(f"Location: AI_Employee_Vault/Needs_Action/")
    print("-" * 60)
    
    return filepath


def check_whatsapp_session():
    """Check if WhatsApp session exists"""
    session_dir = Path('./whatsapp_session')
    
    print("WhatsApp Session Status")
    print("-" * 40)
    
    if session_dir.exists():
        files = list(session_dir.glob('*'))
        if files:
            print(f"[OK] Session exists ({len(files)} files)")
            print(f"     Path: {session_dir.absolute()}")
            print()
            print("     WhatsApp watcher should work if logged in.")
            return True
        else:
            print(f"[EMPTY] Session directory exists but no data")
    else:
        print(f"[NOT FOUND] No session directory")
    
    print()
    print("     Run: python whatsapp_login.py")
    print()
    return False


def main():
    print()
    print("WhatsApp Integration Options")
    print("=" * 60)
    print()
    print("1. Manual Message Entry (Most Reliable)")
    print("   - You forward important messages manually")
    print("   - No automation issues")
    print()
    print("2. Browser Automation (Current - Has Issues)")
    print("   - Automated WhatsApp Web monitoring")
    print("   - May have loading/reliability issues")
    print()
    print("3. Twilio API (Best for Production)")
    print("   - Official WhatsApp Business API")
    print("   - Requires Twilio account")
    print()
    print("=" * 60)
    print()
    
    # Check session
    has_session = check_whatsapp_session()
    
    print()
    print("Options:")
    print("  1 - Create manual WhatsApp message")
    print("  2 - Try automated watcher (if logged in)")
    print("  3 - Do WhatsApp login")
    print("  4 - Exit")
    print()
    
    choice = input("Your choice (1-4): ").strip()
    
    if choice == '1':
        create_whatsapp_message_manually()
    elif choice == '2':
        if has_session:
            print()
            print("Starting WhatsApp watcher...")
            print("Press Ctrl+C to stop")
            print()
            import subprocess
            subprocess.run(['python', 'whatsapp_watcher.py', './AI_Employee_Vault', './whatsapp_session'])
        else:
            print("\nNo session found. Please login first (option 3)")
    elif choice == '3':
        print()
        import subprocess
        subprocess.run(['python', 'whatsapp_login.py'])
    elif choice == '4':
        print("\nExiting...")
    else:
        print("\nInvalid choice!")


if __name__ == "__main__":
    main()
