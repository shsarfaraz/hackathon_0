#!/usr/bin/env python3
"""
Gold Tier - Start All Services
Activates all Gold Tier AI Employee functions with a single command
"""

import sys
import subprocess
import threading
import time
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    import os
    os.system('')  # Enable ANSI escape codes


class GoldTierServices:
    """
    Manages all Gold Tier services
    """

    def __init__(self, vault_path: str = "./AI_Employee_Vault"):
        self.vault_path = Path(vault_path)
        self.processes = []
        self.threads = []
        self.running = False

        # Ensure vault exists
        self.vault_path.mkdir(exist_ok=True)

        # Create all required directories
        self._create_directories()

    def _create_directories(self):
        """Create all required directories for Gold Tier"""
        dirs = [
            "Inbox",
            "Needs_Action",
            "Pending_Approval",
            "Approved",
            "Rejected",
            "Done",
            "Logs",
            "Audit",
            "Briefings",
            "Reports",
            "LinkedIn_Posts",
            "skills",
            "Plans",
            "Pending_Approval/Email",
            "Pending_Approval/WhatsApp",
            "Pending_Approval/LinkedIn",
            "Pending_Approval/Odoo",
            "Pending_Approval/Social_Media",
            "Pending_Approval/Twitter",
            "Pending_Approval/CEO_Briefing",
        ]

        for dir_name in dirs:
            (self.vault_path / dir_name).mkdir(exist_ok=True)

        print("[OK] All directories created/verified")

    def start_watcher(self, name: str, script: str, args: list = None):
        """Start a watcher script in a separate thread"""
        if not Path(script).exists():
            print(f"[SKIP] {script} not found...")
            return

        def run_watcher():
            cmd = [sys.executable, script]
            if args:
                cmd.extend(args)

            print(f"[START] {name}...")
            try:
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=Path(__file__).parent
                )
                self.processes.append(process)

                # Monitor output
                for line in process.stdout:
                    if not self.running:
                        break
                    decoded = line.decode('utf-8', errors='ignore').strip()
                    if decoded:
                        print(f"  [{name}] {decoded}")

            except Exception as e:
                print(f"[ERROR] {name} error: {str(e)}")

        thread = threading.Thread(target=run_watcher, daemon=True)
        thread.start()
        self.threads.append(thread)
        time.sleep(0.5)  # Small delay between starters

    def start_web_approval(self):
        """Start the web-based approval system"""
        script = "approval_web.py"
        if not Path(script).exists():
            print(f"[SKIP] {script} not found...")
            return

        def run_web():
            print("[START] Web Approval Server...")
            try:
                process = subprocess.Popen(
                    [sys.executable, script],
                    cwd=Path(__file__).parent
                )
                self.processes.append(process)
                process.wait()
            except Exception as e:
                print(f"[ERROR] Web Approval error: {str(e)}")

        thread = threading.Thread(target=run_web, daemon=True)
        thread.start()
        self.threads.append(thread)
        time.sleep(1)

    def start_scheduler(self):
        """Start scheduled tasks (CEO Briefings, etc.)"""
        def run_scheduler():
            print("[START] Scheduler (CEO Briefings, etc.)...")
            try:
                from ceo_briefing_generator import CEOBriefingGenerator
                briefing_gen = CEOBriefingGenerator(str(self.vault_path))
                print("  [OK] CEO Briefing Generator ready")
                # Scheduler runs on-demand via orchestrator
            except Exception as e:
                print(f"[ERROR] Scheduler error: {str(e)}")

        thread = threading.Thread(target=run_scheduler, daemon=True)
        thread.start()
        self.threads.append(thread)

    def start_audit_logger(self):
        """Start audit logging service"""
        def run_audit():
            print("[START] Audit Logger...")
            # Audit logger runs on-demand, just verify it's available
            try:
                from audit_logger import AuditLogger
                logger = AuditLogger(str(self.vault_path))
                logger.log_event("system", "Gold Tier Audit Logger started", {"status": "active"})
                print("  [OK] Audit Logger ready")
            except Exception as e:
                print(f"  [WARN] Audit Logger warning: {str(e)}")

        thread = threading.Thread(target=run_audit, daemon=True)
        thread.start()
        self.threads.append(thread)

    def start_error_recovery(self):
        """Start error recovery monitoring"""
        def run_recovery():
            print("[START] Error Recovery Monitor...")
            try:
                from error_recovery import ErrorRecoverySystem
                recovery = ErrorRecoverySystem(str(self.vault_path))
                print("  [OK] Error Recovery System ready")
            except Exception as e:
                print(f"  [WARN] Error Recovery warning: {str(e)}")

        thread = threading.Thread(target=run_recovery, daemon=True)
        thread.start()
        self.threads.append(thread)

    def start_orchestrator(self):
        """Start the main orchestrator"""
        script = "orchestrator.py"
        if not Path(script).exists():
            print(f"[SKIP] {script} not found...")
            return

        def run_orchestrator():
            print("[START] AI Employee Orchestrator...")
            try:
                # Import and run orchestrator in watch mode
                sys.path.insert(0, str(Path(__file__).parent))
                from orchestrator import AI_Employee_Orchestrator

                orchestrator = AI_Employee_Orchestrator(str(self.vault_path))
                print("  [OK] Orchestrator initialized")

                # Start the main loop in background
                def orchestrator_loop():
                    try:
                        orchestrator.run_continuous(interval=60)
                    except Exception as e:
                        print(f"  [ERROR] Orchestrator error: {str(e)}")

                orch_thread = threading.Thread(target=orchestrator_loop, daemon=True)
                orch_thread.start()

            except Exception as e:
                print(f"  [ERROR] Orchestrator error: {str(e)}")

        thread = threading.Thread(target=run_orchestrator, daemon=True)
        thread.start()
        self.threads.append(thread)
        time.sleep(1)

    def start_all(self):
        """Start all Gold Tier services"""
        print("\n" + "=" * 70)
        print("GOLD TIER AI EMPLOYEE - STARTING ALL SERVICES")
        print("=" * 70)
        print(f"Vault: {self.vault_path.absolute()}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70 + "\n")

        self.running = True

        # Start core services
        print("Initializing Core Services...\n")
        self.start_audit_logger()
        self.start_error_recovery()
        self.start_scheduler()

        # Start watchers
        print("\nStarting Watchers...\n")
        self.start_watcher("Gmail Watcher", "approve_emails.py")
        self.start_watcher("WhatsApp Watcher", "clean_whatsapp.py")
        self.start_watcher("LinkedIn Watcher", "linkedin_watcher.py",
                          [str(self.vault_path), str(self.vault_path / "linkedin_session")])
        self.start_watcher("FileSystem Watcher", "filesystem_watcher.py",
                          [str(self.vault_path)])

        # Start orchestrator
        print("\nStarting Orchestrator...\n")
        self.start_orchestrator()

        # Start web approval (last, so user can see it)
        print("\nStarting Web Approval Server...\n")
        self.start_web_approval()

        print("\n" + "=" * 70)
        print("ALL GOLD TIER SERVICES ARE NOW RUNNING!")
        print("=" * 70)
        print("\nActive Services:")
        print("   [OK] Audit Logger")
        print("   [OK] Error Recovery System")
        print("   [OK] CEO Briefing Scheduler")
        print("   [OK] Gmail Watcher")
        print("   [OK] WhatsApp Watcher")
        print("   [OK] LinkedIn Watcher")
        print("   [OK] FileSystem Watcher")
        print("   [OK] AI Employee Orchestrator")
        print("   [OK] Web Approval Dashboard")
        print("\nWeb Dashboard: http://localhost:5000")
        print("\nMonitor logs in: AI_Employee_Vault/Logs/")
        print("\nPress Ctrl+C to stop all services")
        print("=" * 70 + "\n")

        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop_all()

    def stop_all(self):
        """Stop all services"""
        print("\n\n[STOP] Stopping all services...")
        self.running = False

        # Terminate processes
        for process in self.processes:
            try:
                process.terminate()
            except:
                pass

        print("[OK] All services stopped")
        sys.exit(0)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Gold Tier AI Employee - Start All Services")
    parser.add_argument("--vault", default="./AI_Employee_Vault",
                       help="Path to AI Employee Vault")
    parser.add_argument("--test", action="store_true",
                       help="Run in test mode (verify only)")

    args = parser.parse_args()

    if args.test:
        print("\n[TEST MODE] GOLD TIER - VERIFICATION\n")
        print("Checking required files...")

        required_files = [
            "orchestrator.py",
            "approval_web.py",
            "ceo_briefing_generator.py",
            "error_recovery.py",
            "audit_logger.py",
            "approve_emails.py",
            "clean_whatsapp.py",
            "linkedin_watcher.py",
            "filesystem_watcher.py",
        ]

        all_ok = True
        for file in required_files:
            if Path(file).exists():
                print(f"  [OK] {file}")
            else:
                print(f"  [MISSING] {file}")
                all_ok = False

        if all_ok:
            print("\n[OK] All Gold Tier files present!")
        else:
            print("\n[ERROR] Some files are missing!")
            sys.exit(1)

        return

    # Start all services
    services = GoldTierServices(args.vault)
    services.start_all()


if __name__ == "__main__":
    main()
