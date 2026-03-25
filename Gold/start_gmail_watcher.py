#!/usr/bin/env python3
"""
Gmail Watcher - Continuous Mode
Watches Gmail for new emails continuously
"""

from gmail_watcher import GmailWatcher
from pathlib import Path
import time
import sys

def main():
    print("=" * 70)
    print("GMAIL WATCHER - CONTINUOUS MODE")
    print("=" * 70)
    print()
    
    vault_path = "./AI_Employee_Vault"
    credentials_path = "./gmail_credentials.json"
    check_interval = 120  # Check every 2 minutes
    
    # Check if credentials exist
    if not Path(credentials_path).exists():
        print("[ERROR] gmail_credentials.json not found!")
        print("Please run setup_gmail.py first")
        return
    
    try:
        # Initialize Gmail watcher
        watcher = GmailWatcher(vault_path, credentials_path, check_interval)
        print(f"[OK] Gmail Watcher started")
        print(f"[INFO] Checking every {check_interval} seconds")
        print()
        
        # Run continuously
        while True:
            try:
                # Check for new emails
                emails = watcher.check_for_updates()
                
                # Create action files for new emails
                for email in emails:
                    try:
                        action_file = watcher.create_action_file(email)
                        print(f"[NEW EMAIL] Created: {action_file.name}")
                    except Exception as e:
                        print(f"[ERROR] Creating action file: {str(e)}")
                
                # Wait for next check
                if emails:
                    print(f"[INFO] Found {len(emails)} new emails. Waiting {check_interval}s...")
                else:
                    print(f"[INFO] No new emails. Waiting {check_interval}s...")
                
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                print("\n[STOP] Stopping Gmail Watcher...")
                break
            except Exception as e:
                print(f"[ERROR] {str(e)}")
                time.sleep(10)  # Wait before retrying
        
    except Exception as e:
        print(f"[ERROR] Failed to start Gmail Watcher: {str(e)}")
        print()
        print("Troubleshooting:")
        print("1. Run: py setup_gmail.py")
        print("2. Check credentials file exists")
        print()

if __name__ == "__main__":
    main()
