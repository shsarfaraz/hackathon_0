#!/usr/bin/env python3
"""
Gold Tier - Simple Service Starter
Starts essential services without complexity
"""

import sys
import subprocess
import threading
import time
from pathlib import Path
from datetime import datetime


def main():
    """Start essential Gold Tier services"""
    print("\n" + "=" * 70)
    print("GOLD TIER AI EMPLOYEE - STARTING SERVICES")
    print("=" * 70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70 + "\n")

    vault_path = "./AI_Employee_Vault"

    # Ensure vault exists
    Path(vault_path).mkdir(exist_ok=True)

    processes = []

    # Start Gmail Watcher
    print("[START] Gmail Watcher...")
    p = subprocess.Popen([sys.executable, "approve_emails.py"])
    processes.append(p)
    time.sleep(2)

    # Start WhatsApp Watcher
    print("\n[START] WhatsApp Watcher...")
    p = subprocess.Popen([sys.executable, "clean_whatsapp.py"])
    processes.append(p)
    time.sleep(2)

    # Start Web Approval Dashboard
    print("\n[START] Web Approval Dashboard...")
    print("\nOpen browser: http://localhost:5000")
    p = subprocess.Popen([sys.executable, "approval_web.py"])
    processes.append(p)

    print("\n" + "=" * 70)
    print("SERVICES RUNNING")
    print("=" * 70)
    print("\nActive:")
    print("  - Gmail Watcher")
    print("  - WhatsApp Watcher")
    print("  - Web Approval Dashboard (http://localhost:5000)")
    print("\nPress Ctrl+C to stop")
    print("=" * 70 + "\n")

    try:
        for p in processes:
            p.wait()
    except KeyboardInterrupt:
        print("\n\n[STOP] Stopping services...")
        for p in processes:
            p.terminate()
        print("[OK] All services stopped")


if __name__ == "__main__":
    main()
