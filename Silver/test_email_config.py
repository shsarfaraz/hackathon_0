#!/usr/bin/env python3
"""
Test Email Sending
Test if Gmail configuration is working
"""

from pathlib import Path
import json

def test_email_config():
    print("=" * 60)
    print("Email Configuration Test")
    print("=" * 60)
    print()
    
    # Check credentials
    creds_file = Path('gmail_credentials.json')
    token_file = Path('gmail_token.json')
    
    if not creds_file.exists():
        print("[X] Gmail credentials not found!")
        return False
    print("[OK] Gmail credentials found")
    
    if not token_file.exists():
        print("[X] Gmail token not found!")
        print()
        print("Run this to authenticate:")
        print("  .venv\\Scripts\\python.exe setup_gmail.py")
        return False
    print("[OK] Gmail token found")
    
    # Load and check token
    with open(token_file, 'r') as f:
        token_data = json.load(f)
    
    if 'token' in token_data or 'access_token' in token_data:
        print("[OK] Gmail authenticated")
    else:
        print("[WARN] Token may be invalid")
        print()
        print("Run this to re-authenticate:")
        print("  .venv\\Scripts\\python.exe setup_gmail.py")
        return False
    
    print()
    print("=" * 60)
    print("Email configuration is READY!")
    print("=" * 60)
    print()
    print("To send test email, run:")
    print("  .venv\\Scripts\\python.exe test_send_email.py")
    print()
    
    return True

if __name__ == "__main__":
    test_email_config()
