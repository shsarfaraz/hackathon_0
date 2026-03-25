#!/usr/bin/env python3
"""
Gmail OAuth Setup
Re-authenticate with Gmail to get new token
"""

import os
import json
from pathlib import Path

def setup_gmail():
    print("=" * 70)
    print("GMAIL OAUTH SETUP")
    print("=" * 70)
    print()
    
    credentials_path = Path('./gmail_credentials.json')
    token_path = Path('./gmail_token.json')
    
    # Check if credentials exist
    if not credentials_path.exists():
        print("[ERROR] gmail_credentials.json not found!")
        print()
        print("Please download credentials from Google Cloud Console:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Enable Gmail API")
        print("3. Create OAuth 2.0 credentials")
        print("4. Download credentials.json")
        print("5. Rename to: gmail_credentials.json")
        print()
        return False
    
    print("[OK] Found gmail_credentials.json")
    print()
    
    # Try to authenticate
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        
        # If modifying scopes, delete the token.json file.
        # Need both readonly (to read emails) and send/compose (to send replies)
        SCOPES = [
            'https://www.googleapis.com/auth/gmail.readonly',
            'https://www.googleapis.com/auth/gmail.send',
            'https://www.googleapis.com/auth/gmail.compose'
        ]
        
        creds = None
        
        # Try to load existing token
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        # If there are no (valid) available credentials, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("[INFO] Refreshing expired token...")
                try:
                    creds.refresh(Request())
                    print("[OK] Token refreshed successfully!")
                except Exception as e:
                    print(f"[WARN] Token refresh failed: {str(e)}")
                    creds = None
            
            if not creds:
                print("[INFO] Starting OAuth flow...")
                print()
                print("Opening browser for authentication...")
                print()
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)
                
                print("[OK] Authentication successful!")
        
        # Save the credentials for the next run
        print("[INFO] Saving new token...")
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
        
        print("[OK] Token saved to gmail_token.json")
        print()
        print("=" * 70)
        print("GMAIL SETUP COMPLETE!")
        print("=" * 70)
        print()
        print("You can now use Gmail watcher:")
        print("  py approve_emails.py")
        print()
        return True
        
    except Exception as e:
        print(f"[ERROR] Setup failed: {str(e)}")
        print()
        print("Troubleshooting:")
        print("1. Make sure Gmail API is enabled in Google Cloud Console")
        print("2. Check that OAuth consent screen is configured")
        print("3. Ensure credentials are for 'Desktop app' type")
        print()
        return False

if __name__ == "__main__":
    setup_gmail()
