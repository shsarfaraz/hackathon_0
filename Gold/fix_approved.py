"""
Fix YAML frontmatter in Approved folder email files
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
                
                # Fix the 'to' field - replace everything after to: with quoted email
                frontmatter = re.sub(
                    r'to: [^\n]+',
                    r'to: "shsarfaraz585@gmail.com"',
                    frontmatter
                )
                
                # Fix the 'from' field - ensure it's properly quoted
                frontmatter = re.sub(
                    r'from: ([^\n]+)',
                    r'from: "\1"',
                    frontmatter
                )
                
                # Fix the 'subject' field - ensure it's properly quoted
                frontmatter = re.sub(
                    r'subject: ([^\n]+)',
                    r'subject: "\1"',
                    frontmatter
                )
                
                # Remove any double quotes that might have been added
                frontmatter = re.sub(r'""', '"', frontmatter)
                
                new_content = '---' + frontmatter + '---' + rest
                
                # Write fixed content
                with open(f, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                
                print(f'Fixed: {f.name}')
                fixed += 1
    except Exception as e:
        print(f'Error with {f.name}: {e}')

print(f'\nTotal fixed: {fixed}')
