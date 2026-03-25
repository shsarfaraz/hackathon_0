"""
Fix all email files with proper YAML frontmatter
"""

from pathlib import Path
import re

def fix_email_file(filepath):
    """Fix a single email file's frontmatter"""
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find frontmatter section
    if not content.startswith('---'):
        return False
    
    end_fm = content.find('---', 3)
    if end_fm == -1:
        return False
    
    old_fm = content[3:end_fm].strip()
    rest = content[end_fm + 3:]
    
    # Extract values using regex
    def extract_value(key, default=''):
        pattern = rf'{key}:\s*["\']?([^"\n]+)'
        match = re.search(pattern, old_fm, re.IGNORECASE)
        return match.group(1).strip() if match else default
    
    # Get values
    email_type = extract_value('type', 'email')
    from_val = extract_value('from', 'Unknown')
    to_val = extract_value('to', '')
    subject_val = extract_value('subject', 'No Subject')
    received = extract_value('received', '')
    priority = extract_value('priority', 'high')
    status = extract_value('status', 'pending')
    gmail_id = extract_value('gmail_id', '')
    
    # Create clean frontmatter
    new_fm = f"""type: {email_type}
from: "{from_val}"
to: "{to_val}"
subject: "{subject_val}"
received: {received}
priority: {priority}
status: {status}
gmail_id: {gmail_id}"""
    
    # Write fixed content
    new_content = f'---\n{new_fm}\n---{rest}'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    return True

# Fix all email files in Approved folder
approved = Path('AI_Employee_Vault/Approved')
fixed = 0

print(f"Fixing email files in {approved}...")
print()

for f in approved.glob('EMAIL*.md'):
    try:
        if fix_email_file(f):
            print(f"[OK] Fixed: {f.name}")
            fixed += 1
    except Exception as e:
        print(f"[ERROR] {f.name}: {e}")

print()
print(f"Fixed {fixed} files")
print()
print("Now restart orchestrator to process fixed emails")
