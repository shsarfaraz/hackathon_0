"""
WhatsApp Integration using Twilio API (Official WhatsApp Business API)
This is a more reliable approach than WhatsApp Web automation

Setup:
1. Create account at https://www.twilio.com/
2. Get your Account SID and Auth Token from Twilio Console
3. Get your Twilio WhatsApp number
4. Add to .env file:
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
"""

import os
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    Client = None


class WhatsAppTwilioWatcher(BaseWatcher):
    """
    Watches WhatsApp for new messages using Twilio API
    This is the official and reliable way to integrate WhatsApp
    """

    def __init__(self, vault_path: str, check_interval: int = 30):
        super().__init__(vault_path, check_interval)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'problem', 'question', 'need', 'now']
        
        # Twilio configuration
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_number = os.getenv('TWILIO_WHATSAPP_NUMBER')
        
        # Initialize client
        self.client = None
        if TWILIO_AVAILABLE:
            if self.account_sid and self.auth_token and self.twilio_number:
                try:
                    self.client = Client(self.account_sid, self.auth_token)
                    self.logger.info("Twilio client initialized successfully")
                except Exception as e:
                    self.logger.error(f"Failed to initialize Twilio client: {str(e)}")
            else:
                self.logger.warning("Twilio credentials not found in .env file")
                self.logger.info("Please add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_WHATSAPP_NUMBER to .env")
        else:
            self.logger.warning("Twilio library not installed. Run: pip install twilio")

        # Track processed messages to avoid duplicates
        self.processed_messages = set()
        self.processed_file = Path('./whatsapp_processed_ids.json')
        self._load_processed_ids()

    def _load_processed_ids(self):
        """Load already processed message IDs"""
        import json
        if self.processed_file.exists():
            try:
                with open(self.processed_file, 'r') as f:
                    self.processed_messages = set(json.load(f))
                self.logger.info(f"Loaded {len(self.processed_messages)} processed message IDs")
            except:
                self.processed_messages = set()
        else:
            self.processed_messages = set()

    def _save_processed_ids(self):
        """Save processed message IDs to file"""
        import json
        try:
            # Keep only last 1000 IDs to prevent file from growing too large
            ids_list = list(self.processed_messages)[-1000:]
            with open(self.processed_file, 'w') as f:
                json.dump(ids_list, f)
        except Exception as e:
            self.logger.error(f"Error saving processed IDs: {str(e)}")

    def check_for_updates(self) -> list:
        """
        Check Twilio for new WhatsApp messages
        """
        messages = []
        
        if not self.client:
            self.logger.warning("Twilio client not initialized. Skipping WhatsApp check.")
            return []

        try:
            # Get recent messages from Twilio
            # Note: Twilio WhatsApp API works differently - you need to set up webhooks
            # This is a simplified version that checks for inbound messages
            
            from twilio.base.exceptions import TwilioRestException
            
            # Fetch recent messages (last 50)
            try:
                whatsapp_messages = self.client.messages.list(
                    to=self.twilio_number,
                    direction='inbound',
                    limit=50
                )
            except TwilioRestException as e:
                self.logger.error(f"Twilio API error: {str(e)}")
                return []

            for msg in whatsapp_messages:
                # Skip already processed messages
                if msg.sid in self.processed_messages:
                    continue

                # Mark as processed
                self.processed_messages.add(msg.sid)
                
                # Get message details
                from_number = msg.from_
                body = msg.body
                
                if not body:
                    continue

                # Check for keywords
                body_lower = body.lower()
                if any(keyword in body_lower for keyword in self.keywords):
                    messages.append({
                        'from': from_number.replace('whatsapp:', ''),
                        'message': body,
                        'timestamp': msg.date_sent.isoformat() if msg.date_sent else datetime.now().isoformat(),
                        'sid': msg.sid
                    })
                    self.logger.info(f"Found keyword match from {from_number}: {body[:50]}...")

            # Save processed IDs
            if messages:
                self._save_processed_ids()

        except Exception as e:
            self.logger.error(f"Error checking Twilio WhatsApp: {str(e)}")
            import traceback
            self.logger.debug(traceback.format_exc())

        self.logger.info(f"Found {len(messages)} new WhatsApp messages with keywords")
        return messages

    def send_message(self, to_number: str, message: str) -> bool:
        """
        Send a WhatsApp message via Twilio
        """
        if not self.client:
            self.logger.error("Twilio client not initialized")
            return False

        try:
            message = self.client.messages.create(
                body=message,
                from_=self.twilio_number,
                to=f'whatsapp:+{to_number}'
            )
            self.logger.info(f"Message sent successfully: {message.sid}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to send message: {str(e)}")
            return False

    def create_action_file(self, message_data) -> Path:
        """
        Create an action file for a new WhatsApp message
        """
        content = f"""---
type: whatsapp_message
from: {message_data['from']}
received: {message_data['timestamp']}
priority: high
status: pending
twilio_sid: {message_data.get('sid', 'N/A')}
keywords_matched: {', '.join([kw for kw in self.keywords if kw in message_data['message'].lower()])}
---

# New WhatsApp Message

## Sender
{message_data['from']}

## Message Content
{message_data['message']}

## Timestamp
{message_data['timestamp']}

## Suggested Actions
- [ ] Review message content
- [ ] Determine urgency level
- [ ] Check Company Handbook for response guidelines
- [ ] Draft appropriate response
- [ ] Send response via WhatsApp or escalate as needed

## Classification
- [ ] Urgent request - requires immediate attention
- [ ] Payment inquiry - review and respond appropriately
- [ ] Customer service issue - address promptly
- [ ] General inquiry - routine response

## Response (Optional)
Use the send_message() method to reply via Twilio API
"""

        # Create filename
        sender_clean = "".join(c for c in str(message_data['from']) if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if len(sender_clean) > 30:
            sender_clean = sender_clean[:30]

        filepath = self.needs_action / f'WHATSAPP_{sender_clean.replace(" ", "_")}_{int(datetime.now().timestamp())}.md'
        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f"Created action file for WhatsApp message: {filepath.name}")
        return filepath


def main():
    """
    Main function to run the WhatsApp watcher
    """
    import sys

    if len(sys.argv) != 2:
        print("Usage: python whatsapp_twilio.py <vault_path>")
        print("Example: python whatsapp_twilio.py ./AI_Employee_Vault")
        print()
        print("Note: This requires Twilio credentials in .env file:")
        print("  TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx")
        print("  TWILIO_AUTH_TOKEN=your_auth_token")
        print("  TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886")
        return

    vault_path = sys.argv[1]

    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return

    try:
        watcher = WhatsAppTwilioWatcher(vault_path)
        watcher.run()
    except Exception as e:
        print(f"Error initializing WhatsApp watcher: {str(e)}")


if __name__ == "__main__":
    main()
