#!/usr/bin/env python3
"""
WhatsApp Full Reset
Clears cache and reloads all existing messages
"""

from pathlib import Path
import json
import shutil

def whatsapp_full_reset():
    vault = Path('./AI_Employee_Vault')
    session = Path('./whatsapp_session')
    processed_file = session / 'processed_messages.json'
    
    print("=" * 70)
    print("WHATSAPP FULL RESET")
    print("=" * 70)
    print()
    
    # Step 1: Backup old processed file
    if processed_file.exists():
        backup = session / 'processed_messages.json.backup'
        shutil.copy(processed_file, backup)
        print(f"[OK] Backed up old processed file")
    
    # Step 2: Clear processed messages
    processed = set()
    print("[OK] Cleared processed messages cache")
    
    # Step 3: Scan ALL folders and load existing messages
    folders = [
        vault / 'Pending_Approval',
        vault / 'Approved',
        vault / 'Rejected',
        vault / 'Needs_Action',
        vault / 'Done'
    ]
    
    total_loaded = 0
    for folder in folders:
        if folder.exists():
            whatsapp_files = list(folder.glob('WHATSAPP*.md'))
            print(f"  Scanning {folder.name}: {len(whatsapp_files)} files")
            
            for file in whatsapp_files:
                try:
                    content = file.read_text(encoding='utf-8')
                    
                    # Extract from and message
                    from_name = ''
                    message_text = ''
                    
                    for line in content.split('\n'):
                        if line.startswith('from:'):
                            from_name = line.split(':', 1)[1].strip()
                        if '## Message' in line or '## Message Content' in line:
                            idx = content.find(line) + len(line)
                            message_text = content[idx:idx+200].strip()
                            break
                    
                    if from_name and message_text:
                        clean_message = ' '.join(message_text[:200].split())
                        message_hash = f"{from_name}:{clean_message}"
                        processed.add(message_hash)
                        total_loaded += 1
                        
                except Exception as e:
                    print(f"  ! Error reading {file.name}: {str(e)}")
    
    # Step 4: Save new processed file
    session.mkdir(exist_ok=True)
    processed_list = list(processed)[-2000:]  # Keep last 2000
    
    with open(processed_file, 'w') as f:
        json.dump(processed_list, f, indent=2)
    
    print()
    print("=" * 70)
    print(f"RESET COMPLETE!")
    print(f"Total messages loaded: {total_loaded}")
    print(f"Saved to: {processed_file}")
    print("=" * 70)
    print()
    print("NEXT STEPS:")
    print()
    print("1. Restart WhatsApp watcher:")
    print("   taskkill /F /FI \"WINDOWTITLE eq WhatsApp*\"")
    print("   quick_start.bat")
    print()
    print("2. Or wait for auto-restart (2 minutes)")
    print()
    print("WhatsApp will now detect NEW messages only!")
    print()

if __name__ == "__main__":
    whatsapp_full_reset()
