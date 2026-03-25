#!/usr/bin/env python3
"""
Add Pakistani Rupee (PKR) to Odoo
"""

import requests
import json
import random

config = {
    'url': 'http://localhost:8069',
    'db': 'sarfaraz',
    'username': 'shsarfaraz585@gmail.com',
    'password': 'abc123456'
}

session = requests.Session()

# Authenticate
url = f"{config['url']}/web/session/authenticate"
params = {
    'jsonrpc': '2.0',
    'method': 'call',
    'params': {
        'db': config['db'],
        'login': config['username'],
        'password': config['password']
    },
    'id': random.randint(0, 1000000)
}

response = session.post(url, json=params, timeout=10)
result = response.json()

if 'result' not in result or not result['result'].get('uid'):
    print('[ERROR] Authentication failed')
    exit(1)

print('[OK] Authenticated')
print()

url = f"{config['url']}/web/dataset/call_kw"

# Check if PKR already exists
print('[INFO] Checking if PKR exists...')
params = {
    'jsonrpc': '2.0',
    'method': 'call',
    'params': {
        'model': 'res.currency',
        'method': 'search_read',
        'args': [[('name', '=', 'PKR')]],
        'kwargs': {'fields': ['id', 'name', 'symbol', 'position']}
    },
    'id': random.randint(0, 1000000)
}

response = session.post(url, json=params, timeout=10)
result = response.json()

if 'result' in result and len(result['result']) > 0:
    pkr = result['result'][0]
    pkr_id = pkr['id']  # Define pkr_id
    print(f'[OK] PKR already exists!')
    print(f'  ID: {pkr["id"]}')
    print(f'  Symbol: {pkr["symbol"]}')
    print(f'  Position: {pkr["position"]}')
else:
    # Create PKR
    print('[INFO] Creating PKR currency...')
    params = {
        'jsonrpc': '2.0',
        'method': 'call',
        'params': {
            'model': 'res.currency',
            'method': 'create',
            'args': [[{
                'name': 'PKR',
                'full_name': 'Pakistani Rupee',
                'symbol': 'Rs.',
                'position': 'after',  # Shows after amount: 100 Rs.
                'rate': 1.0,
                'active': True
            }]],
            'kwargs': {}
        },
        'id': random.randint(0, 1000000)
    }
    
    response = session.post(url, json=params, timeout=10)
    result = response.json()
    
    if 'result' in result:
        pkr_id = result['result']
        if isinstance(pkr_id, list):
            pkr_id = pkr_id[0]
        print(f'[OK] PKR created!')
        print(f'  ID: {pkr_id}')
        print(f'  Symbol: Rs.')
        print(f'  Position: After amount')
    else:
        print(f'[ERROR] Failed to create PKR: {result}')
        exit(1)

print()
print('[INFO] Setting PKR as default for company...')

# Get company
params = {
    'jsonrpc': '2.0',
    'method': 'call',
    'params': {
        'model': 'res.company',
        'method': 'search_read',
        'args': [[]],
        'kwargs': {'fields': ['id', 'name', 'currency_id']}
    },
    'id': random.randint(0, 1000000)
}

response = session.post(url, json=params, timeout=10)
result = response.json()

if 'result' in result and len(result['result']) > 0:
    company = result['result'][0]
    company_id = company['id']
    print(f'  Company: {company["name"]} (ID: {company_id})')
    
    # Update company currency
    params = {
        'jsonrpc': '2.0',
        'method': 'call',
        'params': {
            'model': 'res.company',
            'method': 'write',
            'args': [[company_id], {
                'currency_id': pkr_id
            }],
            'kwargs': {}
        },
        'id': random.randint(0, 1000000)
    }
    
    response = session.post(url, json=params, timeout=10)
    result = response.json()
    
    if 'result' in result and result['result']:
        print(f'[OK] Company currency updated to PKR!')
    else:
        print(f'[WARN] Could not update company currency')

print()
print('=' * 60)
print('PKR CURRENCY SETUP COMPLETE!')
print('=' * 60)
print()
print('Now invoices will show: Rs. 1,000 instead of $1,000')
print()
print('View in Odoo:')
print(f'  {config["url"]}/web#model=res.currency&view_type=list')
print()
