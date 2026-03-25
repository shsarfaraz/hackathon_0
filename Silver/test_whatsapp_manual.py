#!/usr/bin/env python3
"""
Manual WhatsApp Test Guide
Use this when Playwright browser is not fully installed
"""

from pathlib import Path
from datetime import datetime
import json

def create_test_whatsapp_message():
    """
    Create a test WhatsApp message manually
    This simulates what the WhatsApp watcher would create
    """
    print("=" * 60)
    print("WhatsApp Manual Test")
    print("=" * 60)
    print()
    
    # Get sender name
    sender = input("Enter sender name (e.g., 'John Doe'): ").strip()
    if not sender:
        sender = "Test User"
    
    # Get message
    print("\nEnter message text:")
    print("(Include keywords like: urgent, invoice, payment, asap, help)")
    message = input("> ").strip()
    if not message:
        message = "urgent: Please send me the invoice for this month"
    
    # Create action file
    needs_action_dir = Path('./AI_Employee_Vault/Needs_Action')
    needs_action_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().isoformat()
    sender_clean = "".join(c for c in sender if c.isalnum() or c in (' ', '-', '_')).rstrip()
    if len(sender_clean) > 30:
        sender_clean = sender_clean[:30]
    
    filename = f'WHATSAPP_{sender_clean.replace(" ", "_")}_{int(datetime.now().timestamp())}.md'
    filepath = needs_action_dir / filename
    
    keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'problem', 'question', 'need', 'now']
    matched_keywords = [kw for kw in keywords if kw in message.lower()]
    
    content = f"""---
type: whatsapp_message
from: {sender}
received: {timestamp}
priority: high
status: pending
keywords_matched: {', '.join(matched_keywords) if matched_keywords else 'manual_test'}
---

# New WhatsApp Message

## Sender
{sender}

## Message Content
{message}

## Timestamp
{timestamp}

## Suggested Actions
- [ ] Review message content
- [ ] Determine urgency level
- [ ] Check Company Handbook for response guidelines
- [ ] Draft appropriate response
- [ ] Send response via WhatsApp or escalate as needed

## Classification
- [ ] Urgent request - requires immediate attention
- [ ] Payment inquiry - review and respond appropriately
- [ ] Customer service issue - address promptly
- [ ] General inquiry - routine response

---
*This is a manually created test message*
"""
    
    filepath.write_text(content, encoding='utf-8')
    
    print()
    print("-" * 60)
    print("[SUCCESS] Test WhatsApp message created!")
    print("-" * 60)
    print()
    print(f"File created: {filepath.name}")
    print(f"Location: AI_Employee_Vault/Needs_Action/")
    print()
    print("Next steps:")
    print("1. Run the orchestrator to process this message:")
    print("   python orchestrator.py ./AI_Employee_Vault --continuous --interval 30")
    print()
    print("2. Or manually move it to Done folder after review:")
    print(f"   move {filepath} AI_Employee_Vault\\Done\\")
    print()
    print("3. Check Dashboard for update:")
    print("   notepad AI_Employee_Vault\\Dashboard.md")
    print()
    print("=" * 60)

def check_whatsapp_session():
    """Check if WhatsApp session exists"""
    session_dir = Path('./whatsapp_session')
    
    print("WhatsApp Session Check")
    print("-" * 40)
    
    if session_dir.exists():
        files = list(session_dir.glob('*'))
        if files:
            print(f"[OK] Session directory exists with {len(files)} files")
            print(f"     Path: {session_dir}")
            print()
            print("     WhatsApp watcher should work once Playwright finishes installing.")
        else:
            print(f"[INFO] Session directory exists but is empty")
            print(f"       Path: {session_dir}")
            print()
            print("       First login required:")
            print("       1. Run: python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session")
            print("       2. Scan QR code with your phone")
            print("       3. Session will be saved for future use")
    else:
        print(f"[INFO] No session directory found")
        print()
        print("       Creating directory...")
        session_dir.mkdir(exist_ok=True)
        print(f"       Created: {session_dir}")
        print()
        print("       First login required (see above)")
    
    print()

def main():
    print()
    check_whatsapp_session()
    print()
    
    response = input("Do you want to create a test WhatsApp message? (y/n): ").strip().lower()
    if response == 'y':
        create_test_whatsapp_message()
    else:
        print("\n[INFO] No test message created.")
        print("       To test manually, send a WhatsApp message with keywords:")
        print("       - urgent")
        print("       - invoice")
        print("       - payment")
        print("       - asap")
        print("       - help")
    
    print()

if __name__ == "__main__":
    main()
