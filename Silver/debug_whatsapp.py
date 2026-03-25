#!/usr/bin/env python3
"""
WhatsApp Debug Script
Check what's actually on WhatsApp Web
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time

def debug_whatsapp():
    session_path = Path('./whatsapp_session')
    
    print("=" * 60)
    print("WhatsApp Debug Tool")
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
        
        print("Waiting for WhatsApp to load...")
        time.sleep(10)
        
        # Check login status
        try:
            chat_list = page.locator('[data-testid="chat-list"]').count()
            pane_side = page.locator('#pane-side').count()
            main_panel = page.locator('#main').count()
            
            print()
            print("=== WhatsApp Web Status ===")
            print(f"Chat list count: {chat_list}")
            print(f"Pane side count: {pane_side}")
            print(f"Main panel count: {main_panel}")
            
            if chat_list > 0 or pane_side > 0:
                print()
                print("✓ WhatsApp is LOGGED IN")
                print()
                
                # Get all chat rows
                try:
                    chat_rows = page.locator('div[role="row"]').all()
                    print(f"Total chat rows found: {len(chat_rows)}")
                    print()
                    
                    # Check first 10 chats
                    for i, chat in enumerate(chat_rows[:10]):
                        try:
                            chat_text = chat.inner_text()[:100]
                            
                            # Check for unread indicator
                            has_unread = chat.locator('[data-testid="unread"]').count() > 0
                            
                            print(f"Chat {i+1}: {'[UNREAD]' if has_unread else '[READ]'} {chat_text}")
                        except Exception as e:
                            print(f"Chat {i+1}: [Error reading]")
                    
                except Exception as e:
                    print(f"Error reading chats: {e}")
            else:
                print()
                print("✗ WhatsApp is NOT LOGGED IN")
                print("  QR code may be showing")
                
                # Check for QR code
                qr_count = page.locator('canvas').count()
                qr_container = page.locator('[data-testid="qr-container"]').count()
                print(f"  QR canvas count: {qr_count}")
                print(f"  QR container count: {qr_container}")
                
        except Exception as e:
            print(f"Error: {e}")
        
        print()
        print("Browser is open. Check WhatsApp Web manually.")
        print("Press ENTER to close...")
        input()
        
        browser.close()

if __name__ == "__main__":
    debug_whatsapp()
