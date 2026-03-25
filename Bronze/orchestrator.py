"""
AI Employee Orchestrator
Main script to coordinate the AI Employee system components
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
import json
import subprocess
import threading

class AI_Employee_Orchestrator:
    """
    Main orchestrator for the AI Employee system
    Coordinates watchers, skills, and file management
    """
    
    def __init__(self, vault_path):
        self.vault_path = Path(vault_path)
        self.logger = self.setup_logging()
        self.running = False
        
        # Define key directories
        self.inbox_dir = self.vault_path / "Inbox"
        self.needs_action_dir = self.vault_path / "Needs_Action"
        self.done_dir = self.vault_path / "Done"
        self.pending_approval_dir = self.vault_path / "Pending_Approval"
        self.approved_dir = self.vault_path / "Approved"
        self.rejected_dir = self.vault_path / "Rejected"
        self.skills_dir = self.vault_path / "Skills"
        
        # Create directories if they don't exist
        self.ensure_directories()
        
        self.logger.info("AI Employee Orchestrator initialized")
    
    def setup_logging(self):
        """
        Set up logging for the orchestrator
        """
        log_dir = self.vault_path / "Logs"
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"orchestrator_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        return logging.getLogger(__name__)
    
    def ensure_directories(self):
        """
        Ensure all required directories exist
        """
        dirs_to_create = [
            self.inbox_dir,
            self.needs_action_dir,
            self.done_dir,
            self.pending_approval_dir,
            self.approved_dir,
            self.rejected_dir,
            self.skills_dir
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {dir_path}")
    
    def scan_inbox(self):
        """
        Scan the Inbox for new items to process
        """
        new_items = []
        
        for item in self.inbox_dir.iterdir():
            if item.is_file() and item.suffix.lower() == '.md':
                new_items.append(item)
        
        return new_items
    
    def scan_needs_action(self):
        """
        Scan the Needs_Action folder for items to process
        """
        items_to_process = []
        
        for item in self.needs_action_dir.iterdir():
            if item.is_file() and item.suffix.lower() == '.md':
                items_to_process.append(item)
        
        return items_to_process
    
    def scan_pending_approval(self):
        """
        Scan the Pending_Approval folder for approved items
        """
        approved_items = []
        
        if self.approved_dir.exists():
            for item in self.approved_dir.iterdir():
                if item.is_file() and item.suffix.lower() == '.md':
                    approved_items.append(item)
        
        return approved_items
    
    def process_item(self, item_path):
        """
        Process a single item using appropriate skills
        """
        self.logger.info(f"Processing item: {item_path.name}")
        
        # Determine what type of processing is needed based on content
        with open(item_path, 'r') as f:
            content = f.read()
        
        # Simple routing based on content
        if 'email' in content.lower():
            result = self.execute_skill('Process_Email', {'email_file': str(item_path)})
        else:
            result = self.execute_skill('Manage_Tasks', {
                'task_file': str(item_path), 
                'destination': 'done'
            })
        
        # Move processed item to Done folder
        done_path = self.done_dir / item_path.name
        item_path.rename(done_path)
        
        self.logger.info(f"Item processed and moved to Done: {item_path.name}")
        
        return result
    
    def execute_skill(self, skill_name, params):
        """
        Execute a specific skill with given parameters
        """
        self.logger.info(f"Executing skill: {skill_name} with params: {params}")
        
        # In a real implementation, this would execute the skill
        # For now, we'll simulate the execution
        skill_result = {
            'skill': skill_name,
            'params': params,
            'status': 'executed',
            'timestamp': datetime.now().isoformat()
        }
        
        # Log the skill execution
        self.log_skill_execution(skill_name, params, skill_result)
        
        return skill_result
    
    def log_skill_execution(self, skill_name, params, result):
        """
        Log skill execution to the system logs
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'skill_execution',
            'skill_name': skill_name,
            'parameters': params,
            'result': result,
            'actor': 'orchestrator'
        }
        
        # Write to a JSON log file
        log_dir = self.vault_path / "Logs"
        log_file = log_dir / f"skills_{datetime.now().strftime('%Y%m%d')}.json"
        
        # Read existing log or create empty list
        if log_file.exists():
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        # Append new log entry
        logs.append(log_entry)
        
        # Write back to file
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def run_once(self):
        """
        Run one cycle of the orchestrator
        """
        self.logger.info("Starting orchestrator cycle")

        # Process items in Needs_Action
        needs_action_items = self.scan_needs_action()
        for item in needs_action_items:
            try:
                self.process_item(item)
            except Exception as e:
                self.logger.error(f"Error processing item {item}: {str(e)}")

        # Process approved items
        approved_items = self.scan_pending_approval()
        for item in approved_items:
            try:
                # Move approved items to Needs_Action for processing
                new_path = self.needs_action_dir / item.name
                item.rename(new_path)
                self.logger.info(f"Moved approved item to Needs_Action: {item.name}")
            except Exception as e:
                self.logger.error(f"Error moving approved item {item}: {str(e)}")

        # Process new items in Inbox
        inbox_items = self.scan_inbox()
        for item in inbox_items:
            try:
                # Move to Needs_Action for processing
                new_path = self.needs_action_dir / item.name
                item.rename(new_path)
                self.logger.info(f"Moved inbox item to Needs_Action: {item.name}")
            except Exception as e:
                self.logger.error(f"Error moving inbox item {item}: {str(e)}")

        # Update dashboard with recent activities
        self.update_dashboard()

        self.logger.info("Orchestrator cycle completed")

    def update_dashboard(self):
        """
        Update the Dashboard.md with recent activities
        """
        try:
            dashboard_path = self.vault_path / "Dashboard.md"
            
            # Count items in each folder
            inbox_count = len(list(self.inbox_dir.glob("*.md")))
            needs_action_count = len(list(self.needs_action_dir.glob("*.md")))
            pending_approval_count = len(list(self.pending_approval_dir.glob("*.md")))
            done_count = len(list(self.done_dir.glob("*.md")))
            
            # Get recent items processed
            recent_done = list(self.done_dir.glob("*.md"))[-5:] if list(self.done_dir.glob("*.md")) else []
            recent_done_names = [item.name for item in recent_done]
            
            # Create dashboard content
            dashboard_content = f"""# AI Employee Dashboard

## Executive Summary
Welcome to your AI Employee Dashboard. This is the central hub for monitoring your personal and business activities.

## Today's Date
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Active Tasks
- [ ] Review {inbox_count} inbox items
- [ ] Process {needs_action_count} pending tasks
- [ ] Handle {pending_approval_count} approval requests
- [ ] Update business metrics

## Recent Activity
"""
            
            if recent_done_names:
                for item in recent_done_names:
                    dashboard_content += f"- [{datetime.now().strftime('%H:%M')}] Processed: {item}\n"
            else:
                dashboard_content += "- [ ] No recent activity recorded\n"
                
            dashboard_content += f"""
## Pending Actions
- [ ] {inbox_count} items in Inbox
- [ ] {needs_action_count} items need action
- [ ] {pending_approval_count} items await approval

## Business Goals Progress
- [ ] Current goals not loaded

## System Status
- Inbox: {inbox_count} items
- Needs Action: {needs_action_count} items
- Pending Approval: {pending_approval_count} items
- Done: {done_count} items

## Alerts & Notifications
"""
            
            if inbox_count > 10:
                dashboard_content += f"- [!] High volume: {inbox_count} items in inbox\n"
            elif inbox_count > 0:
                dashboard_content += f"- [.] {inbox_count} new items to process\n"
            else:
                dashboard_content += "- [.] All clear - no new items\n"

            dashboard_content += f"""

---
_Last updated: {datetime.now().strftime('%Y-%m-%d')} at {datetime.now().strftime('%H:%M:%S')}_"""

            # Write to dashboard
            with open(dashboard_path, 'w', encoding='utf-8') as f:
                f.write(dashboard_content)
                
            self.logger.info("Dashboard updated successfully")
            
        except Exception as e:
            self.logger.error(f"Error updating dashboard: {str(e)}")
    
    def run_continuous(self, interval=60):
        """
        Run the orchestrator continuously with specified interval
        """
        self.running = True
        self.logger.info(f"Starting continuous orchestrator (interval: {interval}s)")
        
        while self.running:
            try:
                self.run_once()
                time.sleep(interval)
            except KeyboardInterrupt:
                self.logger.info("Keyboard interrupt received, stopping orchestrator")
                self.running = False
            except Exception as e:
                self.logger.error(f"Error in orchestrator loop: {str(e)}")
                time.sleep(interval)  # Wait before retrying
        
        self.logger.info("Orchestrator stopped")
    
    def stop(self):
        """
        Stop the continuous orchestrator
        """
        self.running = False
        self.logger.info("Orchestrator stop signal received")


def main():
    """
    Main function to run the AI Employee Orchestrator
    """
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <vault_path> [--continuous] [--interval SECONDS]")
        print("Example: python orchestrator.py ./AI_Employee_Vault --continuous --interval 30")
        return
    
    vault_path = sys.argv[1]
    continuous = '--continuous' in sys.argv
    interval_idx = sys.argv.index('--interval') if '--interval' in sys.argv else -1
    interval = int(sys.argv[interval_idx + 1]) if interval_idx > 0 and interval_idx + 1 < len(sys.argv) else 60
    
    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return
    
    orchestrator = AI_Employee_Orchestrator(vault_path)
    
    if continuous:
        print(f"Starting continuous orchestrator with {interval}s intervals...")
        print("Press Ctrl+C to stop")
        orchestrator.run_continuous(interval=interval)
    else:
        print("Running single orchestrator cycle...")
        orchestrator.run_once()
        print("Orchestrator cycle completed.")


if __name__ == "__main__":
    main()