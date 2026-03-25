#!/usr/bin/env python3
"""
WhatsApp Browser Focus Helper
Brings WhatsApp browser window to front
"""

import subprocess
import time
import pygetwindow as gw
import pyautogui

def bring_whatsapp_to_front():
    print("=" * 60)
    print("WhatsApp Browser - Bring to Front")
    print("=" * 60)
    print()
    
    # Wait a bit for browser to load
    print("Looking for WhatsApp browser window...")
    time.sleep(2)
    
    # Find Chrome windows with WhatsApp
    all_windows = gw.getAllWindows()
    whatsapp_windows = []
    
    for w in all_windows:
        title_lower = w.title.lower()
        if 'whatsapp' in title_lower or ('chrome' in title_lower and 'web' in title_lower):
            whatsapp_windows.append(w)
    
    if not whatsapp_windows:
        # Try any Chrome window
        chrome_windows = [w for w in all_windows if 'chrome' in w.title.lower()]
        if chrome_windows:
            whatsapp_windows = chrome_windows[:1]
    
    if not whatsapp_windows:
        print("No browser window found!")
        print()
        print("Starting WhatsApp watcher...")
        subprocess.Popen(['.venv\\Scripts\\python.exe', 'whatsapp_watcher.py', './AI_Employee_Vault', './whatsapp_session'])
        print("Waiting 15 seconds for browser to open...")
        time.sleep(15)
        print()
        print("Now run this script again!")
        return
    
    print(f"Found {len(whatsapp_windows)} window(s):")
    print()
    
    for i, window in enumerate(whatsapp_windows):
        print(f"{i+1}. {window.title}")
        print(f"   Position: ({window.left}, {window.top})")
        print(f"   Size: {window.width}x{window.height}")
        print(f"   Is minimized: {window.isMinimized}")
        print()
    
    # Bring the first one to front
    target = whatsapp_windows[0]
    
    print(f"Bringing '{target.title}' to front...")
    print()
    
    try:
        # Restore if minimized
        if target.isMinimized:
            print("Window is minimized. Restoring...")
            target.restore()
        
        # Move to center of screen
        screen_width, screen_height = pyautogui.size()
        new_x = screen_width//2 - target.width//2
        new_y = screen_height//2 - target.height//2
        
        print(f"Moving to center: ({new_x}, {new_y})")
        target.moveTo(new_x, new_y)
        
        # Activate and bring to front
        print("Activating window...")
        target.activate()
        
        # Bring to top
        target.show()
        
        print()
        print("✓ Browser is now in front!")
        print()
        print("You can now:")
        print("  - Scan QR code if shown")
        print("  - Check WhatsApp Web status")
        print("  - Close browser when done")
        print()
        print("Next time WhatsApp watcher runs, it will be in background.")
        
    except Exception as e:
        print(f"Error: {e}")
        print()
        print("Try manually clicking the Chrome icon in taskbar.")

if __name__ == "__main__":
    bring_whatsapp_to_front()
