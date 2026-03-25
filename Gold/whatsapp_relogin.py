#!/usr/bin/env python3
"""
WhatsApp Login Helper
Opens WhatsApp Web visibly for login
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time

def login_whatsapp():
    session_path = Path('./whatsapp_session')
    session_path.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("WhatsApp Login - Visible Browser")
    print("=" * 60)
    print()
    print("Browser will open visibly for 2 minutes.")
    print("Scan the QR code with your phone:")
    print("  1. Open WhatsApp on phone")
    print("  2. Settings -> Linked Devices")
    print("  3. Tap 'Link a Device'")
    print("  4. Scan QR code")
    print()
    print("After login, close the browser manually.")
    print()
    input("Press ENTER to open browser...")
    print()
    
    with sync_playwright() as p:
        chrome_path = r"C:\Users\Moon\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"
        
        print("Launching visible browser...")
        browser = p.chromium.launch_persistent_context(
            str(session_path),
            headless=False,  # VISIBLE
            viewport={'width': 1280, 'height': 800},
            executable_path=chrome_path,
            args=['--no-sandbox', '--disable-setuid-sandbox'],
        )
        
        page = browser.new_page()
        page.goto('https://web.whatsapp.com')
        
        print()
        print("Waiting for login (max 2 minutes)...")
        
        # Wait for login
        for i in range(60):  # 2 minutes
            time.sleep(2)
            
            try:
                if page.locator('[data-testid="chat-list"]').count() > 0:
                    print()
                    print("✓ Login detected!")
                    print()
                    print("Waiting 15 seconds for session to save...")
                    time.sleep(15)
                    print()
                    print("✓ Session saved!")
                    print()
                    print("You can close the browser now.")
                    print("Next time, WhatsApp watcher will run in background.")
                    break
            except:
                pass
        
        print()
        print("Closing browser...")
        browser.close()
        print()
        print("Done!")

if __name__ == "__main__":
    login_whatsapp()
