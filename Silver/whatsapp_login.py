#!/usr/bin/env python3
"""
WhatsApp One-Time Login
Use this ONLY for first-time login or re-login
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time

def login_whatsapp():
    session_path = Path('./whatsapp_session')
    session_path.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("WhatsApp Web - One Time Login")
    print("=" * 60)
    print()
    print("Instructions:")
    print("1. Browser will open with WhatsApp Web")
    print("2. Scan the QR code with your phone:")
    print("   - Open WhatsApp on phone")
    print("   - Settings -> Linked Devices")
    print("   - Tap 'Link a Device'")
    print("   - Scan QR code")
    print("3. After login, wait 15 seconds")
    print("4. Browser will close automatically")
    print("5. Next time, watcher will run in background")
    print()
    print("Opening browser in 3 seconds...")
    import time
    time.sleep(3)
    print()
    
    with sync_playwright() as p:
        chrome_path = r"C:\Users\Moon\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"
        
        print("Launching Chrome (visible for login)...")
        
        if Path(chrome_path).exists():
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,  # VISIBLE for login
                viewport={'width': 1280, 'height': 800},
                executable_path=chrome_path,
                args=['--no-sandbox', '--disable-setuid-sandbox'],
            )
        else:
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,
                viewport={'width': 1280, 'height': 800},
            )
        
        page = browser.new_page()
        page.goto('https://web.whatsapp.com')
        
        print()
        print("Waiting for login (max 2 minutes)...")
        print()
        
        # Wait for login - check every 2 seconds
        logged_in = False
        for i in range(60):  # 2 minutes
            time.sleep(2)
            
            try:
                # Check if logged in
                if page.locator('[data-testid="chat-list"]').count() > 0:
                    logged_in = True
                    print("✓ Login detected!")
                    print()
                    print("Waiting 15 seconds for session to save...")
                    time.sleep(15)
                    print()
                    print("✓ Session saved successfully!")
                    print()
                    print("You can now run: start_all.bat")
                    print("Browser will run in headless mode (hidden).")
                    break
            except:
                pass
        
        if not logged_in:
            print()
            print("WARNING: Login not completed.")
            print("  Please try again.")
        
        print()
        print("Closing browser...")
        browser.close()

if __name__ == "__main__":
    login_whatsapp()
