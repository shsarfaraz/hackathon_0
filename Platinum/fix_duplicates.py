#!/usr/bin/env python3
"""
Fix Duplicate Issues - Clear Old Processed Data
Resets WhatsApp and Email processed tracking to fix duplicate display issues
"""

from pathlib import Path
import json
import shutil

def fix_duplicates():
    vault = Path('./AI_Employee_Vault')
    
    print("=" * 70)
    print("GOLD TIER - FIX DUPLICATE ISSUES")
    print("=" * 70)
    print()
    
    # 1. Clear WhatsApp processed messages
    whatsapp_session = Path('./whatsapp_session')
    processed_file = whatsapp_session / 'processed_messages.json'
    if processed_file.exists():
        processed_file.unlink()
        print("[OK] Cleared WhatsApp processed messages")
    else:
        print("[INFO] No WhatsApp processed messages to clear")
    
    # 2. Clear Gmail processed IDs
    gmail_processed = Path('./gmail_processed_ids.json')
    if gmail_processed.exists():
        gmail_processed.unlink()
        print("[OK] Cleared Gmail processed IDs")
    else:
        print("[INFO] No Gmail processed IDs to clear")
    
    # 3. Move any duplicate files from Pending_Approval to Done
    pending_dir = vault / 'Pending_Approval'
    done_dir = vault / 'Done'
    
    if pending_dir.exists():
        whatsapp_files = list(pending_dir.glob('WHATSAPP_*.md'))
        email_files = list(pending_dir.glob('EMAIL_*.md'))
        
        if whatsapp_files or email_files:
            print()
            print("Moving old pending files to Done folder...")
            done_dir.mkdir(exist_ok=True)
            
            for file in whatsapp_files + email_files:
                dest = done_dir / f'OLD_PENDING_{file.name}'
                shutil.move(str(file), str(dest))
                print(f"  Moved: {file.name}")
    
    # 4. Clear email processed log
    email_log = vault / 'Logs' / 'email_processed.json'
    if email_log.exists():
        email_log.unlink()
        print("[OK] Cleared email processed log")
    
    print()
    print("=" * 70)
    print("FIX COMPLETE!")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Restart WhatsApp watcher:")
    print("   py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session")
    print()
    print("2. Restart Gmail watcher:")
    print("   py approve_emails.py")
    print()
    print("3. Check web dashboard:")
    print("   http://localhost:5000")
    print()
    print("Note: New messages will now be tracked properly without duplicates!")
    print("=" * 70)

if __name__ == "__main__":
    fix_duplicates()
