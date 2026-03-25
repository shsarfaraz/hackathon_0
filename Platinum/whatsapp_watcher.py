"""
WhatsApp Watcher for AI Employee - STABLE VERSION
Monitors WhatsApp Web for new messages
"""

import time
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher
from playwright.sync_api import sync_playwright
import json


class WhatsAppWatcher(BaseWatcher):
    def __init__(self, vault_path: str, session_path: str, check_interval: int = 120):
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'problem', 'question', 'need', 'now']
        self.session_path.mkdir(parents=True, exist_ok=True)

        # Save processed messages in VAULT folder (persists after browser close)
        self.vault_path = Path(vault_path)
        self.processed_file = self.vault_path / 'whatsapp_processed.json'
        self.processed_messages = set()
        self._load_processed_messages()

    def _load_processed_messages(self):
        if self.processed_file.exists():
            try:
                with open(self.processed_file, 'r', encoding='utf-8') as f:
                    self.processed_messages = set(json.load(f))
                self.logger.info(f"Loaded {len(self.processed_messages)} processed messages")
            except:
                self.processed_messages = set()

    def _save_processed_messages(self):
        try:
            with open(self.processed_file, 'w', encoding='utf-8') as f:
                json.dump(list(self.processed_messages)[-500:], f, indent=2)
        except Exception as e:
            self.logger.error(f"Save error: {str(e)}")

    def check_for_updates(self) -> list:
        messages = []
        
        try:
            with sync_playwright() as p:
                browser = None
                try:
                    browser = p.chromium.launch_persistent_context(
                        str(self.session_path),
                        headless=False,
                        viewport={'width': 1280, 'height': 800},
                        args=['--no-sandbox', '--disable-setuid-sandbox']
                    )
                    
                    page = browser.new_page()
                    
                    try:
                        page.goto('https://web.whatsapp.com/', timeout=60000, wait_until='domcontentloaded')
                        self.logger.info("WhatsApp Web loading...")
                        
                        # Wait for chats - increased timeout
                        page.wait_for_selector('div[role="row"]', timeout=40000)
                        self.logger.info("Chats loaded")
                        
                        # Extra wait for page to fully load
                        page.wait_for_timeout(5000)
                        
                        # Get all chats
                        chats = page.query_selector_all('div[role="row"]')
                        self.logger.info(f"Found {len(chats)} chats")
                        
                        # Check each chat
                        for i, chat in enumerate(chats[:10]):
                            try:
                                # Get chat name
                                chat_name = "Unknown"
                                try:
                                    title = chat.query_selector('[title]')
                                    if title:
                                        chat_name = title.get_attribute('title') or chat_name
                                except:
                                    pass
                                
                                # Click to open chat
                                try:
                                    chat.click()
                                    page.wait_for_timeout(5000)  # Increased from 2000
                                except Exception as e:
                                    self.logger.debug(f"Could not click chat {i}: {str(e)}")
                                    continue
                                
                                # Get messages
                                msg_elems = page.query_selector_all('div.message-out, div.message-in, .copyable-text')
                                
                                for msg_elem in msg_elems[-5:]:
                                    try:
                                        text = msg_elem.inner_text().strip()
                                        if not text or len(text) < 5:
                                            continue
                                        
                                        # Check keywords
                                        text_lower = text.lower()
                                        matched = [kw for kw in self.keywords if kw in text_lower]
                                        
                                        if matched:
                                            # Create hash
                                            msg_hash = f"{chat_name}:{text[:100]}"
                                            
                                            # Check if processed
                                            if msg_hash not in self.processed_messages:
                                                self.logger.info(f"NEW: {chat_name[:30]} - {text[:50]}...")
                                                messages.append({
                                                    'chat_name': chat_name,
                                                    'message_text': text,
                                                    'timestamp': datetime.now().isoformat(),
                                                    'keywords': matched
                                                })
                                                # Mark processed
                                                self.processed_messages.add(msg_hash)
                                                self._save_processed_messages()
                                            else:
                                                self.logger.debug(f"Already processed: {chat_name[:20]}")
                                    except Exception as msg_err:
                                        self.logger.debug(f"Message error: {str(msg_err)}")
                                        continue
                                        
                            except Exception as chat_err:
                                self.logger.debug(f"Chat error: {str(chat_err)}")
                                continue
                                
                    except Exception as page_err:
                        self.logger.error(f"Page error: {str(page_err)}")
                        
                except Exception as browser_err:
                    self.logger.error(f"Browser error: {str(browser_err)}")
                finally:
                    try:
                        if browser:
                            browser.close()
                    except:
                        pass
                        
        except Exception as e:
            self.logger.error(f"WhatsApp error: {str(e)}")
            import traceback
            self.logger.error(traceback.format_exc())
        
        self.logger.info(f"Found {len(messages)} new messages")
        return messages

    def create_action_file(self, item) -> Path:
        content = f"""---
type: whatsapp_message
from: {item['chat_name']}
received: {item['timestamp']}
priority: high
status: pending
keywords_matched: {', '.join(item['keywords'])}
---

# WhatsApp Message

## From
{item['chat_name']}

## Message
{item['message_text']}

## Actions
- [ ] Review and respond
"""

        name = "".join(c for c in item['chat_name'] if c.isalnum() or c in ' -_')[:30]
        # Create directly in Pending_Approval so dashboard shows them immediately
        pending_approval = self.vault_path / 'Pending_Approval'
        pending_approval.mkdir(exist_ok=True)
        filepath = pending_approval / f'WHATSAPP_{name}_{int(datetime.now().timestamp())}.md'
        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f"Created: {filepath.name}")
        return filepath


def main():
    import sys
    if len(sys.argv) != 3:
        print("Usage: python whatsapp_watcher.py <vault_path> <session_path>")
        return
    
    watcher = WhatsAppWatcher(sys.argv[1], sys.argv[2])
    watcher.run()


if __name__ == "__main__":
    main()
