#!/usr/bin/env python3
"""
WhatsApp Debug - Test message reading
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time

def debug_whatsapp():
    session_path = Path('./whatsapp_session')
    
    print("=" * 60)
    print("WhatsApp Debug - Testing Message Reading")
    print("=" * 60)
    print()
    
    with sync_playwright() as p:
        chrome_path = r"C:\Users\Moon\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"
        
        print("Launching Chrome...")
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            viewport={'width': 1280, 'height': 800},
            executable_path=chrome_path,
            args=['--no-sandbox', '--disable-setuid-sandbox'],
        )
        
        page = browser.new_page()
        page.goto('https://web.whatsapp.com')
        
        print("Waiting 15 seconds for WhatsApp to load...")
        time.sleep(15)
        
        # Check login
        chat_list = page.locator('[data-testid="chat-list"]').count()
        pane_side = page.locator('#pane-side').count()
        
        print()
        print(f"Chat list count: {chat_list}")
        print(f"Pane side count: {pane_side}")
        
        if chat_list == 0 and pane_side == 0:
            print()
            print("ERROR: WhatsApp not logged in!")
            print("Please scan QR code if shown")
            time.sleep(30)
        
        # Get all chat rows
        print()
        print("Finding chat rows...")
        chat_rows = page.locator('div[role="row"]').all()
        print(f"Total chat rows: {len(chat_rows)}")
        
        # Check each row for unread
        print()
        print("Checking for unread chats...")
        for i, chat in enumerate(chat_rows[:10]):
            try:
                chat_text = chat.inner_text()[:80]
                
                # Check unread
                is_unread = False
                try:
                    if chat.locator('[data-testid="unread"]').count() > 0:
                        is_unread = True
                except:
                    pass
                
                status = "[UNREAD]" if is_unread else "[READ]"
                print(f"{i+1}. {status} {chat_text}")
            except Exception as e:
                print(f"{i+1}. [ERROR] {e}")
        
        print()
        print("Testing message extraction...")
        
        # Click first chat
        if len(chat_rows) > 0:
            print("Clicking first chat...")
            try:
                chat_rows[0].click()
                time.sleep(3)
                
                # Try to get messages
                print("Looking for messages...")
                
                # Method 1
                msgs = page.locator('[data-testid="msg"]').all()
                print(f"Method 1 (data-testid=msg): {len(msgs)} messages")
                
                # Method 2
                msgs2 = page.locator('div.message-in, div.message-out').all()
                print(f"Method 2 (message-in/out): {len(msgs2)} messages")
                
                # Method 3
                msgs3 = page.locator('.copyable-text').all()
                print(f"Method 3 (copyable-text): {len(msgs3)} messages")
                
                # Show sample
                if len(msgs) > 0:
                    print()
                    print("Sample message:")
                    try:
                        print(msgs[-1].inner_text()[:200])
                    except:
                        print("[Could not read message]")
                
            except Exception as e:
                print(f"Error clicking chat: {e}")
        
        print()
        print("Browser open. Check WhatsApp Web manually.")
        print("Press ENTER to close...")
        input()
        
        browser.close()

if __name__ == "__main__":
    debug_whatsapp()
