#!/usr/bin/env python3
"""
Gmail Watcher - Silver Tier Style
Runs exactly like Silver Tier
"""

from gmail_watcher import GmailWatcher
from pathlib import Path
import time

def main():
    vault_path = "./AI_Employee_Vault"
    credentials_path = "./gmail_credentials.json"
    
    print("=" * 70)
    print("GMAIL WATCHER")
    print("=" * 70)
    print()
    
    # Initialize watcher
    watcher = GmailWatcher(vault_path, credentials_path, check_interval=120)
    
    print(f"[OK] Gmail Watcher started")
    print(f"[INFO] Checking every 120 seconds")
    print()
    
    # Run continuously
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\n[STOP] Stopping Gmail Watcher...")

if __name__ == "__main__":
    main()
