#!/usr/bin/env python3
"""
Email Approval System - Silver Tier
Copied from Silver with --background support
"""

from pathlib import Path
import shutil
import sys
import json
from datetime import datetime

# Track processed emails to avoid duplicates
PROCESSED_FILE = Path('./AI_Employee_Vault/Logs/email_processed.json')

def load_processed_emails():
    """Load already processed email IDs"""
    if PROCESSED_FILE.exists():
        try:
            with open(PROCESSED_FILE, 'r') as f:
                return set(json.load(f))
        except:
            pass
    return set()

def save_processed_email(email_id):
    """Mark email as processed"""
    processed = load_processed_emails()
    processed.add(email_id)
    # Keep only last 1000 IDs
    processed = list(processed)[-1000:]
    PROCESSED_FILE.parent.mkdir(exist_ok=True)
    with open(PROCESSED_FILE, 'w') as f:
        json.dump(list(processed), f)

def list_pending_emails():
    """List all pending approval emails"""
    pending_dir = Path('./AI_Employee_Vault/Pending_Approval')

    if not pending_dir.exists():
        return []

    # Search recursively in all subdirectories
    files = list(pending_dir.rglob('*.md'))
    return files

def approve_email(file_path):
    """Move file to Approved folder"""
    approved_dir = Path('./AI_Employee_Vault/Approved')
    approved_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    new_name = f'{file_path.stem}_approved_{timestamp}{file_path.suffix}'
    dest = approved_dir / new_name
    
    shutil.move(str(file_path), str(dest))
    print(f"[OK] Approved: {file_path.name}")
    
    if 'EMAIL_' in file_path.name:
        email_id = file_path.name.split('EMAIL_')[1].split('_')[0]
        save_processed_email(email_id)

def reject_email(file_path):
    """Move file to Rejected folder"""
    rejected_dir = Path('./AI_Employee_Vault/Rejected')
    rejected_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    new_name = f'{file_path.stem}_rejected_{timestamp}{file_path.suffix}'
    dest = rejected_dir / new_name
    
    shutil.move(str(file_path), str(dest))
    print(f"[OK] Rejected: {file_path.name}")

def main():
    """Main entry point"""
    # Check if running in background mode
    if '--background' in sys.argv:
        files = list_pending_emails()
        if files:
            print(f"[INFO] Found {len(files)} pending emails")
        else:
            print("[INFO] No pending emails")
        return
    
    # Interactive mode
    print("=" * 70)
    print("AI EMPLOYEE - EMAIL APPROVAL SYSTEM")
    print("=" * 70)
    print()
    
    while True:
        files = list_pending_emails()
        
        if not files:
            print("\n[INFO] No pending emails. Waiting...")
            import time
            time.sleep(60)
            continue
        
        print("\n" + "=" * 70)
        print("PENDING APPROVAL ITEMS")
        print("=" * 70)
        
        for i, file in enumerate(files, 1):
            print(f"[{i}] {file.name}")
        
        print("\n" + "-" * 70)
        print("COMMANDS:")
        print("  [number] - View email")
        print("  a [number] - Approve")
        print("  r [number] - Reject")
        print("  a all - Approve all")
        print("  r all - Reject all")
        print("  q - Quit")
        print("-" * 70)
        
        try:
            cmd = input("\nEnter command> ").strip().lower()
            
            if cmd == 'q':
                break
            elif cmd == 'a all':
                for f in files:
                    approve_email(f)
            elif cmd == 'r all':
                for f in files:
                    reject_email(f)
            elif cmd.startswith('a ') or cmd.startswith('r '):
                try:
                    num = int(cmd.split()[1])
                    if 1 <= num <= len(files):
                        if cmd[0] == 'a':
                            approve_email(files[num-1])
                        else:
                            reject_email(files[num-1])
                except:
                    print("Invalid command!")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {str(e)}")
    
    print("\nExiting...")

if __name__ == "__main__":
    main()
