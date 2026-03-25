from pathlib import Path
import shutil

approved = Path('AI_Employee_Vault/Approved')
pending = Path('AI_Employee_Vault/Pending_Approval')

count = 0
for f in list(approved.glob('EMAIL*.md'))[:5]:
    shutil.move(str(f), str(pending/f.name))
    count += 1

print(f'Moved {count} emails back to Pending_Approval')
print('Refresh dashboard at http://localhost:8080')
