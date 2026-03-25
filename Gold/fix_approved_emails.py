"""
Fix approved email files by extracting correct frontmatter from email body
"""

from pathlib import Path
import re

def fix_approved_email(filepath):
    """Fix a single approved email file"""
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the body content
    sender_match = re.search(r'## Sender\s*\n([^\n]+)', content)
    subject_match = re.search(r'## Subject\s*\n([^\n]+)', content)
    
    # Get values from body
    from_email = sender_match.group(1).strip() if sender_match else 'Unknown'
    subject = subject_match.group(1).strip() if subject_match else 'No Subject'
    
    # Extract gmail_id from old frontmatter
    gmail_id_match = re.search(r'gmail_id:\s*(\S+)', content)
    gmail_id = gmail_id_match.group(1) if gmail_id_match else 'unknown'
    
    # Extract received date
    received_match = re.search(r'received:\s*(\S+)', content)
    received = received_match.group(1) if received_match else ''
    
    # Create new frontmatter
    new_frontmatter = f"""type: email
from: "{from_email}"
to: "{from_email}"
subject: "{subject}"
received: {received}
priority: high
status: pending
gmail_id: {gmail_id}"""
    
    # Find where body starts (after ## Sender)
    body_start = content.find('## Sender')
    if body_start == -1:
        body_start = content.find('# New Important Email')
    
    if body_start != -1:
        # Keep everything from ## Sender onwards
        body = content[body_start:]
        
        # Create new content
        new_content = f'---\n{new_frontmatter}\n---\n\n{body}'
        
        # Write fixed content
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return True
    
    return False

# Fix all approved emails
approved = Path('AI_Employee_Vault/Approved')
fixed = 0

print(f"Fixing approved emails in {approved}...")
print()

for f in approved.glob('EMAIL*.md'):
    try:
        if fix_approved_email(f):
            print(f"[OK] Fixed: {f.name}")
            fixed += 1
        else:
            print(f"[SKIP] {f.name}")
    except Exception as e:
        print(f"[ERROR] {f.name}: {e}")

print()
print(f"Fixed {fixed} files")
print()
print("Now restart orchestrator!")
