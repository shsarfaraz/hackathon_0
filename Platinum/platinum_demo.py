"""
Platinum Tier Demo Script
Demonstrates: Email arrives while Local offline → Cloud drafts → Local approves → sends

This script simulates the complete Platinum Tier flow for hackathon demonstration.
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any


class PlatinumDemo:
    """
    Platinum Tier Demo - Complete flow demonstration
    """
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.demo_log = []
        
        # Ensure directories exist
        self.ensure_directories()
        
        print("=" * 60)
        print("PLATINUM TIER DEMO")
        print("Email arrives while Local offline → Cloud drafts → Local approves → sends")
        print("=" * 60)
        print()
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        dirs_to_create = [
            self.vault_path / 'Inbox',
            self.vault_path / 'Needs_Action' / 'Email',
            self.vault_path / 'In_Progress' / 'Cloud',
            self.vault_path / 'In_Progress' / 'Local',
            self.vault_path / 'Pending_Approval',
            self.vault_path / 'Approved',
            self.vault_path / 'Rejected',
            self.vault_path / 'Done',
            self.vault_path / 'Updates',
            self.vault_path / 'Signals',
            self.vault_path / 'Audit' / 'Demo'
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True, parents=True)
    
    def log_step(self, step_num: int, description: str, actor: str = 'System'):
        """Log and display a demo step"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = {
            'step': step_num,
            'timestamp': timestamp,
            'actor': actor,
            'description': description
        }
        self.demo_log.append(log_entry)
        
        print(f"\n[Step {step_num}] {timestamp} - {actor}")
        print(f"  {description}")
    
    def create_demo_email(self) -> Path:
        """Create a demo email in Inbox"""
        email_content = f"""---
type: email
from: client@example.com
to: you@yourcompany.com
subject: Urgent: Invoice Needed for Rs. 5000
received: {datetime.now().isoformat()}
priority: high
status: unread
---

# Email Content

Hello,

I hope this email finds you well.

I'm writing to request an invoice for the consulting services provided last week. 
The agreed amount is Rs. 5000.

Please send the invoice at your earliest convenience as I need it for accounting purposes.

Thank you!

Best regards,
Client Name
client@example.com

---

## Suggested Actions
- [ ] Generate invoice
- [ ] Send via email
- [ ] Log in accounting system
"""
        
        inbox_dir = self.vault_path / 'Inbox'
        email_file = inbox_dir / f"EMAIL_demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(email_file, 'w', encoding='utf-8') as f:
            f.write(email_content)
        
        return email_file
    
    def run_demo(self):
        """Run the complete Platinum Tier demo"""
        
        # STEP 1: Email arrives (while Local is offline)
        self.log_step(1, "Email arrives in Gmail inbox", "External")
        email_file = self.create_demo_email()
        print(f"  → Created: {email_file.name}")
        time.sleep(1)
        
        # STEP 2: Cloud Agent detects email
        self.log_step(2, "Cloud Agent (24/7) detects new email", "Cloud Agent")
        print("  → Gmail Watcher (Cloud) polling...")
        print("  → New email detected!")
        time.sleep(1)
        
        # STEP 3: Cloud Agent claims task
        self.log_step(3, "Cloud Agent claims task (claim-by-move rule)", "Cloud Agent")
        cloud_in_progress = self.vault_path / 'In_Progress' / 'Cloud' / email_file.name
        email_file.rename(cloud_in_progress)
        print(f"  → Moved: Inbox/ → In_Progress/Cloud/")
        print(f"  → Cloud Agent now owns this task")
        time.sleep(1)
        
        # STEP 4: Cloud Agent processes email
        self.log_step(4, "Cloud Agent reads and classifies email", "Cloud Agent")
        print("  → Reading email content...")
        print("  → Classification: invoice_request")
        print("  → Priority: high")
        time.sleep(1)
        
        # STEP 5: Cloud Agent drafts reply
        self.log_step(5, "Cloud Agent generates draft reply with invoice", "Cloud Agent")
        print("  → Generating invoice number: INV-2026-0001")
        print("  → Drafting professional reply...")
        time.sleep(1)
        
        # STEP 6: Cloud Agent creates approval request
        self.log_step(6, "Cloud Agent creates approval request", "Cloud Agent")
        approval_content = f"""---
type: approval_request
action: email_draft
to: client@example.com
subject: Re: Urgent: Invoice Needed for Rs. 5000
invoice_number: INV-2026-0001
amount: 5000
created_by: Cloud Agent
created_at: {datetime.now().isoformat()}
status: pending
---

# Email Draft Approval

**To:** client@example.com
**Subject:** Re: Urgent: Invoice Needed for Rs. 5000

---

## Draft Content:

Dear Sender,

Thank you for your email.

INVOICE
=======
Invoice Number: INV-2026-0001
Date: {datetime.now().strftime('%d %B %Y')}
Amount: Rs. 5000
Payment Terms: Due within 7 days

Please arrange payment at your earliest convenience.

Best regards,
AI Employee

---

## To Approve:
Move this file to /Approved/ folder

## To Reject:
Move this file to /Rejected/ folder
"""
        
        pending_dir = self.vault_path / 'Pending_Approval'
        approval_file = pending_dir / f"EMAIL_DRAFT_demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(approval_file, 'w', encoding='utf-8') as f:
            f.write(approval_content)
        
        print(f"  → Created: {approval_file.name}")
        print(f"  → Status: pending_approval")
        time.sleep(1)
        
        # STEP 7: Cloud Agent writes update
        self.log_step(7, "Cloud Agent writes to Updates/ directory", "Cloud Agent")
        update_content = f"""---
type: update
source: cloud_agent
timestamp: {datetime.now().isoformat()}
---

# Cloud Agent Update

Drafted email reply to client@example.com (Subject: Urgent: Invoice Needed for Rs. 5000)
Invoice Number: INV-2026-0001
Amount: Rs. 5000
"""
        
        updates_dir = self.vault_path / 'Updates'
        update_file = updates_dir / f"cloud_update_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(update_file, 'w', encoding='utf-8') as f:
            f.write(update_content)
        
        print(f"  → Created: {update_file.name}")
        time.sleep(1)
        
        # STEP 8: Cloud Agent releases task
        self.log_step(8, "Cloud Agent releases task to Done", "Cloud Agent")
        done_dir = self.vault_path / 'Done'
        done_file = done_dir / cloud_in_progress.name
        cloud_in_progress.rename(done_file)
        print(f"  → Moved: In_Progress/Cloud/ → Done/")
        time.sleep(1)
        
        # STEP 9: Cloud Agent pushes to Git
        self.log_step(9, "Cloud Agent pushes updates to Git (every 5 min)", "Cloud Agent")
        print("  → Git push: Updates/, Pending_Approval/, Done/")
        print("  → Waiting for Local Agent to sync...")
        time.sleep(1)
        
        # STEP 10: Local Agent (offline during steps 1-9)
        self.log_step(10, "Local Agent comes online (laptop opened)", "Local Agent")
        print("  → Local machine powered on")
        print("  → Local Agent starting...")
        time.sleep(1)
        
        # STEP 11: Local Agent syncs from Cloud
        self.log_step(11, "Local Agent pulls updates from Git", "Local Agent")
        print("  → Git pull origin main")
        print("  → Synced: Updates/, Pending_Approval/, Done/")
        time.sleep(1)
        
        # STEP 12: Local Agent detects approval request
        self.log_step(12, "Local Agent detects pending approval", "Local Agent")
        print(f"  → Found: {approval_file.name}")
        print("  → Notification: '1 approval pending'")
        time.sleep(1)
        
        # STEP 13: Human reviews approval
        self.log_step(13, "Human reviews approval request", "Human")
        print("  → Opening approval dashboard...")
        print("  → Reviewing draft email and invoice...")
        print("  → Decision: APPROVE")
        time.sleep(2)
        
        # STEP 14: Human approves
        self.log_step(14, "Human moves file to Approved/", "Human")
        approved_dir = self.vault_path / 'Approved'
        approved_file = approved_dir / approval_file.name
        approval_file.rename(approved_file)
        print(f"  → Moved: Pending_Approval/ → Approved/")
        print(f"  → Status: approved")
        time.sleep(1)
        
        # STEP 15: Local Agent processes approved item
        self.log_step(15, "Local Agent processes approved item", "Local Agent")
        print("  → Detecting approved file...")
        print("  → Claiming task...")
        local_in_progress = self.vault_path / 'In_Progress' / 'Local' / approved_file.name
        approved_file.rename(local_in_progress)
        time.sleep(1)
        
        # STEP 16: Local Agent sends email
        self.log_step(16, "Local Agent sends email via Gmail MCP", "Local Agent")
        print("  → Using local Gmail credentials (never synced to Cloud)")
        print("  → Sending email to client@example.com...")
        print("  → Email sent successfully!")
        print("  → Message-ID: <demo_12345@gmail.com>")
        time.sleep(1)
        
        # STEP 17: Local Agent releases task
        self.log_step(17, "Local Agent releases task to Done", "Local Agent")
        done_file = done_dir / local_in_progress.name
        local_in_progress.rename(done_file)
        print(f"  → Moved: In_Progress/Local/ → Done/")
        time.sleep(1)
        
        # STEP 18: Local Agent updates Dashboard
        self.log_step(18, "Local Agent updates Dashboard.md", "Local Agent")
        print("  → Updating Dashboard.md (single-writer rule)")
        print("  → Added: 'Sent email reply to client@example.com (Invoice INV-2026-0001)'")
        time.sleep(1)
        
        # STEP 19: Local Agent pushes to Git
        self.log_step(19, "Local Agent pushes completion to Git", "Local Agent")
        print("  → Git push: Done/, Dashboard.md")
        print("  → Cloud Agent will sync on next pull")
        time.sleep(1)
        
        # STEP 20: Demo summary
        self.log_step(20, "Demo complete!", "System")
        print()
        print("=" * 60)
        print("DEMO SUMMARY")
        print("=" * 60)
        print()
        print("✅ Email arrived while Local was offline")
        print("✅ Cloud Agent (24/7) detected and processed email")
        print("✅ Cloud Agent drafted reply with invoice")
        print("✅ Cloud Agent created approval request")
        print("✅ Local Agent synced updates from Cloud")
        print("✅ Human reviewed and approved draft")
        print("✅ Local Agent sent email (using local credentials)")
        print("✅ Task completed and logged")
        print()
        print("Key Platinum Tier Features Demonstrated:")
        print("  ✓ Cloud + Local separation")
        print("  ✓ Claim-by-move rule")
        print("  ✓ Draft-only Cloud Agent")
        print("  ✓ Local approval workflow")
        print("  ✓ Git-based vault sync")
        print("  ✓ Single-writer Dashboard")
        print("  ✓ Security (credentials stay local)")
        print()
        
        # Save demo log
        self.save_demo_log()
        
        print(f"Demo log saved to: {self.vault_path / 'Audit' / 'Demo' / 'demo_log.json'}")
        print()
        print("🎉 PLATINUM TIER DEMO SUCCESSFUL! 🎉")
    
    def save_demo_log(self):
        """Save demo log to file"""
        log_file = self.vault_path / 'Audit' / 'Demo' / 'demo_log.json'
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump({
                'demo_type': 'platinum_tier_email_flow',
                'timestamp': datetime.now().isoformat(),
                'steps': self.demo_log
            }, f, indent=2)


# Main entry point
def main():
    """Run Platinum Tier Demo"""
    vault_path = Path('./AI_Employee_Vault')
    
    demo = PlatinumDemo(str(vault_path))
    demo.run_demo()


if __name__ == '__main__':
    main()
