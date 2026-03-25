"""
Gmail Watcher for AI Employee
Monitors Gmail for new important emails and creates action files
"""

import time
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import json


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail for new important emails and creates action files
    """

    def __init__(self, vault_path: str, credentials_path: str, check_interval: int = 120):
        super().__init__(vault_path, check_interval)
        self.credentials_path = Path(credentials_path)
        self.token_path = Path('./gmail_token.json')
        self.processed_ids = set()
        self.processed_ids_file = Path('./gmail_processed_ids.json')
        self.load_processed_ids()

        # Load credentials - try token file first (from OAuth flow)
        creds = None
        if self.token_path.exists():
            # Load from token file (OAuth token)
            with open(self.token_path, 'r') as f:
                token_data = json.load(f)
                # Handle both old and new token formats
                if 'token' in token_data:
                    # New format from setup_gmail.py
                    creds = Credentials(
                        token=token_data['token'],
                        refresh_token=token_data.get('refresh_token'),
                        token_uri=token_data.get('token_uri', 'https://oauth2.googleapis.com/token'),
                        client_id=token_data.get('client_id'),
                        client_secret=token_data.get('client_secret'),
                        scopes=token_data.get('scopes', [])
                    )
                else:
                    # Old format - try loading directly
                    creds = Credentials.from_authorized_user_file(str(self.token_path))
        elif self.credentials_path.exists():
            # Fallback to credentials file
            creds = Credentials.from_authorized_user_file(str(self.credentials_path))
        
        if creds:
            self.creds = creds
            self.service = build('gmail', 'v1', credentials=self.creds)
        else:
            self.logger.error(f"No valid credentials found. Please run setup_gmail.py first.")
            raise FileNotFoundError(f"No valid credentials found. Please run setup_gmail.py first.")

    def load_processed_ids(self):
        """Load processed email IDs from file"""
        if self.processed_ids_file.exists():
            try:
                with open(self.processed_ids_file, 'r') as f:
                    self.processed_ids = set(json.load(f))
                self.logger.info(f"Loaded {len(self.processed_ids)} processed email IDs from file")
            except Exception as e:
                self.logger.error(f"Error loading processed IDs: {str(e)}")
                self.processed_ids = set()
        else:
            self.processed_ids = set()

    def save_processed_ids(self):
        """Save processed email IDs to file"""
        try:
            with open(self.processed_ids_file, 'w') as f:
                json.dump(list(self.processed_ids), f)
            self.logger.debug(f"Saved {len(self.processed_ids)} processed email IDs")
        except Exception as e:
            self.logger.error(f"Error saving processed IDs: {str(e)}")

    def check_for_updates(self) -> list:
        """
        Check Gmail for new unread emails
        """
        try:
            # Query for unread emails only (no date filter - get ALL unread emails)
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread'
            ).execute()

            messages = results.get('messages', [])
            new_messages = []

            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Get full message details
                    full_msg = self.service.users().messages().get(
                        userId='me',
                        id=msg['id']
                    ).execute()

                    new_messages.append({
                        'id': msg['id'],
                        'full_message': full_msg
                    })
                    self.processed_ids.add(msg['id'])

            # Save processed IDs to file after checking
            if new_messages:
                self.save_processed_ids()

            self.logger.info(f"Found {len(new_messages)} new unread emails")
            return new_messages

        except Exception as e:
            self.logger.error(f"Error checking Gmail: {str(e)}")
            return []

    def create_action_file(self, email_data) -> Path:
        """
        Create an action file for a new email in Pending_Approval folder
        """
        message = email_data['full_message']

        # Extract headers
        headers = {h['name']: h['value'] for h in message['payload']['headers']}

        # Extract email body
        body = self._extract_body(message)

        # Create filename based on email ID and subject
        subject_clean = "".join(c for c in headers.get('Subject', 'email') if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if len(subject_clean) > 50:
            subject_clean = subject_clean[:50]

        # Create in Pending_Approval folder (not Needs_Action)
        pending_approval = self.vault_path / 'Pending_Approval'
        pending_approval.mkdir(exist_ok=True)
        
        filepath = pending_approval / f'EMAIL_{email_data["id"]}_{subject_clean.replace(" ", "_")}.md'

        # Create markdown content - use YAML safe quoting for special characters
        import yaml
        from_val = headers.get('From', 'Unknown').replace('\n', ' ').replace('\r', '')
        to_val = headers.get('To', 'Unknown').replace('\n', ' ').replace('\r', '')
        subject_val = headers.get('Subject', 'No Subject').replace('\n', ' ').replace('\r', '')

        # Use yaml.safe_dump to properly quote values with special chars
        # But we need to add the field names manually
        from_quoted = yaml.safe_dump(from_val, default_style='"').strip()
        to_quoted = yaml.safe_dump(to_val, default_style='"').strip()
        subject_quoted = yaml.safe_dump(subject_val, default_style='"').strip()

        content = f"""---
type: email
from: {from_quoted}
to: {to_quoted}
subject: {subject_quoted}
received: {datetime.now().isoformat()}
priority: high
status: pending
gmail_id: {email_data['id']}
---

# New Important Email

## Sender
{headers.get('From', 'Unknown')}

## Subject
{headers.get('Subject', 'No Subject')}

## Date
{headers.get('Date', 'Unknown')}

## Email Content
{body}

## Suggested Actions
- [ ] Review content and determine priority
- [ ] Draft appropriate response
- [ ] Check Company Handbook for response guidelines
- [ ] Send response or escalate as needed

## Classification
- [ ] Urgent - requires immediate attention
- [ ] Business inquiry - potential opportunity
- [ ] Payment related - review and approve if needed
- [ ] General correspondence - routine response
"""
        
        # Write file with UTF-8 encoding
        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f"Created action file for email: {filepath.name}")
        return filepath

    def _extract_body(self, message):
        """
        Extract the body content from a Gmail message
        """
        body = ""
        if 'parts' in message['payload']:
            # Multi-part message
            for part in message['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    import base64
                    body_data = part['body']['data']
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                    break
        else:
            # Single part message
            if 'body' in message['payload'] and 'data' in message['payload']['body']:
                import base64
                body_data = message['payload']['body']['data']
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')
        
        return body[:1000]  # Limit to first 1000 chars to prevent huge files


def main():
    """
    Main function to run the Gmail watcher
    """
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python gmail_watcher.py <vault_path> <credentials_path>")
        print("Example: python gmail_watcher.py ./AI_Employee_Vault ./gmail_credentials.json")
        return

    vault_path = sys.argv[1]
    credentials_path = sys.argv[2]

    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return

    if not Path(credentials_path).exists():
        print(f"Error: Credentials file {credentials_path} does not exist")
        return

    try:
        watcher = GmailWatcher(vault_path, credentials_path)
        watcher.run()
    except Exception as e:
        print(f"Error initializing Gmail watcher: {str(e)}")


if __name__ == "__main__":
    main()