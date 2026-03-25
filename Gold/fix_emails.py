"""
Fix YAML frontmatter in email files and move to Pending_Approval
"""
from pathlib import Path
import shutil
import re

done = Path('AI_Employee_Vault/Done')
pending = Path('AI_Employee_Vault/Pending_Approval')

fixed = 0
for f in done.glob('EMAIL_19c7*.md'):
    try:
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Find and fix the frontmatter
        if '---' in content:
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1]
                rest = parts[2]
                
                # Fix common YAML issues
                # Remove extra quotes and newlines in values
                frontmatter = re.sub(r'from: "([^"]*)\n[^"]*"', r'from: "\1"', frontmatter)
                frontmatter = re.sub(r'to: "([^"]*)\n[^"]*"', r'to: "\1"', frontmatter)
                frontmatter = re.sub(r'subject: "([^"]*)\n[^"]*"', r'subject: "\1"', frontmatter)
                
                # Fix triple quotes
                frontmatter = frontmatter.replace('"""', '"')
                
                # Fix unclosed quotes in to field
                frontmatter = re.sub(r'to: "([^"]+)"\s*"<', r'to: "\1 <', frontmatter)
                
                new_content = '---' + frontmatter + '---' + rest
                
                # Write fixed content
                with open(f, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                
                # Move to Pending_Approval
                dest = pending / f.name
                if not dest.exists():
                    shutil.move(str(f), str(dest))
                    print(f'Fixed & moved: {f.name}')
                    fixed += 1
                else:
                    print(f'Skip (exists): {f.name}')
    except Exception as e:
        print(f'Error with {f.name}: {e}')

print(f'\nTotal fixed and moved: {fixed}')
