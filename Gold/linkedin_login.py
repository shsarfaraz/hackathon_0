#!/usr/bin/env python3
"""
LinkedIn First-Time Login Script - Chrome Version
Uses system Chrome instead of Playwright Chromium
"""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time
import subprocess
import os

def find_chrome():
    """Find Chrome installation path"""
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe",
    ]
    
    for path in chrome_paths:
        expanded = os.path.expandvars(path)
        if Path(expanded).exists():
            return expanded
    
    return None  # Will use default browser

def main():
    session_path = Path('./AI_Employee_Vault/linkedin_session')
    session_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("LINKEDIN LOGIN - CHROME VERSION")
    print("=" * 70)
    print()
    print("This will open your regular Chrome browser.")
    print()
    print("INSTRUCTIONS:")
    print("  1. Chrome browser will open")
    print("  2. Go to: https://www.linkedin.com/feed/")
    print("  3. Login with your credentials")
    print("  4. Wait for feed to load")
    print("  5. Scroll through feed briefly")
    print("  6. Keep browser open for 30 seconds")
    print("  7. Close browser manually when done")
    print()
    print("Session will be saved for automatic monitoring.")
    print("=" * 70)
    print()
    
    try:
        with sync_playwright() as p:
            # Try to use system Chrome
            chrome_path = find_chrome()
            
            if chrome_path:
                print(f"Using Chrome: {chrome_path}")
            else:
                print("Using default browser...")
            
            print()
            print("Launching browser...")
            
            # Launch with Chrome-specific flags for better LinkedIn compatibility
            browser = p.chromium.launch_persistent_context(
                str(session_path),
                headless=False,
                viewport={'width': 1280, 'height': 800},
                executable_path=chrome_path,
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--disable-extensions',
                    '--disable-background-networking',
                    '--disable-sync',
                    '--no-first-run',
                    '--safebrowsing-disable-auto-update',
                ]
            )
            
            page = browser.new_page()
            
            # Disable automation detection
            page.add_init_script('''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            ''')
            
            print("Navigating to LinkedIn...")
            print()
            
            try:
                page.goto('https://www.linkedin.com/login', timeout=60000)
                print("Login page loaded!")
                print()
                print("Please login in the browser window...")
                print()
                
                # Wait for user to login (max 2 minutes)
                print("Waiting for login... (up to 120 seconds)")
                for i in range(120, 0, -1):
                    time.sleep(1)
                    if i % 30 == 0:
                        print(f"  Time remaining: {i} seconds")
                    
                    # Check if redirected to feed (logged in)
                    if 'feed' in page.url or 'mynetwork' in page.url:
                        print()
                        print("✓ Login detected!")
                        break
                
                # Navigate to feed if not already there
                if 'feed' not in page.url:
                    print("Navigating to feed...")
                    page.goto('https://www.linkedin.com/feed/', timeout=30000)
                
                print()
                print("=" * 70)
                print("WAITING FOR SESSION TO SAVE...")
                print("=" * 70)
                print()
                print("Please wait 30 seconds while session is saved...")
                print("DO NOT close browser yet!")
                print()
                
                # Wait for session to save
                for i in range(30, 0, -1):
                    time.sleep(1)
                    if i % 10 == 0:
                        print(f"  Saving... {i} seconds")
                
                print()
                print("Session saved!")
                print()
                print("You can now close the browser window.")
                print("Press any key to continue...")
                
                browser.close()
                
                input()  # Wait for user to press key
                
            except Exception as nav_err:
                print(f"Navigation error: {str(nav_err)}")
                print()
                print("Please try again or use a different browser.")
                browser.close()
            
            print()
            print("=" * 70)
            print("LOGIN COMPLETE!")
            print("=" * 70)
            print()
            print(f"Session saved to: {session_path.absolute()}")
            print()
            print("Next steps:")
            print("  1. Run: quick_start.bat")
            print("  2. LinkedIn watcher will monitor automatically")
            print()
            
    except Exception as e:
        print()
        print("=" * 70)
        print(f"ERROR: {str(e)}")
        print("=" * 70)
        print()
        print("TROUBLESHOOTING:")
        print()
        print("Option 1: Use Regular Chrome Manually")
        print("  1. Open Chrome browser")
        print("  2. Go to: https://www.linkedin.com")
        print("  3. Login to your account")
        print("  4. Stay logged in for 1 minute")
        print("  5. Close Chrome")
        print("  6. Run: quick_start.bat")
        print()
        print("Option 2: Try Different Browser")
        print("  - Microsoft Edge")
        print("  - Firefox")
        print()
        print("Option 3: Check LinkedIn Account")
        print("  - Make sure account is in good standing")
        print("  - Try logging in from regular browser first")
        print()

if __name__ == "__main__":
    main()
