#!/usr/bin/env python3
"""
Test WhatsApp Watcher
Quick test to verify WhatsApp integration is working
"""

import sys
from pathlib import Path
from whatsapp_watcher import WhatsAppWatcher
import time

def test_whatsapp_watcher():
    print("=" * 60)
    print("WhatsApp Watcher Test")
    print("=" * 60)
    print()
    
    # Check vault
    vault_path = Path('./AI_Employee_Vault')
    if not vault_path.exists():
        print("[FAIL] AI_Employee_Vault not found!")
        return False
    
    print("[OK] Vault directory exists")
    
    # Check session folder
    session_path = Path('./whatsapp_session')
    session_path.mkdir(exist_ok=True)
    print("[OK] WhatsApp session directory ready")
    
    # Initialize watcher
    try:
        print("\nInitializing WhatsApp Watcher...")
        watcher = WhatsAppWatcher(
            vault_path=str(vault_path),
            session_path=str(session_path),
            check_interval=30
        )
        print("[OK] WhatsApp Watcher initialized")
    except Exception as e:
        print(f"[FAIL] Failed to initialize WhatsApp Watcher: {str(e)}")
        return False
    
    # Test check_for_updates
    print("\nChecking WhatsApp for new messages...")
    print("[INFO] This will open a browser window for WhatsApp Web")
    print("[INFO] First time: Scan QR code with your phone")
    print("[INFO] Subsequent times: Session will be auto-loaded")
    print()
    
    try:
        messages = watcher.check_for_updates()
        print(f"[OK] Found {len(messages)} messages with keywords")
        
        if messages:
            print(f"\n[INFO] Creating action files for {len(messages)} messages...")
            for msg in messages:
                action_file = watcher.create_action_file(msg)
                print(f"       Created: {action_file.name}")
        else:
            print("\n[INFO] No new messages with keywords found.")
            print("       Keywords monitored: urgent, asap, invoice, payment, help, etc.")
            print("       Try sending a WhatsApp message with these keywords to test.")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Error checking WhatsApp: {str(e)}")
        print("\n[INFO] Common issues:")
        print("       1. WhatsApp Web not logged in - scan QR code first")
        print("       2. Browser issue - try running playwright install chromium")
        print("       3. Internet connection issue")
        return False

def main():
    print()
    success = test_whatsapp_watcher()
    
    print()
    print("=" * 60)
    if success:
        print("[SUCCESS] WhatsApp Watcher test completed!")
        print()
        print("Next steps:")
        print("1. Check AI_Employee_Vault/Needs_Action folder for message files")
        print("2. Send a WhatsApp message with keywords: 'urgent', 'invoice', 'payment'")
        print("3. Run: start_ai_employee.bat to start full system")
    else:
        print("[WARNING] WhatsApp Watcher test failed!")
        print()
        print("To fix:")
        print("1. Open WhatsApp Web in your browser and login manually first")
        print("2. Run: playwright install chromium (if browser issue)")
        print("3. Check your internet connection")
    print("=" * 60)
    print()

if __name__ == "__main__":
    main()
