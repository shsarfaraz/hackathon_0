#!/usr/bin/env python3
"""
Fix WhatsApp Duplicates
Reloads all existing WhatsApp files to prevent duplicates
"""

from pathlib import Path
import json

def fix_whatsapp_duplicates():
    vault = Path('./AI_Employee_Vault')
    session = Path('./whatsapp_session')
    processed_file = session / 'processed_messages.json'
    
    print("=" * 70)
    print("FIX WHATSAPP DUPLICATES")
    print("=" * 70)
    print()
    
    # Load existing processed
    processed = set()
    if processed_file.exists():
        try:
            with open(processed_file, 'r') as f:
                processed = set(json.load(f))
            print(f"[OK] Loaded {len(processed)} from processed_messages.json")
        except:
            pass
    
    # Scan all folders
    folders = [
        vault / 'Pending_Approval',
        vault / 'Approved',
        vault / 'Rejected',
        vault / 'Needs_Action',
        vault / 'Done'
    ]
    
    new_count = 0
    for folder in folders:
        if folder.exists():
            for file in folder.glob('WHATSAPP*.md'):
                try:
                    content = file.read_text(encoding='utf-8')
                    
                    # Extract from and message
                    from_name = ''
                    message_text = ''
                    
                    for line in content.split('\n'):
                        if line.startswith('from:'):
                            from_name = line.split(':', 1)[1].strip()
                        if '## Message' in line:
                            idx = content.find(line) + len(line)
                            message_text = content[idx:idx+150].strip()
                            break
                    
                    if from_name and message_text:
                        clean_message = ' '.join(message_text[:150].split())
                        message_hash = f"{from_name}:{clean_message}"
                        
                        if message_hash not in processed:
                            processed.add(message_hash)
                            new_count += 1
                            print(f"  + {file.name}")
                except Exception as e:
                    print(f"  ! Error: {file.name} - {str(e)}")
    
    # Save updated processed
    processed_list = list(processed)[-1000:]  # Keep last 1000
    session.mkdir(exist_ok=True)
    with open(processed_file, 'w') as f:
        json.dump(processed_list, f)
    
    print()
    print("=" * 70)
    print(f"FIX COMPLETE!")
    print(f"Added {new_count} new message hashes")
    print(f"Total processed: {len(processed)}")
    print("=" * 70)
    print()
    print("Restart WhatsApp watcher:")
    print("  taskkill /F /FI \"WINDOWTITLE eq WhatsApp*\"")
    print("  quick_start.bat")
    print()

if __name__ == "__main__":
    fix_whatsapp_duplicates()
