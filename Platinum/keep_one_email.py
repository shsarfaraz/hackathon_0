from pathlib import Path
import shutil

approved = Path('AI_Employee_Vault/Approved')
done = Path('AI_Employee_Vault/Done')
done.mkdir(exist_ok=True)

files = list(approved.glob('EMAIL*.md'))
print(f'Total emails in Approved: {len(files)}')

if files:
    keep = files[0]
    print(f'Keeping for test: {keep.name}')
    
    moved = 0
    for f in files[1:]:
        shutil.move(str(f), str(done/f.name))
        moved += 1
    
    print(f'Moved {moved} emails to Done')
    print(f'1 email remaining in Approved')
else:
    print('No emails in Approved folder!')
