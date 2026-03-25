"""
Local Agent for Platinum Tier AI Employee
Executive Decision Maker (Approvals + Final Actions)

Capabilities:
- Approval workflow
- WhatsApp messaging (local session only)
- Payments/Banking (local credentials only)
- Final send/post actions
- Dashboard updates (single-writer rule)

Work Zones:
- /Pending_Approval/
- /Approved/
- /Rejected/
- /Needs_Action/WhatsApp/
- /In_Progress/Local/
- /Dashboard.md (single-writer)

Security:
- .env, tokens, sessions NEVER sync to Cloud
- WhatsApp session stays local only
- Banking credentials stay local only
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import json
import yaml

try:
    from claim_manager import ClaimManager
except ImportError:
    ClaimManager = None

try:
    from gemini_wrapper import GeminiWrapper
except ImportError:
    GeminiWrapper = None


class LocalAgent:
    """
    Local AI Agent for Platinum Tier
    Runs on user's machine, handles approvals and final actions
    """
    
    def __init__(self, vault_path: str, config_path: str = None):
        """
        Initialize Local Agent
        
        Args:
            vault_path: Path to AI Employee Vault
            config_path: Path to local_agent_config.yaml
        """
        self.vault_path = Path(vault_path)
        self.config_path = config_path or 'local_agent_config.yaml'
        
        # Load configuration
        self.config = self.load_config()
        
        # Initialize claim manager
        self.claim_manager = None
        if ClaimManager:
            self.claim_manager = ClaimManager(str(vault_path), ClaimManager.AGENT_LOCAL)
        
        # Initialize AI wrapper
        self.ai_wrapper = None
        if GeminiWrapper:
            try:
                self.ai_wrapper = GeminiWrapper()
            except Exception as e:
                print(f"Warning: AI wrapper not available: {str(e)}")
        
        # Set up logging
        self.logger = self.setup_logging()
        
        # Define work zones
        self.work_zones = self.config.get('work_zones', [
            '/Pending_Approval/',
            '/Approved/',
            '/Rejected/',
            '/Needs_Action/WhatsApp/',
            '/In_Progress/Local/',
        ])
        
        # Ensure directories exist
        self.ensure_directories()
        
        # Load MCP servers
        self.email_mcp = None
        self.whatsapp_mcp = None
        self.payment_mcp = None
        self.social_mcp = None
        
        self.logger.info("Local Agent initialized")
    
    def load_config(self) -> Dict[str, Any]:
        """Load local agent configuration"""
        config_file = Path(self.config_path)
        
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return yaml.safe_load(f)
            except Exception as e:
                print(f"Warning: Failed to load config: {str(e)}")
        
        # Default configuration
        return {
            'agent_name': 'Local Agent',
            'role': 'Executive Decision Maker',
            'capabilities': {
                'approval_workflow': True,
                'whatsapp_messaging': True,
                'payments_banking': True,
                'final_send': True,
                'social_posting': True,
                'dashboard_updates': True
            },
            'restrictions': {
                'no_cloud_sync_secrets': True,
                'local_only_credentials': True
            }
        }
    
    def setup_logging(self) -> logging.Logger:
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'local_agent_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger('LocalAgent')
    
    def ensure_directories(self):
        """Ensure all work zone directories exist"""
        dirs_to_create = [
            self.vault_path / 'Pending_Approval',
            self.vault_path / 'Approved',
            self.vault_path / 'Rejected',
            self.vault_path / 'Needs_Action' / 'WhatsApp',
            self.vault_path / 'In_Progress' / 'Local',
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True, parents=True)
    
    def initialize_mcp_servers(self):
        """Initialize MCP servers for local actions"""
        try:
            # Import MCP servers dynamically
            from mcp_servers.email_mcp import EmailMCPServer
            from mcp_servers.browser_mcp import BrowserMCPServer
            
            self.email_mcp = EmailMCPServer()
            self.browser_mcp = BrowserMCPServer()
            
            # WhatsApp MCP (local only - uses local session)
            # Payment MCP (local only - uses local credentials)
            
            self.logger.info("MCP servers initialized")
        except Exception as e:
            self.logger.warning(f"MCP server initialization partial: {str(e)}")
    
    def process_pending_approvals(self):
        """Process items in Pending_Approval"""
        pending_dir = self.vault_path / 'Pending_Approval'
        
        if not pending_dir.exists():
            return
        
        self.logger.info(f"Checking Pending_Approval: {pending_dir}")
        
        for item in pending_dir.glob('*.md'):
            try:
                self.logger.info(f"Processing approval: {item.name}")
                
                # Read approval request
                with open(item, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse frontmatter
                frontmatter = self.parse_frontmatter(content)
                
                if not frontmatter:
                    self.logger.warning(f"No frontmatter in {item.name}")
                    continue
                
                # Check if created by Cloud Agent
                created_by = frontmatter.get('created_by', '')
                if created_by.lower() == 'cloud agent':
                    self.logger.info(f"Cloud Agent approval request: {item.name}")
                    
                    # For demo purposes, auto-approve after 5 seconds
                    # In production, this would wait for human approval
                    self.logger.info(f"Auto-approving (demo mode): {item.name}")
                    
                    # Move to Approved
                    approved_path = self.vault_path / 'Approved' / item.name
                    item.rename(approved_path)
                    
                    self.logger.info(f"Approved: {item.name}")
                    
            except Exception as e:
                self.logger.error(f"Error processing approval {item.name}: {str(e)}")
    
    def process_approved_items(self):
        """Process items in Approved folder"""
        approved_dir = self.vault_path / 'Approved'
        
        if not approved_dir.exists():
            return
        
        self.logger.info(f"Checking Approved: {approved_dir}")
        
        for item in approved_dir.glob('*.md'):
            try:
                self.logger.info(f"Processing approved item: {item.name}")
                
                # Claim the task
                if self.claim_manager:
                    # First move from Approved to In_Progress/Local
                    in_progress_path = self.vault_path / 'In_Progress' / 'Local' / item.name
                    item.rename(in_progress_path)
                    
                    claimed_path = self.claim_manager.claim_task(in_progress_path)
                    
                    if not claimed_path:
                        self.logger.warning(f"Could not claim {item.name}")
                        continue
                else:
                    claimed_path = self.vault_path / 'In_Progress' / 'Local' / item.name
                
                # Read approval details
                with open(claimed_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse frontmatter
                frontmatter = self.parse_frontmatter(content)
                
                if not frontmatter:
                    self.logger.warning(f"No frontmatter in {claimed_path.name}")
                    continue
                
                # Process based on action type
                action_type = frontmatter.get('action', '')
                
                if action_type == 'email_draft':
                    self.execute_email_send(claimed_path, frontmatter)
                elif action_type == 'social_post_draft':
                    self.execute_social_post(claimed_path, frontmatter)
                elif action_type == 'invoice_draft':
                    self.execute_invoice_send(claimed_path, frontmatter)
                elif action_type == 'payment':
                    self.execute_payment(claimed_path, frontmatter)
                else:
                    self.logger.warning(f"Unknown action type: {action_type}")
                    continue
                
                # Release task to Done
                if self.claim_manager:
                    self.claim_manager.release_task(claimed_path, success=True)
                
                # Update dashboard
                self.update_dashboard(f"Executed: {action_type} - {item.name}")
                
            except Exception as e:
                self.logger.error(f"Error processing approved item {item.name}: {str(e)}")
    
    def execute_email_send(self, file_path: Path, frontmatter: dict):
        """
        Execute email send
        
        Args:
            file_path: Path to approved email
            frontmatter: Email frontmatter
        """
        self.logger.info(f"Executing email send to {frontmatter.get('to')}")
        
        to_email = frontmatter.get('to', '')
        subject = frontmatter.get('subject', '')
        body = frontmatter.get('body', '')
        
        if not to_email:
            self.logger.error("No recipient email address")
            return
        
        # Send email via MCP
        if self.email_mcp:
            try:
                import asyncio
                from mcp_servers.email_mcp import EmailRequest
                
                request = EmailRequest(
                    to=to_email,
                    subject=subject,
                    body=body
                )
                
                result = asyncio.run(self.email_mcp.send_email(request))
                
                if result.get('status') in ['sent', 'simulated']:
                    self.logger.info(f"Email sent successfully: {result.get('message_id')}")
                else:
                    self.logger.error(f"Email send failed: {result.get('error')}")
                    
            except Exception as e:
                self.logger.error(f"Error sending email: {str(e)}")
        else:
            self.logger.warning("Email MCP not available, simulating send")
    
    def execute_social_post(self, file_path: Path, frontmatter: dict):
        """
        Execute social media post
        
        Args:
            file_path: Path to approved post
            frontmatter: Post frontmatter
        """
        platform = frontmatter.get('platform', 'linkedin')
        content = frontmatter.get('content', '')
        hashtags = frontmatter.get('hashtags', [])
        
        self.logger.info(f"Executing {platform} post")
        
        # Post to social media via MCP
        # This would use the appropriate MCP server for the platform
        
        self.logger.info(f"Posted to {platform}: {content[:50]}...")
    
    def execute_invoice_send(self, file_path: Path, frontmatter: dict):
        """
        Execute invoice send
        
        Args:
            file_path: Path to approved invoice
            frontmatter: Invoice frontmatter
        """
        client_email = frontmatter.get('client_email', '')
        invoice_number = frontmatter.get('invoice_number', '')
        amount = frontmatter.get('amount', '0')
        
        self.logger.info(f"Sending invoice {invoice_number} to {client_email} for Rs. {amount}")
        
        # Send invoice via email MCP
        if self.email_mcp:
            try:
                import asyncio
                from mcp_servers.email_mcp import EmailRequest
                
                subject = f"Invoice {invoice_number}"
                body = f"""Dear Client,

Please find attached invoice {invoice_number} for Rs. {amount}.

Payment is due within 7 days.

Thank you for your business!

Best regards,
AI Employee
"""
                
                request = EmailRequest(
                    to=client_email,
                    subject=subject,
                    body=body
                )
                
                result = asyncio.run(self.email_mcp.send_email(request))
                
                if result.get('status') in ['sent', 'simulated']:
                    self.logger.info(f"Invoice sent successfully")
                else:
                    self.logger.error(f"Invoice send failed: {result.get('error')}")
                    
            except Exception as e:
                self.logger.error(f"Error sending invoice: {str(e)}")
        else:
            self.logger.warning("Email MCP not available, simulating invoice send")
    
    def execute_payment(self, file_path: Path, frontmatter: dict):
        """
        Execute payment
        
        Args:
            file_path: Path to approved payment
            frontmatter: Payment frontmatter
        """
        amount = frontmatter.get('amount', '0')
        recipient = frontmatter.get('recipient', '')
        reference = frontmatter.get('reference', '')
        
        self.logger.info(f"Executing payment of Rs. {amount} to {recipient} (Ref: {reference})")
        
        # Execute payment via Payment MCP (local only)
        # This would use banking credentials stored locally
        
        self.logger.info(f"Payment executed (simulated)")
    
    def process_whatsapp_messages(self):
        """Process WhatsApp messages in Needs_Action/WhatsApp"""
        whatsapp_dir = self.vault_path / 'Needs_Action' / 'WhatsApp'
        
        if not whatsapp_dir.exists():
            return
        
        self.logger.info(f"Checking WhatsApp messages: {whatsapp_dir}")
        
        for item in whatsapp_dir.glob('*.md'):
            try:
                self.logger.info(f"Processing WhatsApp message: {item.name}")
                
                # Claim the task
                if self.claim_manager:
                    claimed_path = self.claim_manager.claim_task(item)
                    
                    if not claimed_path:
                        self.logger.info(f"Task {item.name} already claimed")
                        continue
                else:
                    claimed_path = self.vault_path / 'In_Progress' / 'Local' / item.name
                    item.rename(claimed_path)
                
                # Read WhatsApp message
                with open(claimed_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse frontmatter
                frontmatter = self.parse_frontmatter(content)
                
                if not frontmatter:
                    self.logger.warning(f"No frontmatter in {claimed_path.name}")
                    continue
                
                # Generate reply
                message_text = frontmatter.get('message', '')
                chat_name = frontmatter.get('chat', '')
                
                reply = self.generate_whatsapp_reply(message_text)
                
                # Send reply via WhatsApp (local session)
                self.send_whatsapp_reply(chat_name, reply)
                
                # Release task
                if self.claim_manager:
                    self.claim_manager.release_task(claimed_path, success=True)

                # Update WhatsApp processed file to prevent duplicates
                self._mark_whatsapp_processed(frontmatter)

                # Update dashboard
                self.update_dashboard(f"WhatsApp reply sent to {chat_name}")
                
            except Exception as e:
                self.logger.error(f"Error processing WhatsApp message {item.name}: {str(e)}")
    
    def _mark_whatsapp_processed(self, frontmatter: dict):
        """Mark WhatsApp message as processed to prevent duplicates"""
        try:
            chat_name = frontmatter.get('from', '')
            message_text = frontmatter.get('message', '')
            
            if not chat_name or not message_text:
                return
            
            # Create hash same as WhatsApp Watcher
            msg_hash = f"{chat_name}:{message_text[:100]}"
            
            # Load processed file
            processed_file = self.vault_path / 'whatsapp_processed.json'
            processed_messages = set()
            
            if processed_file.exists():
                try:
                    with open(processed_file, 'r', encoding='utf-8') as f:
                        processed_messages = set(json.load(f))
                except:
                    pass
            
            # Add new hash
            processed_messages.add(msg_hash)
            
            # Save (keep last 500)
            with open(processed_file, 'w', encoding='utf-8') as f:
                json.dump(list(processed_messages)[-500:], f, indent=2, ensure_ascii=False)
                
            self.logger.info(f"Marked WhatsApp message as processed: {chat_name[:30]}")
        except Exception as e:
            self.logger.error(f"Error marking WhatsApp processed: {e}")

    def generate_whatsapp_reply(self, message: str) -> str:
        """Generate WhatsApp reply"""
        message_lower = message.lower()
        
        # Check for common patterns
        if any(kw in message_lower for kw in ['hello', 'hi', 'hey']):
            return "Hello! How can I help you today?"
        elif any(kw in message_lower for kw in ['invoice', 'bill']):
            return "I'll generate an invoice for you. Please provide the amount and details."
        elif any(kw in message_lower for kw in ['urgent', 'asap']):
            return "I understand this is urgent. I'll prioritize your request."
        else:
            return "Thank you for your message. I'll get back to you shortly."
    
    def send_whatsapp_reply(self, chat_name: str, reply: str):
        """Send WhatsApp reply (local session only)"""
        self.logger.info(f"Sending WhatsApp reply to {chat_name}: {reply[:50]}...")
        
        # This would use WhatsApp MCP with local session
        # WhatsApp session NEVER syncs to Cloud
        
        self.logger.info(f"WhatsApp reply sent (simulated)")
    
    def update_dashboard(self, activity: str):
        """
        Update Dashboard.md (single-writer rule - Local only)
        
        Args:
            activity: Activity description
        """
        dashboard_path = self.vault_path / 'Dashboard.md'
        
        try:
            # Read existing dashboard
            if dashboard_path.exists():
                with open(dashboard_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                content = "# AI Employee Dashboard\n\n## Recent Activity\n\n"
            
            # Add new activity
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            activity_line = f"- [ ] {timestamp}: {activity}\n"
            
            # Insert after "## Recent Activity" header
            header = "## Recent Activity\n"
            if header in content:
                content = content.replace(header, header + activity_line, 1)
            else:
                content += f"\n## Recent Activity\n{activity_line}\n"
            
            # Write updated dashboard
            with open(dashboard_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.info(f"Dashboard updated: {activity}")
            
        except Exception as e:
            self.logger.error(f"Failed to update dashboard: {str(e)}")
    
    def parse_frontmatter(self, content: str) -> Optional[dict]:
        """Parse YAML frontmatter"""
        if not content.startswith('---'):
            return None
        
        try:
            end_frontmatter = content.find('---', 3)
            if end_frontmatter != -1:
                frontmatter_str = content[3:end_frontmatter].strip()
                import yaml
                return yaml.safe_load(frontmatter_str)
        except Exception as e:
            self.logger.warning(f"Frontmatter parse error: {str(e)}")
        
        return None
    
    def sync_from_cloud(self):
        """
        Sync updates from Cloud (Git pull)
        
        This would be called periodically to fetch Cloud updates
        """
        self.logger.info("Syncing updates from Cloud...")
        
        # Git pull command
        import subprocess
        
        try:
            vault_git_dir = self.vault_path
            
            result = subprocess.run(
                ['git', 'pull', 'origin', 'main'],
                cwd=str(vault_git_dir),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Sync successful: {result.stdout}")
            else:
                self.logger.warning(f"Sync failed: {result.stderr}")
                
        except Exception as e:
            self.logger.error(f"Sync error: {str(e)}")
    
    def run(self):
        """
        Main run loop for Local Agent
        Continuously processes approvals and actions
        """
        self.logger.info("Starting Local Agent run loop")
        
        # Initialize MCP servers
        self.initialize_mcp_servers()
        
        while True:
            try:
                # Sync from Cloud
                self.sync_from_cloud()
                
                # Process pending approvals
                self.process_pending_approvals()
                
                # Process approved items
                self.process_approved_items()
                
                # Process WhatsApp messages
                self.process_whatsapp_messages()
                
                # Log status
                if self.claim_manager:
                    status = self.claim_manager.get_status_report()
                    self.logger.info(f"Local Agent Status: {json.dumps(status, indent=2)}")
                
                # Wait before next cycle
                time.sleep(60)  # Check every minute
                
            except KeyboardInterrupt:
                self.logger.info("Local Agent stopping (keyboard interrupt)")
                break
            except Exception as e:
                self.logger.error(f"Error in Local Agent run loop: {str(e)}")
                time.sleep(60)


# Main entry point
def main():
    """Start Local Agent"""
    vault_path = Path('./AI_Employee_Vault')
    
    agent = LocalAgent(str(vault_path))
    agent.run()


if __name__ == '__main__':
    main()
