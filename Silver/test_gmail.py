#!/usr/bin/env python3
"""
Test Gmail Watcher
Quick test to verify Gmail integration is working
"""

import sys
from pathlib import Path
from gmail_watcher import GmailWatcher
import time

def test_gmail_watcher():
    print("=" * 60)
    print("Gmail Watcher Test")
    print("=" * 60)
    print()
    
    # Check credentials file
    creds_file = Path('gmail_credentials.json')
    if not creds_file.exists():
        print("[FAIL] gmail_credentials.json not found!")
        print("       Please set up Gmail credentials first.")
        return False
    
    print("[OK] Gmail credentials file found")
    
    # Check vault
    vault_path = Path('./AI_Employee_Vault')
    if not vault_path.exists():
        print("[FAIL] AI_Employee_Vault not found!")
        return False
    
    print("[OK] Vault directory exists")
    
    # Initialize watcher
    try:
        print("\nInitializing Gmail Watcher...")
        watcher = GmailWatcher(
            vault_path=str(vault_path),
            credentials_path=str(creds_file),
            check_interval=30
        )
        print("[OK] Gmail Watcher initialized")
    except Exception as e:
        print(f"[FAIL] Failed to initialize Gmail Watcher: {str(e)}")
        return False
    
    # Test check_for_updates
    print("\nChecking Gmail for new messages...")
    try:
        messages = watcher.check_for_updates()
        print(f"[OK] Found {len(messages)} new messages")
        
        if messages:
            print(f"\n[INFO] Creating action files for {len(messages)} messages...")
            for msg in messages:
                action_file = watcher.create_action_file(msg)
                print(f"       Created: {action_file.name}")
        else:
            print("\n[INFO] No new messages found.")
            print("       This is normal if you don't have unread important emails.")
            print("       Try sending yourself an email to test.")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Error checking Gmail: {str(e)}")
        print("\n[INFO] Common issues:")
        print("       1. Gmail API not enabled in Google Cloud Console")
        print("       2. Credentials expired - re-run setup_gmail.py")
        print("       3. Internet connection issue")
        return False

def main():
    print()
    success = test_gmail_watcher()
    
    print()
    print("=" * 60)
    if success:
        print("[SUCCESS] Gmail Watcher test completed!")
        print()
        print("Next steps:")
        print("1. Check AI_Employee_Vault/Needs_Action folder for new email files")
        print("2. Send yourself a test email to see the watcher in action")
        print("3. Run: start_ai_employee.bat to start full system")
    else:
        print("[WARNING] Gmail Watcher test failed!")
        print()
        print("To fix:")
        print("1. Run: python setup_gmail.py to re-authenticate")
        print("2. Check your internet connection")
        print("3. Verify Gmail API is enabled in Google Cloud Console")
    print("=" * 60)
    print()

if __name__ == "__main__":
    main()
