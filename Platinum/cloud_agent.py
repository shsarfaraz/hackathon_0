"""
Cloud Agent for Platinum Tier AI Employee
Always-On Executive Assistant (Drafts Only)

Capabilities:
- Email triage and draft replies
- Social post drafts
- Accounting draft invoices
- NO WhatsApp (local only)
- NO Payments (local only)
- NO Final send (requires local approval)

Work Zones:
- /Inbox/
- /Needs_Action/Email/
- /Needs_Action/Social/
- /Needs_Action/Accounting/
- /In_Progress/Cloud/
- /Updates/
- /Signals/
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


class CloudAgent:
    """
    Cloud-based AI Agent for Platinum Tier
    Runs 24/7 on Cloud VM, handles draft-only tasks
    """
    
    def __init__(self, vault_path: str, config_path: str = None):
        """
        Initialize Cloud Agent
        
        Args:
            vault_path: Path to AI Employee Vault
            config_path: Path to cloud_agent_config.yaml
        """
        self.vault_path = Path(vault_path)
        self.config_path = config_path or 'cloud_agent_config.yaml'
        
        # Load configuration
        self.config = self.load_config()
        
        # Initialize claim manager
        self.claim_manager = None
        if ClaimManager:
            self.claim_manager = ClaimManager(str(vault_path), ClaimManager.AGENT_CLOUD)
        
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
            '/Inbox/',
            '/Needs_Action/Email/',
            '/Needs_Action/Social/',
            '/Needs_Action/Accounting/',
            '/In_Progress/Cloud/',
            '/Updates/',
            '/Signals/'
        ])
        
        # Ensure directories exist
        self.ensure_directories()
        
        self.logger.info("Cloud Agent initialized")
    
    def load_config(self) -> Dict[str, Any]:
        """Load cloud agent configuration"""
        config_file = Path(self.config_path)
        
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return yaml.safe_load(f)
            except Exception as e:
                print(f"Warning: Failed to load config: {str(e)}")
        
        # Default configuration
        return {
            'agent_name': 'Cloud Agent',
            'role': 'Executive Assistant (Drafts Only)',
            'capabilities': {
                'email_triage': True,
                'draft_replies': True,
                'social_post_drafts': True,
                'accounting_drafts': True,
                'invoice_generation': True
            },
            'restrictions': {
                'no_whatsapp': True,
                'no_payments': True,
                'no_final_send': True,
                'requires_approval_for': [
                    'all_emails',
                    'all_social_posts',
                    'all_invoices',
                    'all_payments'
                ]
            }
        }
    
    def setup_logging(self) -> logging.Logger:
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'cloud_agent_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger('CloudAgent')
    
    def ensure_directories(self):
        """Ensure all work zone directories exist"""
        dirs_to_create = [
            self.vault_path / 'Inbox',
            self.vault_path / 'Needs_Action' / 'Email',
            self.vault_path / 'Needs_Action' / 'Social',
            self.vault_path / 'Needs_Action' / 'Accounting',
            self.vault_path / 'In_Progress' / 'Cloud',
            self.vault_path / 'Updates',
            self.vault_path / 'Signals',
            self.vault_path / 'Pending_Approval'
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True, parents=True)
    
    def process_inbox(self):
        """Process items in Inbox"""
        inbox_dir = self.vault_path / 'Inbox'
        
        if not inbox_dir.exists():
            return
        
        for item in inbox_dir.glob('*.md'):
            try:
                self.logger.info(f"Processing inbox item: {item.name}")
                
                # Claim the task
                claimed_path = self.claim_manager.claim_task(item)
                
                if claimed_path:
                    # Process the claimed task
                    self.process_item(claimed_path)
                else:
                    self.logger.info(f"Task {item.name} already claimed by other agent")
                    
            except Exception as e:
                self.logger.error(f"Error processing inbox item {item.name}: {str(e)}")
    
    def process_needs_action(self):
        """Process items in Needs_Action directories"""
        categories = ['Email', 'Social', 'Accounting']
        
        for category in categories:
            na_dir = self.vault_path / 'Needs_Action' / category
            
            if not na_dir.exists():
                continue
            
            for item in na_dir.glob('*.md'):
                try:
                    self.logger.info(f"Processing {category} item: {item.name}")
                    
                    # Claim the task
                    claimed_path = self.claim_manager.claim_task(item)
                    
                    if claimed_path:
                        # Process based on category
                        if category == 'Email':
                            self.process_email(claimed_path)
                        elif category == 'Social':
                            self.process_social(claimed_path)
                        elif category == 'Accounting':
                            self.process_accounting(claimed_path)
                    else:
                        self.logger.info(f"Task {item.name} already claimed by other agent")
                        
                except Exception as e:
                    self.logger.error(f"Error processing {category} item {item.name}: {str(e)}")
    
    def process_email(self, file_path: Path):
        """
        Process email: triage and draft reply
        
        Args:
            file_path: Path to email file in In_Progress/Cloud/
        """
        self.logger.info(f"Processing email: {file_path.name}")
        
        # Read email content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            self.logger.error(f"Failed to read email {file_path.name}: {str(e)}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Parse frontmatter
        frontmatter = self.parse_frontmatter(content)
        
        if not frontmatter:
            self.logger.warning(f"No frontmatter found in {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Extract email details
        from_email = frontmatter.get('from', '')
        subject = frontmatter.get('subject', 'No Subject')
        email_body = self.extract_email_body(content)
        
        # Determine email type
        email_type = self.classify_email(email_body, subject)
        
        self.logger.info(f"Email classified as: {email_type}")
        
        # Generate draft reply
        draft_reply = self.generate_draft_reply(email_type, from_email, subject, email_body)
        
        # Create approval request
        approval_path = self.create_approval_request(
            file_path=file_path,
            action_type='email_draft',
            to=from_email,
            subject=f"Re: {subject}",
            body=draft_reply,
            email_type=email_type
        )
        
        if approval_path:
            self.logger.info(f"Created approval request: {approval_path.name}")
            
            # Write to Updates
            self.write_update(f"Drafted email reply to {from_email} (Subject: {subject})")
            
            # Release task
            self.claim_manager.release_task(file_path, success=True)
        else:
            self.logger.error(f"Failed to create approval request for {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
    
    def process_social(self, file_path: Path):
        """
        Process social media: draft post
        
        Args:
            file_path: Path to social media file in In_Progress/Cloud/
        """
        self.logger.info(f"Processing social media: {file_path.name}")
        
        # Read content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            self.logger.error(f"Failed to read social media file {file_path.name}: {str(e)}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Parse frontmatter
        frontmatter = self.parse_frontmatter(content)
        
        if not frontmatter:
            self.logger.warning(f"No frontmatter found in {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Extract post details
        platform = frontmatter.get('platform', 'linkedin')
        topic = frontmatter.get('topic', '')
        content_text = frontmatter.get('content', '')
        
        # Generate draft post
        draft_post = self.generate_social_post(platform, topic, content_text)
        
        # Create approval request
        approval_path = self.create_approval_request(
            file_path=file_path,
            action_type='social_post_draft',
            platform=platform,
            content=draft_post,
            hashtags=self.generate_hashtags(platform, topic)
        )
        
        if approval_path:
            self.logger.info(f"Created social post draft: {approval_path.name}")
            
            # Write to Updates
            self.write_update(f"Drafted {platform} post about {topic}")
            
            # Release task
            self.claim_manager.release_task(file_path, success=True)
        else:
            self.logger.error(f"Failed to create approval request for {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
    
    def process_accounting(self, file_path: Path):
        """
        Process accounting: draft invoice
        
        Args:
            file_path: Path to accounting file in In_Progress/Cloud/
        """
        self.logger.info(f"Processing accounting: {file_path.name}")
        
        # Read content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            self.logger.error(f"Failed to read accounting file {file_path.name}: {str(e)}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Parse frontmatter
        frontmatter = self.parse_frontmatter(content)
        
        if not frontmatter:
            self.logger.warning(f"No frontmatter found in {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
            return
        
        # Extract invoice details
        client_name = frontmatter.get('client', 'Unknown Client')
        client_email = frontmatter.get('email', '')
        amount = frontmatter.get('amount', '0')
        description = frontmatter.get('description', 'Services rendered')
        
        # Generate invoice number
        invoice_num = f"INV-2026-{abs(hash(file_path.name)) % 10000:04d}"
        
        # Create draft invoice
        invoice_content = self.create_draft_invoice(
            invoice_num=invoice_num,
            client_name=client_name,
            client_email=client_email,
            amount=amount,
            description=description
        )
        
        # Create approval request
        approval_path = self.create_approval_request(
            file_path=file_path,
            action_type='invoice_draft',
            invoice_number=invoice_num,
            client_name=client_name,
            client_email=client_email,
            amount=amount,
            description=description,
            invoice_content=invoice_content
        )
        
        if approval_path:
            self.logger.info(f"Created invoice draft: {approval_path.name}")
            
            # Write to Updates
            self.write_update(f"Drafted invoice {invoice_num} for {client_name} (Rs. {amount})")
            
            # Release task
            self.claim_manager.release_task(file_path, success=True)
        else:
            self.logger.error(f"Failed to create approval request for {file_path.name}")
            self.claim_manager.release_task(file_path, success=False)
    
    def classify_email(self, body: str, subject: str) -> str:
        """
        Classify email type
        
        Returns:
            One of: 'invoice_request', 'general_inquiry', 'urgent', 'spam', 'other'
        """
        body_lower = body.lower()
        subject_lower = subject.lower()
        
        # Check for invoice request
        if any(kw in body_lower for kw in ['invoice', 'bill', 'payment', 'rs ', 'rupees']):
            return 'invoice_request'
        
        # Check for urgent
        if any(kw in body_lower for kw in ['urgent', 'asap', 'emergency', 'immediate']):
            return 'urgent'
        
        # Check for spam
        if any(kw in body_lower for kw in ['lottery', 'winner', 'million dollars', 'nigerian prince']):
            return 'spam'
        
        # Check for general inquiry
        if any(kw in body_lower for kw in ['question', 'inquiry', 'information', 'help']):
            return 'general_inquiry'
        
        return 'other'
    
    def generate_draft_reply(self, email_type: str, from_email: str, subject: str, body: str) -> str:
        """
        Generate draft email reply
        
        Args:
            email_type: Type of email
            from_email: Sender's email
            subject: Email subject
            body: Email body
            
        Returns:
            Draft reply text
        """
        if email_type == 'invoice_request':
            # Extract amount if mentioned
            import re
            amount_match = re.search(r'(?:rs\.?\s*|inr\s*|rupees?\s*)(\d+(?:,\d{3})*(?:\.\d{2})?)', body.lower())
            amount = amount_match.group(1) if amount_match else 'TBD'
            
            invoice_num = f"INV-2026-{abs(hash(subject)) % 10000:04d}"
            
            return f"""Dear Sender,

Thank you for your email.

INVOICE
=======
Invoice Number: {invoice_num}
Date: {datetime.now().strftime('%d %B %Y')}
Amount: Rs. {amount}
Payment Terms: Due within 7 days

Please arrange payment at your earliest convenience.

Best regards,
AI Employee
"""
        
        elif email_type == 'urgent':
            return f"""Dear Sender,

Thank you for your urgent email.

We have received your message and will respond within 2 hours as per our service level agreement.

Your matter is important to us.

Best regards,
AI Employee
"""
        
        elif email_type == 'spam':
            return f"""[SPAM - DO NOT SEND]

This email has been classified as spam.
Recommended action: Delete or mark as spam.
"""
        
        else:
            return f"""Dear Sender,

Thank you for your email.

We have received your message and will respond within 24 hours.

Best regards,
AI Employee
"""
    
    def generate_social_post(self, platform: str, topic: str, content_text: str) -> str:
        """
        Generate social media post draft
        
        Args:
            platform: Social media platform
            topic: Post topic
            content_text: Base content
            
        Returns:
            Draft post text
        """
        if platform == 'linkedin':
            return f"""🚀 {topic}

{content_text}

#Professional #Business #Innovation
"""
        elif platform == 'twitter':
            return f"""{topic}

{content_text[:200]}

#Tech #Business
"""
        elif platform == 'facebook':
            return f"""📢 {topic}

{content_text}

Share this with your network!
"""
        else:
            return f"""{topic}

{content_text}
"""
    
    def generate_hashtags(self, platform: str, topic: str) -> list:
        """Generate hashtags for social post"""
        base_hashtags = ['#Business', '#Professional']
        
        if 'tech' in topic.lower():
            base_hashtags.extend(['#Technology', '#Innovation'])
        elif 'ai' in topic.lower():
            base_hashtags.extend(['#AI', '#MachineLearning', '#Automation'])
        elif 'business' in topic.lower():
            base_hashtags.extend(['#Entrepreneurship', '#Growth'])
        
        return base_hashtags
    
    def create_draft_invoice(self, invoice_num: str, client_name: str, client_email: str, 
                            amount: str, description: str) -> str:
        """
        Create draft invoice content
        
        Returns:
            Invoice markdown content
        """
        return f"""---
type: invoice
invoice_number: {invoice_num}
client_name: {client_name}
client_email: {client_email}
amount: {amount}
description: {description}
date: {datetime.now().strftime('%Y-%m-%d')}
status: draft
---

# INVOICE

**Invoice Number:** {invoice_num}
**Date:** {datetime.now().strftime('%d %B %Y')}

---

## Bill To:
{client_name}
{client_email}

---

## Description of Services:
{description}

---

## Amount Due:
**Rs. {amount}**

---

**Payment Terms:** Due within 7 days

---

*Thank you for your business!*
"""
    
    def create_approval_request(self, file_path: Path, action_type: str, **kwargs) -> Optional[Path]:
        """
        Create approval request file
        
        Args:
            file_path: Original file path
            action_type: Type of action
            **kwargs: Action-specific parameters
            
        Returns:
            Path to approval request file or None
        """
        pending_dir = self.vault_path / 'Pending_Approval'
        pending_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        approval_filename = f"{action_type.upper()}_{file_path.stem}_{timestamp}.md"
        approval_path = pending_dir / approval_filename
        
        # Build frontmatter
        frontmatter = {
            'type': 'approval_request',
            'action': action_type,
            'created_by': 'Cloud Agent',
            'created_at': datetime.now().isoformat(),
            'original_file': file_path.name,
            'status': 'pending'
        }
        
        # Add action-specific fields
        frontmatter.update(kwargs)
        
        # Remove invoice_content from frontmatter (it goes in body)
        invoice_content = frontmatter.pop('invoice_content', None)
        
        # Build content
        content = self.build_approval_content(frontmatter, invoice_content)
        
        try:
            with open(approval_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return approval_path
            
        except Exception as e:
            self.logger.error(f"Failed to create approval request: {str(e)}")
            return None
    
    def build_approval_content(self, frontmatter: dict, invoice_content: str = None) -> str:
        """Build approval request content"""
        action_type = frontmatter.get('action', 'unknown')
        
        if action_type == 'email_draft':
            return f"""---
type: {frontmatter.get('type')}
action: {frontmatter.get('action')}
to: {frontmatter.get('to')}
subject: {frontmatter.get('subject')}
created_by: {frontmatter.get('created_by')}
created_at: {frontmatter.get('created_at')}
status: pending
---

# Email Draft Approval

**To:** {frontmatter.get('to')}
**Subject:** {frontmatter.get('subject')}

---

## Draft Content:

{frontmatter.get('body', '')}

---

## To Approve:
Move this file to /Approved/ folder

## To Reject:
Move this file to /Rejected/ folder
"""
        
        elif action_type == 'social_post_draft':
            return f"""---
type: {frontmatter.get('type')}
action: {frontmatter.get('action')}
platform: {frontmatter.get('platform')}
hashtags: {frontmatter.get('hashtags', [])}
created_by: {frontmatter.get('created_by')}
created_at: {frontmatter.get('created_at')}
status: pending
---

# Social Media Post Draft

**Platform:** {frontmatter.get('platform')}

---

## Post Content:

{frontmatter.get('content', '')}

---

## Hashtags:
{', '.join(frontmatter.get('hashtags', []))}

---

## To Approve:
Move this file to /Approved/ folder

## To Reject:
Move this file to /Rejected/ folder
"""
        
        elif action_type == 'invoice_draft':
            return f"""---
type: {frontmatter.get('type')}
action: {frontmatter.get('action')}
invoice_number: {frontmatter.get('invoice_number')}
client_name: {frontmatter.get('client_name')}
client_email: {frontmatter.get('client_email')}
amount: {frontmatter.get('amount')}
created_by: {frontmatter.get('created_by')}
created_at: {frontmatter.get('created_at')}
status: pending
---

# Invoice Draft Approval

**Invoice Number:** {frontmatter.get('invoice_number')}
**Client:** {frontmatter.get('client_name')}
**Amount:** Rs. {frontmatter.get('amount')}

---

{invoice_content or 'See attached invoice details'}

---

## To Approve:
Move this file to /Approved/ folder

## To Reject:
Move this file to /Rejected/ folder
"""
        
        else:
            return f"""---
type: {frontmatter.get('type')}
action: {frontmatter.get('action')}
created_by: {frontmatter.get('created_by')}
created_at: {frontmatter.get('created_at')}
status: pending
---

# Approval Request

**Action:** {frontmatter.get('action')}

---

## Details:
{frontmatter}

---

## To Approve:
Move this file to /Approved/ folder

## To Reject:
Move this file to /Rejected/ folder
"""
    
    def write_update(self, message: str):
        """
        Write update to Updates directory
        
        Args:
            message: Update message
        """
        updates_dir = self.vault_path / 'Updates'
        updates_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        update_file = updates_dir / f"cloud_update_{timestamp}.md"
        
        content = f"""---
type: update
source: cloud_agent
timestamp: {datetime.now().isoformat()}
---

# Cloud Agent Update

{message}
"""
        
        try:
            with open(update_file, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            self.logger.error(f"Failed to write update: {str(e)}")
    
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
    
    def extract_email_body(self, content: str) -> str:
        """Extract email body from content"""
        # Find end of frontmatter
        end_frontmatter = content.find('---', 3)
        if end_frontmatter == -1:
            return content
        
        body = content[end_frontmatter + 3:].strip()
        
        # Remove markdown headers
        import re
        body = re.sub(r'^#+\s*', '', body, flags=re.MULTILINE)
        
        return body
    
    def run(self):
        """
        Main run loop for Cloud Agent
        Continuously processes tasks
        """
        self.logger.info("Starting Cloud Agent run loop")
        
        while True:
            try:
                # Process inbox
                self.process_inbox()
                
                # Process needs action
                self.process_needs_action()
                
                # Log status
                if self.claim_manager:
                    status = self.claim_manager.get_status_report()
                    self.logger.info(f"Cloud Agent Status: {json.dumps(status, indent=2)}")
                
                # Wait before next cycle
                time.sleep(60)  # Check every minute
                
            except KeyboardInterrupt:
                self.logger.info("Cloud Agent stopping (keyboard interrupt)")
                break
            except Exception as e:
                self.logger.error(f"Error in Cloud Agent run loop: {str(e)}")
                time.sleep(60)


# Main entry point
def main():
    """Start Cloud Agent"""
    vault_path = Path('./AI_Employee_Vault')
    
    agent = CloudAgent(str(vault_path))
    agent.run()


if __name__ == '__main__':
    main()
