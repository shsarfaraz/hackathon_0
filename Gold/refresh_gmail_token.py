#!/usr/bin/env python3
"""
Gmail Token Refresh
Refreshes expired Gmail token automatically
"""

import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def refresh_token():
    print("=" * 70)
    print("GMAIL TOKEN REFRESH")
    print("=" * 70)
    print()
    
    token_path = Path('./gmail_token.json')
    credentials_path = Path('./gmail_credentials.json')
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    # Check if token exists
    if not token_path.exists():
        print("[ERROR] gmail_token.json not found!")
        print()
        print("Please run setup_gmail.py first to create initial token.")
        print()
        return False
    
    print("[INFO] Loading existing token...")
    
    try:
        # Load token
        with open(token_path, 'r') as f:
            token_data = json.load(f)
        
        creds = Credentials(
            token=token_data.get('token'),
            refresh_token=token_data.get('refresh_token'),
            token_uri=token_data.get('token_uri', 'https://oauth2.googleapis.com/token'),
            client_id=token_data.get('client_id'),
            client_secret=token_data.get('client_secret'),
            scopes=SCOPES
        )
        
        print(f"[INFO] Token loaded. Valid: {creds.valid}, Expired: {creds.expired}")
        print()
        
        # Check if refresh token exists
        if not creds.refresh_token:
            print("[ERROR] No refresh token available!")
            print()
            print("The token was created without a refresh token.")
            print("You need to re-authenticate using setup_gmail.py")
            print()
            return False
        
        # Try to refresh
        if creds.expired or not creds.valid:
            print("[INFO] Token is expired. Attempting to refresh...")
            print()
            
            try:
                creds.refresh(Request())
                print("[OK] Token refreshed successfully!")
                print()
                
                # Save new token
                print("[INFO] Saving new token...")
                with open(token_path, 'w') as f:
                    json.dump({
                        'token': creds.token,
                        'refresh_token': creds.refresh_token,
                        'token_uri': creds.token_uri,
                        'client_id': creds.client_id,
                        'client_secret': creds.client_secret,
                        'scopes': creds.scopes
                    }, f, indent=2)
                
                print("[OK] New token saved!")
                print()
                print("=" * 70)
                print("TOKEN REFRESH COMPLETE!")
                print("=" * 70)
                print()
                print("You can now use Gmail watcher.")
                print()
                return True
                
            except Exception as e:
                print(f"[ERROR] Token refresh failed: {str(e)}")
                print()
                print("Reasons for failure:")
                print("  1. Token was revoked by user")
                print("  2. Token expired too long ago (6+ months)")
                print("  3. App was deleted from Google account")
                print()
                print("Solution: Run setup_gmail.py to re-authenticate")
                print()
                return False
        else:
            print("[OK] Token is still valid! No refresh needed.")
            print()
            return True
            
    except Exception as e:
        print(f"[ERROR] Failed to load token: {str(e)}")
        print()
        return False

if __name__ == "__main__":
    success = refresh_token()
    if not success:
        print("Next step: Run 'py setup_gmail.py' to re-authenticate")
