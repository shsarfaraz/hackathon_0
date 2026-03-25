#!/usr/bin/env python3
"""
Gold Tier - Simple Starter
Starts essential services properly
"""

import sys
import subprocess
import time
from pathlib import Path


def main():
    """Start services"""
    print("\n" + "=" * 70)
    print("GOLD TIER AI EMPLOYEE - STARTING SERVICES")
    print("=" * 70)
    
    vault = Path("./AI_Employee_Vault")
    vault.mkdir(exist_ok=True)
    
    processes = []
    
    # 1. Gmail Watcher (background check)
    print("\n[1/5] Starting Gmail Watcher...")
    p = subprocess.Popen([sys.executable, "approve_emails.py", "--background"])
    processes.append(p)
    time.sleep(1)
    
    # 2. WhatsApp Watcher
    print("[2/5] Starting WhatsApp Watcher...")
    p = subprocess.Popen(
        [sys.executable, "whatsapp_watcher.py", str(vault), "./whatsapp_session"],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(p)
    time.sleep(2)
    
    # 3. LinkedIn Watcher
    print("[3/5] Starting LinkedIn Watcher...")
    p = subprocess.Popen(
        [sys.executable, "linkedin_watcher.py", str(vault), str(vault / "linkedin_session")],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(p)
    time.sleep(2)
    
    # 4. FileSystem Watcher
    print("[4/5] Starting FileSystem Watcher...")
    p = subprocess.Popen(
        [sys.executable, "filesystem_watcher.py", str(vault)],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(p)
    time.sleep(2)
    
    # 5. Orchestrator
    print("[5/5] Starting AI Orchestrator...")
    p = subprocess.Popen(
        [sys.executable, "orchestrator.py", str(vault), "--continuous", "--interval", "30"],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    processes.append(p)
    time.sleep(2)
    
    print("\n" + "=" * 70)
    print("SERVICES STARTED!")
    print("=" * 70)
    print("\nActive:")
    print("  - Gmail Watcher (checking...)")
    print("  - WhatsApp Watcher (new window)")
    print("  - LinkedIn Watcher (new window)")
    print("  - FileSystem Watcher (new window)")
    print("  - AI Orchestrator (new window)")
    print("\nNow starting Web Approval Dashboard...")
    print("\nOpen browser: http://localhost:5000")
    print("=" * 70)
    
    # Run web dashboard in main window
    try:
        subprocess.run([sys.executable, "approval_web.py"])
    except KeyboardInterrupt:
        print("\n\n[STOP] Stopping services...")
        for p in processes:
            p.terminate()
        print("[OK] Services stopped")


if __name__ == "__main__":
    main()
