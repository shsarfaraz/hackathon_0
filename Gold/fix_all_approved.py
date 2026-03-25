"""
Fix ALL email files in Approved folder - proper YAML frontmatter
"""
from pathlib import Path
import re

approved = Path('AI_Employee_Vault/Approved')

fixed = 0
for f in approved.glob('EMAIL*.md'):
    try:
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Find frontmatter
        if '---' in content:
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1]
                rest = parts[2]
                
                # Fix 'from' field - quote the whole value
                from_match = re.search(r'from: (.+)', frontmatter)
                if from_match:
                    old_from = from_match.group(1).strip()
                    new_from = f'from: "{old_from}"'
                    frontmatter = re.sub(r'from: .+', new_from, frontmatter)
                
                # Fix 'to' field - extract just the email
                to_match = re.search(r'to: (.+)', frontmatter)
                if to_match:
                    old_to = to_match.group(1).strip()
                    # Extract email from quotes or angle brackets
                    email_match = re.search(r'"?([^"<>\s]+@[^"<>\s]+)"?', old_to)
                    if email_match:
                        email = email_match.group(1)
                        frontmatter = re.sub(r'to: .+', f'to: "{email}"', frontmatter)
                
                # Fix 'subject' field - quote it
                subject_match = re.search(r'subject: (.+)', frontmatter)
                if subject_match:
                    old_subject = subject_match.group(1).strip()
                    if not old_subject.startswith('"'):
                        frontmatter = re.sub(r'subject: .+', f'subject: "{old_subject}"', frontmatter)
                
                new_content = '---' + frontmatter + '---' + rest
                
                # Write fixed content
                with open(f, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                
                print(f'Fixed: {f.name}')
                fixed += 1
    except Exception as e:
        print(f'Error with {f.name}: {e}')

print(f'\nTotal fixed: {fixed}')
