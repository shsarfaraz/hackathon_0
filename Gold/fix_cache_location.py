#!/usr/bin/env python3
"""
Fix WhatsApp Cache Location
Moves cache to AI_Employee_Vault folder so it persists
"""

import json
from pathlib import Path
import shutil

# Old location
old_cache = Path('whatsapp_session/processed_messages.json')

# New location (in vault)
vault = Path('AI_Employee_Vault')
new_cache = vault / 'whatsapp_processed.json'

# Create vault folder
vault.mkdir(exist_ok=True)

# Copy if old exists
if old_cache.exists():
    shutil.copy(old_cache, new_cache)
    print(f"Copied cache to {new_cache}")
else:
    print("No old cache found")

# Create empty if doesn't exist
if not new_cache.exists():
    with open(new_cache, 'w', encoding='utf-8') as f:
        json.dump([], f)
    print(f"Created new cache at {new_cache}")

print()
print("Cache location changed!")
print(f"New location: {new_cache.absolute()}")
print()
print("Restart WhatsApp watcher now.")
