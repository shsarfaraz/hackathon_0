import os
from google_auth_oauthlib.flow import InstalledAppFlow
import json

# Updated SCOPES to include Gmail send permissions
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose'
]

# Make sure the credentials file exists
if not os.path.exists('gmail_credentials.json'):
    print('Error: gmail_credentials.json not found')
    print('Please download it from Google Cloud Console')
else:
    print('Starting OAuth flow for Gmail...')
    print(f'Required permissions: {SCOPES}')
    print('')
    print('NOTE: If wrong account opens, close the browser and select the correct account')
    print('Target email: shsarfaraz585@gmail.com')
    print('')

    flow = InstalledAppFlow.from_client_secrets_file(
        'gmail_credentials.json', SCOPES)
    # Force account selection by not using default browser
    creds = flow.run_local_server(port=0, open_browser=False)

    # Save the credentials for the next run
    with open('gmail_token.json', 'w', encoding='utf-8') as token:
        token.write(creds.to_json())

    print('')
    print('✅ Credentials saved to gmail_token.json')
    print('✅ Now you can run the gmail watcher and send emails!')
    print('')
    print('Next steps:')
    print('  1. Run: python orchestrator.py ./AI_Employee_Vault --continuous --interval 30')
    print('  2. Or run: python gmail_watcher.py ./AI_Employee_Vault gmail_credentials.json')