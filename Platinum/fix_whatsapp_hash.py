#!/usr/bin/env python3
"""
Fix WhatsApp Hash Format
Converts old complex hashes to simple Unicode-safe format
"""

from pathlib import Path
import json
import hashlib

def fix_hash_format():
    session = Path('whatsapp_session')
    processed_file = session / 'processed_messages.json'
    
    print("=" * 70)
    print("FIX WHATSAPP HASH FORMAT")
    print("=" * 70)
    print()
    
    # Load old processed messages
    if not processed_file.exists():
        print("[INFO] No processed messages file found")
        return
    
    try:
        with open(processed_file, 'r', encoding='utf-8') as f:
            old_data = json.load(f)
    except:
        with open(processed_file, 'r', encoding='latin-1') as f:
            old_data = json.load(f)
    
    print(f"Loaded {len(old_data)} old processed messages")
    
    # Convert to simple MD5 hashes (Unicode-safe)
    new_hashes = set()
    for item in old_data:
        if ':' in item:
            # Old format: "sender:message"
            # Convert to MD5 hash
            hash_value = hashlib.md5(item.encode('utf-8')).hexdigest()
            new_hashes.add(hash_value)
        else:
            # Already a hash
            new_hashes.add(item)
    
    # Save new format
    new_data = list(new_hashes)
    with open(processed_file, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, indent=2)
    
    print(f"Converted to {len(new_data)} MD5 hashes")
    print()
    print("=" * 70)
    print("HASH FORMAT FIXED!")
    print("=" * 70)
    print()
    print("New format: MD5 hashes (Unicode-safe)")
    print("Old format: sender:message (caused encoding issues)")
    print()
    print("Restart WhatsApp watcher for changes to take effect.")
    print()

if __name__ == "__main__":
    fix_hash_format()
