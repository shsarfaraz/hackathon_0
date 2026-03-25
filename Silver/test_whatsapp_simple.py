#!/usr/bin/env python3
"""
Simple WhatsApp Test - Just check if messages can be read
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time

session_path = Path('./whatsapp_session')

print("Opening WhatsApp Web with existing session...")

with sync_playwright() as p:
    chrome_path = r"C:\Users\Moon\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe"
    
    browser = p.chromium.launch_persistent_context(
        str(session_path),
        headless=False,
        viewport={'width': 1280, 'height': 800},
        executable_path=chrome_path,
        args=['--no-sandbox', '--disable-setuid-sandbox'],
    )
    
    page = browser.pages[0] if browser.pages else browser.new_page()
    page.goto('https://web.whatsapp.com')
    
    print()
    print("Waiting 15 seconds for WhatsApp to load...")
    time.sleep(15)
    
    # Check login
    chat_list = page.locator('[data-testid="chat-list"]').count()
    print(f"Chat list found: {chat_list > 0}")
    
    if chat_list > 0:
        print("✓ Logged in!")
        
        # Get chats
        chats = page.locator('div[role="row"]').all()
        print(f"Total chats: {len(chats)}")
        
        # Check for unread
        for i, chat in enumerate(chats[:5]):
            try:
                text = chat.inner_text()[:60]
                unread = chat.locator('[data-testid="unread"]').count() > 0
                print(f"  {i+1}. {'[UNREAD]' if unread else '[READ]'} {text}")
            except:
                pass
    else:
        print("✗ Not logged in")
    
    print()
    print("Press ENTER to close...")
    try:
        input()
    except:
        pass
    
    browser.close()
