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
import yaml
import asyncio
from dotenv import load_dotenv

# Add current directory to path for MCP servers import
script_dir = Path(__file__).parent.resolve()
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))


class AI_Employee_Orchestrator:
    """
    Main orchestrator for the AI Employee system
    Coordinates watchers, skills, MCP servers, and file management
    """

    def __init__(self, vault_path):
        # Load environment variables
        load_dotenv()
        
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
        self.plans_dir = self.vault_path / "Plans"
        self.linkedin_posts_dir = self.vault_path / "LinkedIn_Posts"

        # Create directories if they don't exist
        self.ensure_directories()

        # Initialize Gemini wrapper for Claude-like functionality
        self.gemini_wrapper = self.initialize_gemini_wrapper()

        # Initialize MCP servers
        self.email_mcp = None
        self.browser_mcp = None
        self.mcp_initialized = False

        self.logger.info("AI Employee Orchestrator initialized")

    def initialize_gemini_wrapper(self):
        """
        Initialize the Gemini wrapper if API key is available
        """
        try:
            from gemini_wrapper import GeminiWrapper
            return GeminiWrapper()
        except ImportError:
            self.logger.warning("Gemini wrapper not found - some AI functionality will be limited")
            return None
        except Exception as e:
            self.logger.warning(f"Gemini wrapper initialization failed: {str(e)} - some AI functionality will be limited")
            return None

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
            self.skills_dir,
            self.plans_dir,
            self.linkedin_posts_dir
        ]

        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {dir_path}")

    def initialize_mcp_servers(self):
        """
        Initialize MCP servers for external actions
        """
        if not self.mcp_initialized:
            try:
                # Dynamically import MCP servers to avoid circular imports
                from mcp_servers.email_mcp import EmailMCPServer
                from mcp_servers.browser_mcp import BrowserMCPServer
                
                self.email_mcp = EmailMCPServer()
                asyncio.run(self.email_mcp.initialize())
                
                # Only try to initialize browser MCP if Playwright is working
                try:
                    self.browser_mcp = BrowserMCPServer()
                    asyncio.run(self.browser_mcp.initialize())
                except Exception as browser_error:
                    self.logger.warning(f"Browser MCP server failed to initialize: {str(browser_error)}. Continuing with email MCP only.")
                    self.browser_mcp = None
                
                self.mcp_initialized = True
                self.logger.info("MCP servers initialized successfully (email MCP active, browser MCP may be limited)")
            except ImportError as e:
                self.logger.error(f"MCP server import error: {str(e)}")
            except Exception as e:
                self.logger.error(f"Failed to initialize MCP servers: {str(e)}")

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
        Scan the Approved folder for items that need processing
        """
        approved_items = []

        if self.approved_dir.exists():
            for item in self.approved_dir.rglob('*.md'):
                if item.is_file() and item.suffix.lower() == '.md':
                    approved_items.append(item)

        return approved_items

    def process_approved_email(self, item_path):
        """
        Process an approved email by sending it via MCP
        """
        self.logger.info(f"Processing approved email: {item_path.name}")

        # Read the email content
        try:
            with open(item_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(item_path, 'r', encoding='latin-1') as f:
                content = f.read()

        # Parse frontmatter
        frontmatter = self.parse_frontmatter(content)
        
        # Handle case where frontmatter parsing failed
        if frontmatter is None:
            self.logger.error(f"Failed to parse frontmatter for {item_path.name}")
            # Try to extract basic info from content
            frontmatter = {}

        # Extract email details
        from_email = frontmatter.get('from', '')  # Original sender
        subject = frontmatter.get('subject', 'No Subject')
        
        # IMPORTANT: Reply to the sender (From), not to yourself (To)
        reply_to_email = from_email

        # Extract email body from content (after frontmatter)
        body_start = content.find('## Email Content')
        if body_start == -1:
            body_start = content.find('# Email Content')
        if body_start == -1:
            body_start = content.find('## Suggested Actions')

        if body_start != -1:
            # Find the end of the content section
            body_end = content.find('##', body_start + 1)
            if body_end == -1:
                body_end = len(content)
            body = content[body_start:body_end].strip()
            # Remove section headers
            body = body.replace('## Email Content', '').replace('# Email Content', '').strip()
        else:
            body = f"Please see the original email: {subject}"

        # Check if this is an invoice request
        is_invoice_request = any(keyword in body.lower() for keyword in
                                  ['invoice', 'bill', 'payment', 'rs ', 'rs.', 'rupees', 'amount'])

        # Create a reply subject
        if not subject.lower().startswith('re:'):
            reply_subject = f"Re: {subject}"
        else:
            reply_subject = subject

        # Generate invoice response if it's an invoice request (WITHOUT AI - using template)
        if is_invoice_request:
            # Extract amount from email body OR subject
            import re
            
            # Try to find amount in body first
            amount_match = re.search(r'(?:rs\.?\s*|inr\s*|rupees?\s*)(\d+(?:,\d{3})*(?:\.\d{2})?)', body.lower())
            if not amount_match:
                amount_match = re.search(r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:rs|inr|rupees?)', body.lower())
            
            # If not in body, try subject
            if not amount_match:
                amount_match = re.search(r'(?:rs\.?\s*|inr\s*|rupees?\s*)(\d+(?:,\d{3})*(?:\.\d{2})?)', subject.lower())
            if not amount_match:
                amount_match = re.search(r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:/=|rs|inr|rupees?)', subject.lower())
            
            # If still not found, try to find any number with /= pattern (like "8700/=")
            if not amount_match:
                amount_match = re.search(r'(\d+)\s*/=', subject)
            
            amount = amount_match.group(1).replace(',', '') if amount_match else 'TBD'
            invoice_num = f"INV-2026-{abs(hash(subject)) % 10000:04d}"

            reply_body = f"""Dear Sender,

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
            self.logger.info(f"Generated invoice for Rs. {amount}")
        else:
            # Standard reply for non-invoice emails
            reply_body = f"""Dear Sender,

Thank you for your email.

{body}

Best regards,
AI Employee
"""

        self.logger.info(f"Sending email reply to: {reply_to_email}")
        self.logger.info(f"Subject: {reply_subject}")

        # Send email via MCP if available
        if self.email_mcp:
            try:
                import asyncio
                from mcp_servers.email_mcp import EmailRequest

                # Create email request - reply to the original sender
                request = EmailRequest(
                    to=reply_to_email.split('<')[1].strip('>') if '<' in reply_to_email else reply_to_email,
                    subject=reply_subject,
                    body=reply_body
                )

                # Send email
                result = asyncio.run(self.email_mcp.send_email(request))

                if result.get('status') in ['sent', 'simulated']:
                    self.logger.info(f"Email sent successfully: {result.get('message_id')}")

                    # Move to Done
                    done_path = self.done_dir / item_path.name
                    item_path.rename(done_path)
                    self.logger.info(f"Approved email moved to Done: {item_path.name}")

                    # Update dashboard - extract sender name
                    sender_name = reply_to_email.split('<')[0].strip() if '<' in reply_to_email else reply_to_email
                    activity = f"Sent email reply to {sender_name}"
                    self.update_dashboard_with_text(activity)
                else:
                    self.logger.error(f"Failed to send email: {result.get('error', 'Unknown error')}")
            except Exception as e:
                self.logger.error(f"Error sending email: {str(e)}")
                # Still move to Done to prevent infinite loop
                done_path = self.done_dir / item_path.name
                try:
                    item_path.rename(done_path)
                except:
                    pass
        else:
            self.logger.warning("Email MCP not available, moving to Done")
            # Move to Done even without sending
            done_path = self.done_dir / item_path.name
            item_path.rename(done_path)
            self.logger.info(f"Approved email moved to Done (not sent): {item_path.name}")

    def process_approved_whatsapp(self, item_path):
        """
        Process an approved WhatsApp message by sending reply via WhatsApp Web
        """
        self.logger.info(f"Processing approved WhatsApp: {item_path.name}")

        # Read the WhatsApp message content
        try:
            with open(item_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(item_path, 'r', encoding='latin-1') as f:
                content = f.read()

        # Parse frontmatter
        frontmatter = self.parse_frontmatter(content)
        if frontmatter is None:
            frontmatter = {}

        # Extract WhatsApp details
        from_contact = frontmatter.get('from', 'Unknown')
        original_message = ''
        
        # Extract message content
        if '## Message' in content:
            msg_start = content.find('## Message') + len('## Message')
            msg_end = content.find('##', msg_start)
            if msg_end == -1:
                msg_end = len(content)
            original_message = content[msg_start:msg_end].strip()

        # Generate a simple acknowledgment reply
        reply_message = f"""Thank you for your message.

We have received your message and will respond shortly.

Original: {original_message[:200]}

Best regards,
AI Employee"""

        self.logger.info(f"WhatsApp reply prepared for: {from_contact}")

        # For now, move to Done (actual WhatsApp sending requires browser automation)
        # In future, this would integrate with WhatsApp MCP or Playwright
        done_path = self.done_dir / item_path.name
        try:
            item_path.rename(done_path)
            self.logger.info(f"WhatsApp message moved to Done: {item_path.name}")
            
            # Update dashboard
            self.update_dashboard_with_text(f"Processed WhatsApp from {from_contact}")
        except Exception as e:
            self.logger.error(f"Error moving WhatsApp to Done: {str(e)}")

    def generate_invoice_response(self, email_body, subject, from_email):
        """
        Generate a professional invoice response using AI
        """
        if not self.gemini_wrapper:
            return f"""Dear Sender,

Thank you for your email regarding: {subject}

We acknowledge your invoice request and will process it shortly.

Best regards,
AI Employee
"""

        # Extract amount from email if mentioned
        amount = "to be determined"
        import re
        amount_match = re.search(r'rs\.?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)|\b(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:rupees|rs|inr)\b', 
                                 email_body.lower())
        if amount_match:
            amount = amount_match.group(1) or amount_match.group(2)
            # Remove commas
            amount = amount.replace(',', '')

        # Create prompt for AI to generate invoice
        prompt = f"""
You are an AI Employee generating a professional invoice response.

Original Email Subject: {subject}
From: {from_email}
Email Content: {email_body}
Amount Mentioned: Rs. {amount}

Generate a professional email response that includes:
1. A polite acknowledgment of the invoice request
2. A simple text-based invoice format with:
   - Invoice Number (use format: INV-2026-XXXX where XXXX is random 4 digits)
   - Date (today's date: 19 February 2026)
   - Amount: Rs. {amount}
   - Payment terms: Due within 7 days
3. Professional closing

Keep it concise and professional. Do not include markdown formatting in the response.
"""

        try:
            # Call Gemini to generate invoice response
            result = self.gemini_wrapper.call_claude_equivalent(prompt)
            
            if result.get('status') == 'success':
                response = result.get('content', '')
                return f"""Dear Sender,

Thank you for your email.

{response}

Best regards,
AI Employee
"""
        except Exception as e:
            self.logger.error(f"Error generating invoice with AI: {str(e)}")

        # Fallback if AI fails
        return f"""Dear Sender,

Thank you for your email regarding: {subject}

INVOICE
-------
Invoice Number: INV-2026-{hash(subject) % 10000:04d}
Date: 19 February 2026
Amount: Rs. {amount}
Payment Terms: Due within 7 days

Please arrange payment at your earliest convenience.

Best regards,
AI Employee
"""

    def scan_rejected_items(self):
        """
        Scan the Rejected folder for items to process
        """
        rejected_items = []

        if self.rejected_dir.exists():
            for item in self.rejected_dir.iterdir():
                if item.is_file() and item.suffix.lower() == '.md':
                    rejected_items.append(item)

        return rejected_items

    def process_item(self, item_path):
        """
        Process a single item using appropriate skills
        """
        self.logger.info(f"Processing item: {item_path.name}")

        # Determine what type of processing is needed based on content
        try:
            with open(item_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError as ue:
            # Try with different encoding
            self.logger.warning(f"UTF-8 decode failed for {item_path.name}, trying latin-1")
            try:
                with open(item_path, 'r', encoding='latin-1') as f:
                    content = f.read()
            except Exception as e:
                self.logger.error(f"Could not read file {item_path.name}: {str(e)}")
                return {"status": "error", "error": "Unicode decode failed"}
        
        # Parse YAML frontmatter if present
        frontmatter = self.parse_frontmatter(content)

        # Route based on item type and content
        if frontmatter and frontmatter.get('type') == 'email':
            result = self.handle_email_item(item_path, frontmatter, content)
        elif frontmatter and frontmatter.get('type') == 'whatsapp_message':
            result = self.handle_whatsapp_item(item_path, frontmatter)
        elif frontmatter and frontmatter.get('type') == 'linkedin_post_approval':
            result = self.handle_linkedin_approval(item_path, frontmatter)
        elif frontmatter and frontmatter.get('type') == 'approval_request':
            result = self.handle_approval_request(item_path, frontmatter)
        elif frontmatter and frontmatter.get('type') == 'file_drop':
            result = self.handle_file_drop(item_path, frontmatter)
        else:
            # For complex tasks, create a plan and use Ralph Wiggum loop
            if self.requires_complex_processing(content):
                result = self.initiate_complex_task_processing(item_path, frontmatter)
            else:
                result = self.execute_skill('Manage_Tasks', {
                    'task_file': str(item_path),
                    'destination': 'done'
                })

        # If this was a file drop metadata file, move the original file first
        if frontmatter and frontmatter.get('type') == 'file_drop':
            original_path_str = frontmatter.get('original_path', '')
            if original_path_str:
                original_file = Path(original_path_str)
                if original_file.exists():
                    # Move original file to Done folder
                    done_original_path = self.done_dir / original_file.name
                    try:
                        original_file.rename(done_original_path)
                        self.logger.info(f"Original file moved to Done: {original_file.name}")
                    except Exception as e:
                        self.logger.error(f"Could not move original file {original_file.name}: {str(e)}")

        # Move processed item to Done folder if not already moved
        if item_path.exists():
            done_path = self.done_dir / item_path.name
            
            # Check if file already exists in Done folder
            if done_path.exists():
                self.logger.info(f"Item already in Done: {item_path.name}")
                # Delete the duplicate from Needs_Action
                try:
                    item_path.unlink()
                    self.logger.info(f"Removed duplicate: {item_path.name}")
                except Exception as e:
                    self.logger.warning(f"Could not remove duplicate {item_path.name}: {str(e)}")
            else:
                try:
                    item_path.rename(done_path)
                    self.logger.info(f"Item processed and moved to Done: {item_path.name}")

                    # Update dashboard with the processed item
                    try:
                        # Extract file name and size for dashboard update
                        file_size = done_path.stat().st_size
                        self.update_dashboard_with_file_info(item_path.name, file_size)
                    except Exception as e:
                        self.logger.error(f"Error updating dashboard for {item_path.name}: {str(e)}")
                except Exception as move_error:
                    self.logger.error(f"Could not move file to Done: {str(move_error)}")

        return result

    def requires_complex_processing(self, content):
        """
        Determine if an item requires complex processing (multi-step tasks)
        """
        # Check for keywords that indicate complex processing is needed
        complex_indicators = [
            'complex', 'multi-step', 'multiple actions', 'planning required',
            'strategy', 'analysis', 'research', 'investigation', 'follow-up needed',
            'requires planning', 'detailed response', 'comprehensive', 'in-depth'
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in complex_indicators)

    def initiate_complex_task_processing(self, item_path, frontmatter):
        """
        Initiate complex task processing with plan creation and Ralph Wiggum loop
        """
        # Create a plan for the complex task
        plan_path = self.create_complex_task_plan(item_path, frontmatter)
        
        # Move the original item to a temporary processing folder
        processing_dir = self.vault_path / "Processing"
        processing_dir.mkdir(exist_ok=True)
        processing_path = processing_dir / item_path.name
        item_path.rename(processing_path)
        
        # Start Ralph Wiggum loop to process the plan
        self.start_ralph_wiggum_for_plan(plan_path, processing_path)
        
        return {
            "status": "complex_processing_initiated",
            "plan": str(plan_path),
            "item": str(processing_path)
        }

    def create_complex_task_plan(self, item_path, frontmatter):
        """
        Create a detailed plan for complex task processing
        """
        # Read the original item content
        with open(item_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        plan_content = f"""---
created: {datetime.now().isoformat()}
status: planned
original_item: {item_path.name}
type: complex_task_plan
---

# Complex Task Plan

## Original Item
- File: {item_path.name}
- Type: {frontmatter.get('type', 'unknown') if frontmatter else 'unknown'}
- Priority: {frontmatter.get('priority', 'medium') if frontmatter else 'medium'}

## Task Overview
{original_content[:500]}  # First 500 chars of original content

## Required Actions
- [ ] Analyze task requirements in detail
- [ ] Break down into smaller subtasks
- [ ] Execute each subtask systematically
- [ ] Verify completion of each step
- [ ] Update status as progress is made
- [ ] Move original item to Done when complete

## Subtasks
- [ ] Subtask 1: Initial analysis
- [ ] Subtask 2: Research and preparation  
- [ ] Subtask 3: Execution phase
- [ ] Subtask 4: Verification and validation
- [ ] Subtask 5: Finalization and cleanup

## Progress Tracking
- [ ] Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- [ ] Awaiting detailed breakdown...

## Success Criteria
- All subtasks marked as complete
- Original item properly processed
- Dashboard updated with results
- Any required follow-ups initiated
"""

        plan_filename = f"COMPLEX_PLAN_{int(datetime.now().timestamp())}_{item_path.stem}.md"
        plan_path = self.plans_dir / plan_filename
        plan_path.write_text(plan_content)

        self.logger.info(f"Created complex task plan: {plan_path.name}")
        return plan_path

    def start_ralph_wiggum_for_plan(self, plan_path, original_item_path):
        """
        Start Ralph Wiggum loop to process a complex task plan
        """
        try:
            # Import the Ralph Wiggum loop module
            from ralph_wiggum_loop import RalphWiggumLoop
            
            # Create and run the Ralph Wiggum loop for this specific plan
            ralph_loop = RalphWiggumLoop(str(self.vault_path), max_iterations=5)
            
            # Create a specific prompt for this plan
            prompt = f"""
Process the complex task plan located at: {plan_path.name}
Original item to process: {original_item_path.name}

Follow the plan step by step, updating the plan file as you complete each task.
Mark items as complete when finished.
Continue until all tasks in the plan are completed or the original item is processed.
"""
            
            # Run the loop for this specific task
            ralph_loop.run()
            
        except ImportError:
            self.logger.warning("Ralph Wiggum loop module not found, creating plan file for manual processing")
            # If the module isn't available, at least we created the plan
            pass
        except Exception as e:
            self.logger.error(f"Error starting Ralph Wiggum loop: {str(e)}")

    def parse_frontmatter(self, content):
        """
        Parse YAML frontmatter from markdown content
        """
        if content.startswith('---'):
            try:
                end_frontmatter = content.find('---', 3)
                if end_frontmatter != -1:
                    frontmatter_str = content[3:end_frontmatter].strip()
                    return yaml.safe_load(frontmatter_str)
            except Exception as e:
                self.logger.warning(f"YAML parse error: {str(e)[:100]}")
                # Fallback: manually extract key fields
                frontmatter = {}
                for line in content[3:].split('\n'):
                    if line.strip() == '---':
                        break
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            frontmatter[key] = value
                if frontmatter:
                    self.logger.info(f"Extracted frontmatter manually: {list(frontmatter.keys())}")
                    return frontmatter
        return None

    def handle_email_item(self, item_path, frontmatter, content=None):
        """
        Handle email items with approval workflow
        """
        # Create a plan for the email response
        plan_path = self.create_email_response_plan(item_path, frontmatter)

        # Check if the email requires approval based on Company Handbook rules
        # Pass content for keyword-based approval check
        requires_approval = self.check_approval_requirements(frontmatter, content)

        if requires_approval:
            # Move to Pending Approval
            approval_path = self.pending_approval_dir / f"EMAIL_APPROVAL_{item_path.name}"
            item_path.rename(approval_path)
            self.logger.info(f"Email requires approval: {approval_path.name}")
            return {"status": "moved_to_approval", "file": str(approval_path)}
        else:
            # Process directly
            return self.execute_skill('Process_Email', {'email_file': str(item_path)})

    def handle_whatsapp_item(self, item_path, frontmatter):
        """
        Handle WhatsApp message items
        """
        # Create a plan for the WhatsApp response
        plan_path = self.create_whatsapp_response_plan(item_path, frontmatter)
        
        # Check if the message requires approval
        requires_approval = self.check_approval_requirements(frontmatter)
        
        if requires_approval:
            # Move to Pending Approval
            approval_path = self.pending_approval_dir / f"WHATSAPP_APPROVAL_{item_path.name}"
            item_path.rename(approval_path)
            self.logger.info(f"WhatsApp message requires approval: {approval_path.name}")
            return {"status": "moved_to_approval", "file": str(approval_path)}
        else:
            # Process directly
            return self.execute_skill('Process_WhatsApp', {'message_file': str(item_path)})

    def handle_linkedin_approval(self, item_path, frontmatter):
        """
        Handle LinkedIn post approval items
        """
        # Check if the file has been moved to Approved folder
        original_file = frontmatter.get('original_file', '')
        if original_file:
            # Find the original post file in LinkedIn_Posts
            original_path = self.linkedin_posts_dir / original_file
            if original_path.exists():
                # Publish the LinkedIn post
                result = self.publish_linkedin_post(original_path)
                return result
            else:
                # If original file doesn't exist in LinkedIn_Posts, check if it exists in other locations
                # This handles the case where the original file might have already been moved
                self.logger.info(f"Original LinkedIn post file not found: {original_file}")
        
        return {"status": "processed", "action": "linkedin_approval"}

    def publish_linkedin_post(self, post_path):
        """
        Publish a LinkedIn post (simulated)
        """
        # In a real implementation, this would use LinkedIn API
        # For now, we'll simulate the action and log it
        
        with open(post_path, 'r') as f:
            content = f.read()
        
        self.logger.info(f"Publishing LinkedIn post: {post_path.name}")
        
        # Update dashboard with LinkedIn post information
        self.update_dashboard_with_linkedin_post(post_path.name)
        
        # Move the published post to Done
        done_path = self.done_dir / f"PUBLISHED_{post_path.name}"
        post_path.rename(done_path)
        
        return {"status": "published", "post": str(done_path)}

    def update_dashboard_with_linkedin_post(self, post_name):
        """
        Update the dashboard with LinkedIn post information
        """
        dashboard_path = self.vault_path / "Dashboard.md"
        
        if dashboard_path.exists():
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Update recent activity section
            import re
            recent_activity_pattern = r"(## Recent Activity\n(?:- \[.+\] .*\n?)*)"
            match = re.search(recent_activity_pattern, content)
            
            if match:
                current_activities = match.group(1)
                new_activity = f"- [ ] LinkedIn post published: {post_name}\n"
                
                # Check if this activity already exists
                if new_activity.strip() not in current_activities:
                    updated_activities = current_activities.rstrip() + f"\n{new_activity}"
                    content = content.replace(current_activities, updated_activities)
                    
                    with open(dashboard_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    self.logger.info(f"Dashboard updated with LinkedIn post: {post_name}")

    def handle_approval_request(self, item_path, frontmatter):
        """
        Handle generic approval requests
        """
        action_type = frontmatter.get('action', 'unknown')
        amount = frontmatter.get('amount', 0)
        
        # For payments, check if they exceed threshold
        if action_type == 'payment' and amount > 100:  # Threshold from Company Handbook
            # Move to Pending Approval
            approval_path = self.pending_approval_dir / f"PAYMENT_APPROVAL_{item_path.name}"
            item_path.rename(approval_path)
            self.logger.info(f"Payment requires approval: {approval_path.name}")
            return {"status": "moved_to_approval", "file": str(approval_path)}
        
        return {"status": "processed", "action": action_type}

    def handle_file_drop(self, item_path, frontmatter):
        """
        Handle file drop items
        """
        # For file drops, we just need to process and move to done
        # The actual file movement is handled in process_item
        original_name = frontmatter.get('original_name', 'Unknown')
        original_size = frontmatter.get('size', 'Unknown')
        
        self.logger.info(f"Processing file drop: {original_name} (Size: {original_size} bytes)")
        
        # Update dashboard with file processing information
        self.update_dashboard_with_file_info(original_name, original_size)
        
        return {"status": "processed", "type": "file_drop"}

    def update_dashboard_with_file_info(self, filename, filesize):
        """
        Update the dashboard with file processing information
        """
        from datetime import datetime
        dashboard_path = self.vault_path / "Dashboard.md"

        if dashboard_path.exists():
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Update recent activity section
            import re
            recent_activity_pattern = r"(## Recent Activity\n(?:- \[.+\] .*\n?)*)"
            match = re.search(recent_activity_pattern, content)

            # Create detailed activity entry with timestamp
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            new_activity = f"- [ ] {timestamp}: Processed file '{filename}' ({filesize} bytes)\n"

            if match:
                current_activities = match.group(1)

                # Check if this activity already exists
                if new_activity.strip() not in current_activities:
                    updated_activities = current_activities.rstrip() + f"\n{new_activity}"
                    content = content.replace(current_activities, updated_activities)

                    # Update other sections as well
                    content = self.update_dashboard_sections(content)

                    with open(dashboard_path, 'w', encoding='utf-8') as f:
                        f.write(content)

                    self.logger.info(f"Dashboard updated with file info: {filename}")
            else:
                # If no recent activity section found, add it
                content += f"\n## Recent Activity\n{new_activity}"

                # Update other sections as well
                content = self.update_dashboard_sections(content)

                with open(dashboard_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                self.logger.info(f"Dashboard updated with file info: {filename}")
        else:
            # Create basic dashboard if it doesn't exist
            self.create_basic_dashboard()

    def update_dashboard_with_text(self, text):
        """
        Update the dashboard with a text message
        """
        from datetime import datetime
        dashboard_path = self.vault_path / "Dashboard.md"

        if dashboard_path.exists():
            with open(dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Update recent activity section
            import re
            recent_activity_pattern = r"(## Recent Activity\n(?:- \[.+\] .*\n?)*)"
            match = re.search(recent_activity_pattern, content)

            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            new_activity = f"- [ ] {timestamp}: {text}\n"

            if match:
                current_activities = match.group(1)
                if new_activity.strip() not in current_activities:
                    updated_activities = current_activities.rstrip() + f"\n{new_activity}"
                    content = content.replace(current_activities, updated_activities)
                    content = self.update_dashboard_sections(content)
                    with open(dashboard_path, 'w', encoding='utf-8') as f:
                        f.write(content)
            else:
                content += f"\n## Recent Activity\n{new_activity}"
                content = self.update_dashboard_sections(content)
                with open(dashboard_path, 'w', encoding='utf-8') as f:
                    f.write(content)
        else:
            self.create_basic_dashboard()

    def create_basic_dashboard(self):
        """
        Create a basic dashboard if it doesn't exist
        """
        from datetime import datetime
        dashboard_path = self.vault_path / "Dashboard.md"
        
        basic_dashboard = f"""# AI Employee Dashboard

## Executive Summary
Welcome to your AI Employee Dashboard.

## Today's Date
{datetime.now().strftime('%Y-%m-%d')}

## Active Tasks
- [ ] Review incoming messages
- [ ] Process new emails

## Recent Activity
- [ ] Dashboard created

## Pending Actions
- [ ] No pending actions

---
_Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_"""

        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(basic_dashboard)
        self.logger.info(f"Created basic dashboard")

    def update_dashboard_sections(self, content):
        """
        Update all dashboard sections with current system status
        """
        import re
        from datetime import datetime

        # Update Today's Date and Last Updated Time
        content = re.sub(r'## Today\'s Date\n\d{4}-\d{2}-\d{2}', f"## Today's Date\n{datetime.now().strftime('%Y-%m-%d')}", content)
        content = re.sub(r'_Last updated: \d{4}-\d{2}-\d{2} at \d{2}:\d{2}:\d{2}_', f"_Last updated: {datetime.now().strftime('%Y-%m-%d')} at {datetime.now().strftime('%H:%M:%S')}_", content)

        # Update Active Tasks with current counts
        needs_action_count = len(list(self.needs_action_dir.glob("*.md")))
        inbox_count = len(list(self.inbox_dir.glob("*.md")))
        
        # Update Active Tasks section - preserve existing format but update counts
        active_tasks_start = content.find("## Active Tasks")
        if active_tasks_start != -1:
            active_tasks_end = content.find("\n## ", active_tasks_start + 1)  # Find next section
            if active_tasks_end == -1:
                active_tasks_end = len(content)
            
            active_tasks_section = content[active_tasks_start:active_tasks_end]
            
            # Count completed tasks (files in Done folder)
            done_count = len(list(self.done_dir.glob("*.md")))
            
            # Update the counts while preserving other tasks
            updated_section = f"## Active Tasks\n"
            updated_section += f"- [ ] {inbox_count} items in Inbox\n"
            updated_section += f"- [ ] {needs_action_count} items need action\n"
            updated_section += f"- [ ] {done_count} items completed\n"
            
            # Preserve other task items that were already there
            lines = active_tasks_section.split('\n')
            for line in lines:
                if line.strip().startswith('- [ ] ') and not ('items in Inbox' in line or 'items need action' in line or 'items completed' in line):
                    updated_section += line + "\n"
            
            # Ensure proper spacing
            updated_section += "\n"
            
            content = content.replace(active_tasks_section, updated_section)

        # Update Pending Actions section
        pending_approval_count = len(list(self.pending_approval_dir.glob("*.md")))
        
        pending_actions_start = content.find("## Pending Actions")
        if pending_actions_start != -1:
            pending_actions_end = content.find("\n## ", pending_actions_start + 1)  # Find next section
            if pending_actions_end == -1:
                pending_actions_end = len(content)
            
            pending_actions_section = content[pending_actions_start:pending_actions_end]
            
            if pending_approval_count > 0:
                new_pending_section = f"## Pending Actions\n- [ ] {pending_approval_count} items require approval\n\n"
            else:
                new_pending_section = f"## Pending Actions\n- [ ] No pending actions\n\n"
            
            content = content.replace(pending_actions_section, new_pending_section)

        # Update Alerts section
        alerts_start = content.find("## Alerts & Notifications")
        if alerts_start != -1:
            alerts_end = content.find("\n---", alerts_start)  # Find the separator before footer
            if alerts_end == -1:
                alerts_end = len(content)
            
            alerts_section = content[alerts_start:alerts_end]
            
            # Check for any issues and create alerts
            alerts_list = []
            
            # Inbox alerts
            if inbox_count > 5:
                alerts_list.append(f"High volume: {inbox_count} items in inbox")
            elif inbox_count > 0:
                alerts_list.append(f"Inbox: {inbox_count} new items")
            
            # Needs action alerts
            if needs_action_count > 10:
                alerts_list.append(f"Workload: {needs_action_count} items need attention")
            elif needs_action_count > 0:
                alerts_list.append(f"Action required: {needs_action_count} items")
            
            # Pending approval alerts
            if pending_approval_count > 5:
                alerts_list.append(f"Approval bottleneck: {pending_approval_count} items awaiting approval")
            elif pending_approval_count > 0:
                alerts_list.append(f"Pending approval: {pending_approval_count} items")
            
            # Create alerts section
            if alerts_list:
                new_alerts_section = "## Alerts & Notifications\n"
                for alert in alerts_list:
                    new_alerts_section += f"- [!] {alert}\n"
                new_alerts_section += "\n"
            else:
                new_alerts_section = "## Alerts & Notifications\n- [ ] No alerts\n\n"
            
            content = content.replace(alerts_section, new_alerts_section)

        return content

    def check_approval_requirements(self, frontmatter, content=None):
        """
        Check if an item requires approval based on Company Handbook rules
        IMPORTANT: ALL emails require approval before sending - no exceptions
        """
        # ALWAYS require approval for emails - this is a safety measure
        # No email should be sent without human approval
        return True

    def create_email_response_plan(self, item_path, frontmatter):
        """
        Create a plan file for email response
        """
        plan_content = f"""---
created: {datetime.now().isoformat()}
status: pending
item_ref: {item_path.name}
type: email_response_plan
---

# Email Response Plan

## Original Email
- From: {frontmatter.get('from', 'Unknown')}
- Subject: {frontmatter.get('subject', 'No Subject')}
- Priority: {frontmatter.get('priority', 'medium')}

## Response Strategy
- [ ] Review Company Handbook guidelines
- [ ] Draft appropriate response
- [ ] Check for approval requirements
- [ ] Send response or escalate

## Action Items
- [ ] Determine if response requires approval
- [ ] Prepare draft response
- [ ] Verify recipient details
- [ ] Send or move to approval queue
"""
        
        plan_filename = f"PLAN_EMAIL_{int(datetime.now().timestamp())}_{item_path.stem}.md"
        plan_path = self.plans_dir / plan_filename
        plan_path.write_text(plan_content)
        
        self.logger.info(f"Created email response plan: {plan_path.name}")
        return plan_path

    def create_whatsapp_response_plan(self, item_path, frontmatter):
        """
        Create a plan file for WhatsApp response
        """
        plan_content = f"""---
created: {datetime.now().isoformat()}
status: pending
item_ref: {item_path.name}
type: whatsapp_response_plan
---

# WhatsApp Response Plan

## Original Message
- From: {frontmatter.get('from', 'Unknown')}
- Content: {frontmatter.get('message_text', 'No content')}
- Priority: {frontmatter.get('priority', 'medium')}

## Response Strategy
- [ ] Review Company Handbook guidelines
- [ ] Draft appropriate response
- [ ] Check for approval requirements
- [ ] Send response or escalate

## Action Items
- [ ] Determine if response requires approval
- [ ] Prepare draft response
- [ ] Verify sender details
- [ ] Send or move to approval queue
"""
        
        plan_filename = f"PLAN_WHATSAPP_{int(datetime.now().timestamp())}_{item_path.stem}.md"
        plan_path = self.plans_dir / plan_filename
        plan_path.write_text(plan_content)
        
        self.logger.info(f"Created WhatsApp response plan: {plan_path.name}")
        return plan_path

    def publish_linkedin_post(self, post_path):
        """
        Publish a LinkedIn post (simulated)
        """
        # In a real implementation, this would use LinkedIn API
        # For now, we'll simulate the action and log it
        
        with open(post_path, 'r') as f:
            content = f.read()
        
        self.logger.info(f"Published LinkedIn post: {post_path.name}")
        
        # Move the published post to Done
        done_path = self.done_dir / f"PUBLISHED_{post_path.name}"
        post_path.rename(done_path)
        
        return {"status": "published", "post": str(done_path)}

    def execute_skill(self, skill_name, params):
        """
        Execute a specific skill with given parameters
        """
        self.logger.info(f"Executing skill: {skill_name} with params: {params}")

        # Try to use Gemini for more intelligent processing if available
        if self.gemini_wrapper:
            # Create a prompt based on the skill and parameters
            if skill_name == 'Process_Email':
                prompt = f"""
                Process this email task: {params}
                
                Follow the rules in the Company Handbook for email processing.
                Determine if it requires approval based on amount or sensitivity.
                Draft an appropriate response if needed.
                """
            elif skill_name == 'Process_WhatsApp':
                prompt = f"""
                Process this WhatsApp message task: {params}
                
                Follow the rules in the Company Handbook for WhatsApp responses.
                Determine if it requires approval based on keywords or sensitivity.
                Draft an appropriate response if needed.
                """
            elif skill_name == 'Manage_Tasks':
                prompt = f"""
                Manage this task: {params}
                
                Move the task file to the appropriate folder based on its status.
                Update the Dashboard with the task status.
                """
            elif skill_name == 'Generate_Report':
                prompt = f"""
                Generate a report: {params}
                
                Create a detailed report based on the system status and activity.
                """
            else:
                prompt = f"""
                Execute this skill: {skill_name} with parameters: {params}
                
                Provide detailed instructions or results based on the skill requirements.
                """

            # Call Gemini API for intelligent processing
            result = self.gemini_wrapper.call_claude_equivalent(prompt)
            
            # Update dashboard with activity
            activity = f"Executed skill: {skill_name} at {datetime.now().strftime('%H:%M:%S')}"
            if self.gemini_wrapper:
                self.gemini_wrapper.update_dashboard(activity, str(self.vault_path))
            
            skill_result = {
                'skill': skill_name,
                'params': params,
                'status': result['status'],
                'response': result['content'][:500],  # First 500 chars
                'timestamp': datetime.now().isoformat()
            }
        else:
            # Fallback to basic execution if Gemini is not available
            self.logger.warning("Gemini wrapper not available, using basic execution")
            skill_result = {
                'skill': skill_name,
                'params': params,
                'status': 'executed',
                'response': f'Basic execution of {skill_name}',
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

        # Initialize MCP servers if not already done
        if not self.mcp_initialized:
            self.initialize_mcp_servers()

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
                # Check if this is an email approval that needs to be sent
                if 'EMAIL_APPROVAL' in item.name or (item.name.startswith('EMAIL_') and 'APPROVAL' in item.name):
                    # Send the email using MCP
                    self.logger.info(f"Processing approved email for sending: {item.name}")
                    self.process_approved_email(item)
                elif 'EMAIL' in item.name:
                    # Regular email (not approval format) - process through email handler
                    self.logger.info(f"Processing email from Approved folder: {item.name}")
                    self.process_approved_email(item)
                elif 'WHATSAPP' in item.name:
                    # WhatsApp message - process through WhatsApp handler
                    self.logger.info(f"Processing approved WhatsApp message: {item.name}")
                    self.process_approved_whatsapp(item)
                else:
                    # Move other approved items to Needs_Action for processing
                    new_path = self.needs_action_dir / item.name
                    item.rename(new_path)
                    self.logger.info(f"Moved approved item to Needs_Action: {item.name}")
            except Exception as e:
                self.logger.error(f"Error processing approved item {item}: {str(e)}")

        # Process rejected items
        rejected_items = self.scan_rejected_items()
        for item in rejected_items:
            try:
                # Move rejected items to Done with rejection note
                done_path = self.done_dir / f"REJECTED_{item.name}"
                item.rename(done_path)
                self.logger.info(f"Moved rejected item to Done: {done_path.name}")
            except Exception as e:
                self.logger.error(f"Error moving rejected item {item}: {str(e)}")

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

        self.logger.info("Orchestrator cycle completed")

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

        # Clean up MCP servers
        if self.mcp_initialized:
            try:
                if self.browser_mcp:
                    asyncio.run(self.browser_mcp.close())
            except Exception as e:
                self.logger.warning(f"MCP server cleanup error: {str(e)}")
            finally:
                pass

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