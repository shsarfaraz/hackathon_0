#!/usr/bin/env python3
"""
Clean and Reset WhatsApp Messages
Use this to clear all pending WhatsApp messages and start fresh
"""

from pathlib import Path
import shutil

def clean_whatsapp():
    vault = Path('./AI_Employee_Vault')
    session = Path('./whatsapp_session')
    
    print("=" * 60)
    print("WhatsApp Cleanup Tool")
    print("=" * 60)
    print()
    
    # Delete all WhatsApp files from all folders
    folders = [
        vault / 'Needs_Action',
        vault / 'Pending_Approval',
        vault / 'Approved',
        vault / 'Rejected',
        vault / 'Done'
    ]
    
    for folder in folders:
        if folder.exists():
            files = list(folder.glob('WHATSAPP*.md'))
            for f in files:
                f.unlink()
                print(f"Deleted: {f.name}")
    
    # Delete processed messages file
    processed = session / 'processed_messages.json'
    if processed.exists():
        processed.unlink()
        print(f"Deleted: processed_messages.json")
    
    print()
    print("=" * 60)
    print("✓ Cleanup Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Restart WhatsApp watcher:")
    print("   .venv\\Scripts\\python.exe whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session")
    print()
    print("2. Send a new WhatsApp message with keywords:")
    print("   urgent: Test message")
    print()
    print("3. Check dashboard: http://localhost:5000")
    print()

if __name__ == "__main__":
    clean_whatsapp()
