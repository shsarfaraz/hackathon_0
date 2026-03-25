"""
WhatsApp Watcher for AI Employee
Monitors WhatsApp Web for new messages using Playwright automation
"""

import time
import logging
import os
import re
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher
from playwright.sync_api import sync_playwright
import json


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for new messages and creates action files
    """

    def __init__(self, vault_path: str, session_path: str, check_interval: int = 120):
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'problem', 'question', 'need', 'now']

        # Create session directory if it doesn't exist
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Track processed messages to avoid duplicates
        self.processed_file = self.session_path / 'processed_messages.json'
        self.processed_messages = set()
        self._load_processed_messages()
        
        # Keep browser context persistent
        self.browser = None
        self.page = None
    
    def _load_processed_messages(self):
        """Load already processed message IDs"""
        if self.processed_file.exists():
            try:
                with open(self.processed_file, 'r') as f:
                    self.processed_messages = set(json.load(f))
                self.logger.info(f"Loaded {len(self.processed_messages)} processed message IDs")
            except:
                self.processed_messages = set()
        else:
            self.processed_messages = set()
    
    def _save_processed_messages(self):
        """Save processed message IDs to file"""
        try:
            # Keep only last 500 IDs to prevent file from growing too large
            ids_list = list(self.processed_messages)[-500:]
            with open(self.processed_file, 'w') as f:
                json.dump(ids_list, f)
        except Exception as e:
            self.logger.error(f"Error saving processed IDs: {str(e)}")
    
    def _is_message_processed(self, message_hash: str) -> bool:
        """Check if message was already processed"""
        return message_hash in self.processed_messages
    
    def _mark_message_processed(self, message_hash: str):
        """Mark message as processed and save immediately"""
        self.processed_messages.add(message_hash)
        self._save_processed_messages()  # Save immediately!
        self.logger.info(f"Message hash saved: {message_hash[:50]}...")

    def check_for_updates(self) -> list:
        """
        Check WhatsApp Web for new messages
        """
        messages = []

        try:
            # First, try to check if WhatsApp Web is accessible
            import requests
            try:
                response = requests.get('https://web.whatsapp.com', timeout=10)
                if response.status_code != 200:
                    self.logger.warning("WhatsApp Web is not accessible. Please check your internet connection.")
                    return []
            except Exception as net_err:
                self.logger.warning(f"Could not reach WhatsApp Web: {str(net_err)}")
                return []

            with sync_playwright() as p:
                # Try using system Chrome first, then fall back to Chromium
                browser = None
                launch_error_msg = ""
                
                # Try different Chrome/Chromium paths
                chrome_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe",
                    r"C:\Users\Moon\AppData\Local\Google\Chrome\Application\chrome.exe",
                ]
                
                # Add Playwright Chromium path if it exists
                pw_chrome = r"C:\Users\Moon\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"
                if Path(pw_chrome).exists():
                    chrome_paths.insert(0, pw_chrome)
                
                for chrome_path in chrome_paths:
                    # Expand environment variables
                    chrome_path = os.path.expandvars(chrome_path)
                    
                    if not Path(chrome_path).exists():
                        continue
                        
                    try:
                        self.logger.info(f"Trying Chrome at: {chrome_path}")
                        browser = p.chromium.launch_persistent_context(
                            str(self.session_path),
                            headless=False,  # Visible browser
                            viewport={'width': 1280, 'height': 800},
                            executable_path=chrome_path,
                            args=[
                                '--no-sandbox',
                                '--disable-setuid-sandbox',
                                '--disable-dev-shm-usage',
                                '--disable-gpu',
                            ],
                            ignore_https_errors=True,
                        )
                        self.logger.info(f"Successfully launched Chrome from: {chrome_path}")
                        break
                    except Exception as e:
                        launch_error_msg = f"Tried {chrome_path}: {str(e)}"
                        self.logger.debug(f"Failed with {chrome_path}: {str(e)}")
                        continue
                
                if not browser:
                    # Last resort: try launching without specifying path
                    try:
                        self.logger.info("Trying default browser launch...")
                        browser = p.chromium.launch_persistent_context(
                            str(self.session_path),
                            headless=False,
                            viewport={'width': 1280, 'height': 800},
                            args=[
                                '--no-sandbox',
                                '--disable-setuid-sandbox',
                                '--disable-dev-shm-usage',
                            ],
                            ignore_https_errors=True,
                        )
                    except Exception as e:
                        launch_error_msg = f"Default launch also failed: {str(e)}"
                
                if not browser:
                    self.logger.error(f"Could not launch any browser: {launch_error_msg}")
                    self.logger.info("Please ensure Google Chrome is installed")
                    return []

                try:
                    # Get or create WhatsApp Web page
                    page = None
                    for p_page in browser.pages:
                        if 'web.whatsapp.com' in p_page.url:
                            page = p_page
                            break

                    if not page:
                        page = browser.new_page()
                        page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=60000)

                    # Wait for WhatsApp to load
                    self.logger.info("Waiting for WhatsApp Web to load...")
                    page.wait_for_timeout(30000)  # 30 seconds for login and chat list to load

                    # Check if logged in by looking for main chat list
                    is_logged_in = False
                    try:
                        # Multiple ways to detect login - try all of them
                        chat_list = page.locator('[data-testid="chat-list"]').count()
                        pane_side = page.locator('#pane-side').count()
                        main_panel = page.locator('#main').count()

                        self.logger.debug(f"Chat list count: {chat_list}")
                        self.logger.debug(f"Pane side count: {pane_side}")
                        self.logger.debug(f"Main panel count: {main_panel}")

                        # If any of these exist, we're logged in
                        if chat_list > 0 or pane_side > 0:
                            is_logged_in = True
                            self.logger.info("WhatsApp Web is logged in")
                        else:
                            # Try alternative: check URL - if it's web.whatsapp.com without hash, might be loaded
                            current_url = page.url
                            self.logger.info(f"Current URL: {current_url}")
                            
                            # Try waiting a bit more and re-check
                            self.logger.info("Waiting additional 15 seconds and re-checking...")
                            page.wait_for_timeout(15000)
                            
                            # Re-check
                            if page.locator('[data-testid="chat-list"]').count() > 0:
                                is_logged_in = True
                                self.logger.info("WhatsApp Web is logged in (detected after delay)")
                            elif page.locator('#pane-side').count() > 0:
                                is_logged_in = True
                                self.logger.info("WhatsApp Web is logged in (pane-side detected)")
                    except Exception as detect_error:
                        self.logger.warning(f"Detection error: {str(detect_error)}")

                    if not is_logged_in:
                        self.logger.error("WhatsApp Web not logged in. Please log in manually first.")
                        self.logger.info("Run: python whatsapp_login.py")
                        browser.close()
                        return []
                    
                    # If logged in, keep browser open briefly to ensure session is saved
                    self.logger.info("WhatsApp is logged in. Saving session...")
                    page.wait_for_timeout(10000)  # 10 seconds for session save

                    # Additional delay to ensure UI is fully loaded before reading chats
                    page.wait_for_timeout(10000)  # 10 seconds for chat list to fully load

                    # Find messages from ALL recent chats (not just unread)
                    self.logger.info("Looking for messages in recent chats...")
                    try:
                        # Get all chat rows
                        chat_elements = page.locator('div[role="row"]').all()
                        self.logger.info(f"Found {len(chat_elements)} chat elements")
                        
                        # Check ALL chats (not just unread) for recent keyword messages
                        for chat_elem in chat_elements[:15]:  # Check first 15 chats
                            try:
                                # Get chat name
                                chat_name = "Unknown"
                                try:
                                    title_elem = chat_elem.locator('[title]').first
                                    if title_elem.count() > 0:
                                        chat_name = title_elem.get_attribute('title')
                                    else:
                                        chat_name = chat_elem.inner_text()[:50]
                                except:
                                    pass

                                self.logger.info(f"Checking chat: {chat_name}")

                                # Click to open chat
                                try:
                                    chat_elem.click()
                                    page.wait_for_timeout(3000)  # Wait for messages to load
                                except Exception as click_err:
                                    self.logger.warning(f"Could not click chat: {click_err}")
                                    continue

                                # Get recent messages
                                message_elements = []
                                message_selectors = [
                                    '[data-testid="msg"]',
                                    'div.message-out, div.message-in',
                                    '.copyable-text',
                                    '[data-icon="msg"]'
                                ]

                                for selector in message_selectors:
                                    try:
                                        elements = page.query_selector_all(selector)
                                        if elements:
                                            message_elements = elements
                                            self.logger.info(f"Found {len(elements)} messages with selector: {selector}")
                                            break
                                    except:
                                        continue

                                # Check last 10 messages for keywords
                                for msg_elem in message_elements[-10:]:
                                    try:
                                        message_text = msg_elem.inner_text().strip()
                                        if not message_text:
                                            continue
                                        
                                        message_lower = message_text.lower()

                                        # Check if message contains keywords
                                        matched_keywords = [kw for kw in self.keywords if kw in message_lower]
                                        
                                        if matched_keywords:
                                            # Create unique hash for this message (without timestamp)
                                            # Remove timestamp patterns from message for clean hash
                                            clean_message = message_text
                                            
                                            # Remove common timestamp patterns (e.g., "12:09 pm", "11:18 am")
                                            clean_message = re.sub(r'\d{1,2}:\d{2}\s*[ap]m', '', clean_message, flags=re.IGNORECASE)
                                            
                                            # Remove extra whitespace and normalize
                                            clean_message = ' '.join(clean_message.split())
                                            
                                            # Take only first 150 chars
                                            clean_message = clean_message[:150]
                                            
                                            message_hash = f"{chat_name}:{clean_message}"
                                            
                                            self.logger.info(f"Checking if message processed: {message_hash[:60]}...")
                                            
                                            # Skip if already processed
                                            if self._is_message_processed(message_hash):
                                                self.logger.info(f"✓ Message already processed, SKIPPING")
                                                continue
                                            
                                            self.logger.info(f"NEW MESSAGE - Processing...")
                                            self.logger.info(f"KEYWORD MATCH! Keywords: {matched_keywords}")
                                            self.logger.info(f"Message: {message_text[:80]}")
                                            
                                            messages.append({
                                                'chat_name': chat_name,
                                                'message_text': message_text,
                                                'timestamp': datetime.now().isoformat(),
                                                'keywords': matched_keywords
                                            })
                                            
                                            # Mark as processed
                                            self.logger.info(f"Marking message as processed...")
                                            self._mark_message_processed(message_hash)
                                            self.logger.info(f"✓ Message marked as processed!")
                                    except Exception as msg_err:
                                        self.logger.debug(f"Error reading message: {msg_err}")
                                        continue

                            except Exception as chat_err:
                                self.logger.debug(f"Error processing chat: {chat_err}")
                                continue

                    except Exception as read_error:
                        self.logger.warning(f"Error reading chats: {str(read_error)}")

                except Exception as page_error:
                    self.logger.error(f"Page error: {str(page_error)}")
                finally:
                    try:
                        browser.close()
                    except:
                        pass  # Browser might already be closed

        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {str(e)}")
            import traceback
            self.logger.error(traceback.format_exc())

        self.logger.info(f"Found {len(messages)} new WhatsApp messages with keywords")
        return messages

    def create_action_file(self, message_data) -> Path:
        """
        Create an action file for a WhatsApp message in Pending_Approval folder
        """
        content = f"""---
type: whatsapp_message
from: {message_data['chat_name']}
received: {message_data['timestamp']}
priority: high
status: pending
keywords_matched: {', '.join(message_data['keywords'])}
---

# WhatsApp Message

## From
{message_data['chat_name']}

## Message
{message_data['message_text']}

## Received
{message_data['timestamp']}

## Actions
- [ ] Review and respond
- [ ] Mark as done
"""
        
        # Create in Pending_Approval folder (not Needs_Action)
        pending_approval = self.vault_path / 'Pending_Approval'
        pending_approval.mkdir(exist_ok=True)
        
        sender_clean = "".join(c for c in str(message_data['chat_name']) if c.isalnum() or c in ' -_').rstrip()[:30]
        filename = f'WHATSAPP_{sender_clean}_{int(datetime.now().timestamp())}.md'
        filepath = pending_approval / filename
        filepath.write_text(content, encoding='utf-8')
        
        self.logger.info(f"Created: {filename} in Pending_Approval")
        return filepath


def main():
    """
    Main function to run the WhatsApp watcher
    """
    import sys

    if len(sys.argv) != 3:
        print("Usage: python whatsapp_watcher.py <vault_path> <session_path>")
        print("Example: python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session")
        return

    vault_path = sys.argv[1]
    session_path = sys.argv[2]

    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return

    try:
        watcher = WhatsAppWatcher(vault_path, session_path)
        watcher.run()
    except Exception as e:
        print(f"Error initializing WhatsApp watcher: {str(e)}")


if __name__ == "__main__":
    main()
