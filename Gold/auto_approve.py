from pathlib import Path
import shutil

pa = Path('AI_Employee_Vault/Pending_Approval')
approved = Path('AI_Employee_Vault/Approved')
approved.mkdir(exist_ok=True)

count = 0
for f in pa.glob('*.md'):
    shutil.move(str(f), str(approved/f.name))
    count += 1

print(f'Moved {count} files to Approved folder')
