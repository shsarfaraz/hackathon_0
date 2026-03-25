#!/usr/bin/env python3
"""
WhatsApp Duplicate Cleaner
Removes duplicate WhatsApp files from Pending_Approval
"""

from pathlib import Path
import json
import re
from datetime import datetime

def clean_whatsapp_duplicates():
    pending = Path('AI_Employee_Vault/Pending_Approval')
    session = Path('whatsapp_session')
    processed_file = session / 'processed_messages.json'
    
    print("=" * 70)
    print("WHATSAPP DUPLICATE CLEANER")
    print("=" * 70)
    print()
    
    # Get all WhatsApp files
    files = list(pending.glob('WHATSAPP*.md'))
    print(f"Found {len(files)} WhatsApp files in Pending_Approval")
    print()
    
    # Group by sender + message (ignore timestamp)
    groups = {}
    for file in files:
        try:
            content = file.read_text(encoding='utf-8')
            
            # Extract sender
            sender = ''
            for line in content.split('\n'):
                if line.startswith('from:'):
                    sender = line.split(':', 1)[1].strip()
                    break
            
            # Extract message
            message = ''
            if '## Message' in content:
                idx = content.find('## Message') + len('## Message')
                message = content[idx:idx+150].strip()
            
            # Create key (sender + message, ignore timestamp)
            key = f"{sender}:{message[:100]}"
            
            if key not in groups:
                groups[key] = []
            groups[key].append(file)
            
        except Exception as e:
            print(f"  ! Error reading {file.name}: {str(e)}")
    
    # Find duplicates (groups with more than 1 file)
    duplicates_found = 0
    for key, group in groups.items():
        if len(group) > 1:
            duplicates_found += 1
            print(f"Duplicate group ({len(group)} files):")
            
            # Sort by timestamp in filename (keep oldest)
            sorted_files = sorted(group, key=lambda f: f.name)
            
            # Keep the first one (oldest), delete rest
            keep_file = sorted_files[0]
            print(f"  [KEEP] {keep_file.name}")
            
            for file in sorted_files[1:]:
                print(f"  [DELETE] {file.name}")
                file.unlink()
            
            print()
    
    print("=" * 70)
    print(f"CLEANING COMPLETE!")
    print(f"Duplicate groups found: {duplicates_found}")
    print(f"Files remaining: {len(list(pending.glob('WHATSAPP*.md')))}")
    print("=" * 70)
    print()
    
    # Rebuild processed messages from cleaned files
    print("Rebuilding processed messages cache...")
    processed = set()
    remaining_files = list(pending.glob('WHATSAPP*.md'))
    
    for file in remaining_files:
        try:
            content = file.read_text(encoding='utf-8')
            
            sender = ''
            message = ''
            
            for line in content.split('\n'):
                if line.startswith('from:'):
                    sender = line.split(':', 1)[1].strip()
                if '## Message' in line:
                    idx = content.find(line) + len(line)
                    message = content[idx:idx+150].strip()
                    break
            
            if sender and message:
                clean_message = ' '.join(message[:150].split())
                message_hash = f"{sender}:{clean_message}"
                processed.add(message_hash)
                
        except Exception as e:
            print(f"  ! Error: {file.name}")
    
    # Save processed messages
    session.mkdir(exist_ok=True)
    with open(processed_file, 'w') as f:
        json.dump(list(processed)[-1000:], f, indent=2)
    
    print(f"Processed messages saved: {len(processed)}")
    print()
    print("WhatsApp watcher will now work properly!")
    print()

if __name__ == "__main__":
    clean_whatsapp_duplicates()
