"""
Quick Gmail OAuth Setup
Run this script to authenticate Gmail
"""

from google_auth_oauthlib.flow import InstalledAppFlow
from pathlib import Path

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose'
]

print("=" * 60)
print("GMAIL OAUTH SETUP")
print("=" * 60)
print()

# Check if credentials file exists
creds_file = Path('gmail_credentials.json')
if not creds_file.exists():
    print("ERROR: gmail_credentials.json not found!")
    print("Please download it from Google Cloud Console:")
    print("https://console.cloud.google.com/apis/credentials")
    exit(1)

print("[OK] Found gmail_credentials.json")
print()
print("Opening browser for authentication...")
print("Please login with your Gmail account and allow permissions.")
print()

try:
    # Start OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file(
        str(creds_file), 
        SCOPES
    )
    
    # Run local server on different port (8080 is used by dashboard)
    creds = flow.run_local_server(port=8081, open_browser=True)
    
    # Save credentials
    token_file = Path('gmail_token.json')
    with open(token_file, 'w', encoding='utf-8') as f:
        f.write(creds.to_json())
    
    print()
    print("=" * 60)
    print("SUCCESS!")
    print("=" * 60)
    print(f"[OK] Credentials saved to: {token_file.absolute()}")
    print()
    print("NEXT STEPS:")
    print("  1. Restart orchestrator:")
    print("     python orchestrator.py ./AI_Employee_Vault --continuous --interval 30")
    print()
    print("  2. Open web dashboard:")
    print("     http://localhost:8080")
    print()
    print("  3. Approve emails - they will now be sent!")
    print("=" * 60)
    
except Exception as e:
    print()
    print("=" * 60)
    print("ERROR!")
    print("=" * 60)
    print(f"Error: {e}")
    print()
    print("Troubleshooting:")
    print("  1. Make sure gmail_credentials.json is valid")
    print("  2. Check your internet connection")
    print("  3. Try running as Administrator")
    print("=" * 60)
