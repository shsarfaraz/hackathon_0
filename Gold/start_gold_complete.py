#!/usr/bin/env python3
"""
Gold Tier - Complete Service Runner
Runs all Gold Tier functions properly with error handling
"""

import sys
import subprocess
import threading
import time
from pathlib import Path
from datetime import datetime


class ServiceManager:
    """Manages all Gold Tier services"""

    def __init__(self, vault_path: str = "./AI_Employee_Vault"):
        self.vault_path = Path(vault_path)
        self.vault_path.mkdir(exist_ok=True)
        self.processes = []
        self.running = True

    def start_service(self, name: str, script: str, args: list = None, blocking: bool = False):
        """Start a service"""
        if not Path(script).exists():
            print(f"[SKIP] {script} not found")
            return

        cmd = [sys.executable, script]
        if args:
            cmd.extend(args)

        print(f"[START] {name}...")

        if blocking:
            # Run in separate thread but don't capture output
            def run():
                try:
                    subprocess.run(cmd, cwd=Path(__file__).parent)
                except Exception as e:
                    print(f"[ERROR] {name}: {str(e)}")

            thread = threading.Thread(target=run, daemon=True)
            thread.start()
        else:
            # Run with output
            try:
                p = subprocess.Popen(
                    cmd,
                    cwd=Path(__file__).parent,
                    creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
                )
                self.processes.append(p)
                print(f"  [OK] {name} started (PID: {p.pid})")
            except Exception as e:
                print(f"  [ERROR] {name}: {str(e)}")

        time.sleep(1)

    def start_all(self):
        """Start all Gold Tier services"""
        print("\n" + "=" * 70)
        print("GOLD TIER AI EMPLOYEE - STARTING ALL SERVICES")
        print("=" * 70)
        print(f"Vault: {self.vault_path.absolute()}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70 + "\n")

        # Create all required directories
        print("Setting up directories...")
        dirs = [
            "Inbox", "Needs_Action", "Pending_Approval", "Approved",
            "Rejected", "Done", "Logs", "Audit", "Briefings", "Reports",
            "LinkedIn_Posts", "skills", "Plans"
        ]
        for d in dirs:
            (self.vault_path / d).mkdir(exist_ok=True)
        print("[OK] Directories ready\n")

        # Start services in separate console windows
        print("Starting services in separate windows...\n")

        # 1. Gmail Watcher
        self.start_service("Gmail Watcher", "approve_emails.py", blocking=True)

        # 2. WhatsApp Watcher
        self.start_service("WhatsApp Watcher", "clean_whatsapp.py", blocking=True)

        # 3. LinkedIn Watcher
        self.start_service("LinkedIn Watcher", "linkedin_watcher.py",
                          [str(self.vault_path), str(self.vault_path / "linkedin_session")],
                          blocking=True)

        # 4. FileSystem Watcher
        self.start_service("FileSystem Watcher", "filesystem_watcher.py",
                          [str(self.vault_path)], blocking=True)

        # 5. Web Approval Dashboard (main window)
        print("\n[START] Web Approval Dashboard (this window)...")
        print("\n" + "=" * 70)
        print("SERVICES STARTED!")
        print("=" * 70)
        print("\nActive Services:")
        print("  [OK] Gmail Watcher (new window)")
        print("  [OK] WhatsApp Watcher (new window)")
        print("  [OK] LinkedIn Watcher (new window)")
        print("  [OK] FileSystem Watcher (new window)")
        print("  [OK] Web Approval Dashboard (this window)")
        print("\nWeb Dashboard: http://localhost:5000")
        print("\nCheck individual windows for logs")
        print("\nPress Ctrl+C to stop Web Dashboard")
        print("=" * 70 + "\n")

        # Run web approval in this window
        try:
            subprocess.run([sys.executable, "approval_web.py"],
                          cwd=Path(__file__).parent)
        except KeyboardInterrupt:
            print("\n\n[STOP] Stopping all services...")
            self.running = False
            for p in self.processes:
                try:
                    p.terminate()
                except:
                    pass
            print("[OK] Services stopped")


def main():
    """Main entry point"""
    manager = ServiceManager()
    manager.start_all()


if __name__ == "__main__":
    main()
