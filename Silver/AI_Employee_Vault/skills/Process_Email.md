---
name: Process_Email
version: 1.0
description: Process incoming emails and take appropriate action based on content and company handbook rules
author: AI Employee
---

# Email Processing Skill

## Purpose
This skill processes incoming emails stored in the Needs_Action folder and performs appropriate actions based on the content and rules defined in the Company Handbook.

## Parameters
- email_file: Path to the email file to process
- action_required: Type of action needed (reply, forward, archive, escalate)

## Process
1. Read the email content and metadata
2. Categorize based on priority rules in Company Handbook
3. Determine appropriate response based on content
4. Create action plan or draft response
5. Check approval requirements
6. Execute action or create approval request

## Example Usage
```
skill Process_Email --email_file "EMAIL_abc123.md" --action_required "reply"
```

## Implementation
```python
import os
import yaml
import markdown
from pathlib import Path

def process_email(email_file, action_required="auto"):
    """
    Process an email file and take appropriate action
    """
    # Read the email file
    email_path = Path(email_file)
    if not email_path.exists():
        return {"error": f"Email file {email_file} not found"}
    
    with open(email_path, 'r') as f:
        content = f.read()
    
    # Parse frontmatter and content
    lines = content.split('\n')
    frontmatter = []
    content_lines = []
    in_frontmatter = False
    
    for line in lines:
        if line.strip() == '---':
            in_frontmatter = not in_frontmatter
            continue
        
        if in_frontmatter:
            frontmatter.append(line)
        else:
            content_lines.append(line)
    
    # Process the email based on content and rules
    email_content = '\n'.join(content_lines)
    
    # Determine action based on email content and company handbook
    result = determine_action(email_content, action_required)
    
    return result

def determine_action(email_content, action_required):
    """
    Determine what action to take based on email content
    """
    # Simple rule-based processing
    if 'urgent' in email_content.lower() or 'asap' in email_content.lower():
        priority = 'high'
    elif 'invoice' in email_content.lower() or 'payment' in email_content.lower():
        priority = 'medium'
    else:
        priority = 'low'
    
    # Check if approval is needed
    needs_approval = check_approval_requirements(email_content)
    
    action_taken = f"Email categorized as {priority} priority"
    
    if needs_approval:
        action_taken += " - requires approval"
        # Create approval file
        create_approval_request(email_content)
    else:
        action_taken += " - auto-processing"
        # Process automatically
        auto_process_email(email_content)
    
    return {
        "status": "processed",
        "priority": priority,
        "needs_approval": needs_approval,
        "action_taken": action_taken
    }

def check_approval_requirements(email_content):
    """
    Check if the email requires human approval based on company handbook rules
    """
    # Check for payment-related keywords
    payment_keywords = ['payment', 'invoice', '$', 'cost', 'expense', 'bill']
    approval_keywords = ['over $500', 'more than $500', 'greater than $500']
    
    content_lower = email_content.lower()
    
    # Check if it's a payment over $500
    for payment_kw in payment_keywords:
        if payment_kw in content_lower:
            for approval_kw in approval_keywords:
                if approval_kw in content_lower:
                    return True
    
    return False

def create_approval_request(email_content):
    """
    Create an approval request file
    """
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    approval_file = f"Pending_Approval/APPROVAL_EMAIL_{timestamp}.md"
    approval_path = Path("Pending_Approval") / f"APPROVAL_EMAIL_{timestamp}.md"
    
    # Create Pending_Approval directory if it doesn't exist
    approval_path.parent.mkdir(exist_ok=True)
    
    approval_content = f"""---
type: approval_request
action: email_processing
category: email_response
created: {datetime.now().isoformat()}
expires: {datetime.now().replace(day=datetime.now().day+1).isoformat()}
status: pending
---

# Email Processing Approval Required

The AI Employee has identified an email that requires human approval before processing.

## Original Email Content
{email_content}

## Recommended Action
Based on the Company Handbook rules, this email requires approval before proceeding.

## To Approve
Move this file to the `/Approved` folder to allow processing.

## To Reject
Move this file to the `/Rejected` folder to skip processing.
"""
    
    with open(approval_path, 'w') as f:
        f.write(approval_content)

def auto_process_email(email_content):
    """
    Automatically process an email that doesn't require approval
    """
    # In a real implementation, this would send a response or take other actions
    print(f"Auto-processing email: {email_content[:100]}...")
```

## Configuration
The skill follows the rules defined in Company_Handbook.md for determining priority and approval requirements.

## Output
The skill outputs a structured response indicating the action taken and whether human approval is required.