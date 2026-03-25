#!/usr/bin/env python3
"""
Configure Odoo Connection
Updates odoo_config.json with your settings
"""

import json
from pathlib import Path

def configure_odoo():
    print("=" * 70)
    print("ODOO CONFIGURATION")
    print("=" * 70)
    print()
    
    config_file = Path('odoo_config.json')
    
    # Default config
    config = {
        "url": "http://localhost:8069",
        "db": "odoo",
        "username": "admin",
        "password": "admin",
        "timeout": 30
    }
    
    print("Enter your Odoo details (press Enter for defaults):")
    print()
    
    # Get user input
    url = input(f"Odoo URL [default: {config['url']}]: ").strip()
    if url:
        config['url'] = url
    
    db = input(f"Database name [default: {config['db']}]: ").strip()
    if db:
        config['db'] = db
    
    username = input(f"Username [default: {config['username']}]: ").strip()
    if username:
        config['username'] = username
    
    password = input(f"Password [default: {config['password']}]: ").strip()
    if password:
        config['password'] = password
    
    # Save config
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)
    
    print()
    print("=" * 70)
    print("CONFIGURATION SAVED!")
    print("=" * 70)
    print()
    print(f"Config file: {config_file.absolute()}")
    print()
    print("Configuration:")
    print(f"  URL: {config['url']}")
    print(f"  Database: {config['db']}")
    print(f"  Username: {config['username']}")
    print(f"  Password: {'*' * len(config['password'])}")
    print()
    print("Next steps:")
    print("  1. Make sure Odoo is running")
    print("  2. Test connection: py test_odoo.py")
    print("  3. Access Odoo: " + config['url'])
    print()

if __name__ == "__main__":
    configure_odoo()
