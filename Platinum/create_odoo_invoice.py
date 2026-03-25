#!/usr/bin/env python3
"""
Create Invoice in Local Odoo
Creates a test invoice using Odoo MCP Server
"""

import json
import requests
from pathlib import Path
from datetime import datetime, timedelta

def create_invoice_in_odoo():
    print("=" * 70)
    print("CREATE INVOICE IN ODOO")
    print("=" * 70)
    print()
    
    # Load config
    config_file = Path('odoo_config.json')
    if not config_file.exists():
        print("[ERROR] odoo_config.json not found!")
        print()
        print("Please create odoo_config.json with:")
        print("  {")
        print('    "url": "http://localhost:8069",')
        print('    "db": "odoo",')
        print('    "username": "admin",')
        print('    "password": "admin"')
        print("  }")
        return False
    
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    print(f"Config loaded:")
    print(f"  URL: {config['url']}")
    print(f"  Database: {config['db']}")
    print()
    
    # Test connection
    print("[STEP 1] Testing Odoo connection...")
    try:
        response = requests.get(f"{config['url']}", timeout=5)
        if response.status_code == 200:
            print("  [OK] Odoo server is running")
        else:
            print(f"  [WARN] Odoo returned status {response.status_code}")
    except Exception as e:
        print(f"  [ERROR] Cannot connect to Odoo: {str(e)}")
        print()
        print("Please make sure:")
        print("  1. Odoo is installed")
        print("  2. Odoo service is running")
        print("  3. Open browser: http://localhost:8069")
        return False
    
    print()
    
    # Get invoice details
    print("[STEP 2] Invoice Details:")
    print()
    
    partner_name = input("  Customer Name [Default: Test Customer]: ").strip()
    if not partner_name:
        partner_name = "Test Customer"
    
    amount = input("  Invoice Amount [Default: 10000]: ").strip()
    if not amount:
        amount = 10000.0
    else:
        try:
            amount = float(amount)
        except:
            print("  [ERROR] Invalid amount, using 10000")
            amount = 10000.0
    
    description = input("  Description [Default: Test Invoice]: ").strip()
    if not description:
        description = "Test Invoice"
    
    due_days = input("  Due Days [Default: 30]: ").strip()
    if not due_days:
        due_days = 30
    else:
        try:
            due_days = int(due_days)
        except:
            print("  [ERROR] Invalid days, using 30")
            due_days = 30
    
    print()
    print(f"  Customer: {partner_name}")
    print(f"  Amount: Rs. {amount:,.0f}")
    print(f"  Description: {description}")
    print(f"  Due: {due_days} days")
    print()
    
    # Create invoice using Odoo API
    print("[STEP 3] Creating invoice in Odoo...")
    print()
    
    try:
        # Use Odoo JSON-RPC API directly with session
        import random
        
        # Create session to maintain cookies
        session = requests.Session()
        
        # Step 1: Authenticate and get user ID
        url = f"{config['url']}/web/session/authenticate"
        params = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "db": config['db'],
                "login": config['username'],
                "password": config['password']
            },
            "id": random.randint(0, 1000000)
        }
        
        response = session.post(url, json=params, timeout=10)
        result = response.json()
        
        if 'result' in result and result['result'].get('uid'):
            uid = result['result']['uid']
            print(f"  [OK] Authenticated with Odoo (User ID: {uid})")
        else:
            print(f"  [ERROR] Authentication failed: {result}")
            return False
        
        # Step 2: Create or find partner
        print(f"  [INFO] Creating/finding partner: {partner_name}...")
        
        url = f"{config['url']}/web/dataset/call_kw"
        
        # Search for existing partner
        params = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": "res.partner",
                "method": "search_read",
                "args": [[("name", "=", partner_name)]],
                "kwargs": {"fields": ["id", "name"]}
            },
            "id": random.randint(0, 1000000)
        }
        
        response = session.post(url, json=params, timeout=10)
        result = response.json()
        
        partner_id = None
        if 'result' in result and len(result['result']) > 0:
            partner_id = result['result'][0]['id']
            print(f"  [OK] Found existing partner: {partner_id}")
        else:
            # Create new partner
            params = {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {
                    "model": "res.partner",
                    "method": "create",
                    "args": [[{
                        "name": partner_name,
                        "email": f"{partner_name.lower().replace(' ', '.')}@example.com"
                    }]],
                    "kwargs": {}
                },
                "id": random.randint(0, 1000000)
            }
            
            response = session.post(url, json=params, timeout=10)
            result = response.json()
            
            if 'result' in result:
                partner_id = result['result']
                # Handle if result is a list
                if isinstance(partner_id, list):
                    partner_id = partner_id[0] if partner_id else None
                if partner_id:
                    print(f"  [OK] Created new partner: {partner_id}")
                else:
                    print(f"  [WARN] Could not get partner ID")
                    partner_id = 1
            else:
                print(f"  [WARN] Could not create partner: {result}")
                partner_id = 1  # Use default
        
        # Step 3: Create invoice
        print(f"  [INFO] Creating invoice for Rs. {amount:,.0f}...")
        
        params = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": "account.move",
                "method": "create",
                "args": [[{
                    "move_type": "out_invoice",
                    "partner_id": int(partner_id),  # Ensure integer, not array
                    "invoice_date": datetime.now().strftime("%Y-%m-%d"),
                    "invoice_date_due": (datetime.now() + timedelta(days=due_days)).strftime("%Y-%m-%d"),
                    "currency_id": 160,  # PKR currency ID
                    "invoice_line_ids": [(0, 0, {
                        "name": description,
                        "quantity": 1,
                        "price_unit": amount
                    })]
                }]],
                "kwargs": {}
            },
            "id": random.randint(0, 1000000)
        }
        
        response = session.post(url, json=params, timeout=10)
        result = response.json()
        
        if 'result' in result and result['result']:
            invoice_id = result['result']
            # Handle if invoice_id is a list
            if isinstance(invoice_id, list):
                invoice_id = invoice_id[0] if invoice_id else None
            
            if invoice_id:
                print(f"  [OK] Invoice created successfully!")
                print(f"  Invoice ID: {invoice_id}")
                print(f"  Customer: {partner_name}")
                print(f"  Amount: Rs. {amount:,.0f}")
                print(f"  Description: {description}")
                print(f"  Due: {due_days} days")
                print(f"  Status: Draft")
                print()
                print(f"  [INFO] Invoice is in Draft status")
                print(f"  [INFO] To Post the invoice:")
                print(f"    1. Open: {config['url']}/web#model=account.move&id={invoice_id}&view_type=form")
                print(f"    2. Click 'Confirm' button")
                print(f"    3. Invoice will be Posted")
                print()
                
                # Ask to post automatically
                auto_post = input("  Post invoice automatically? (y/n): ").strip().lower()
                if auto_post == 'y':
                    print(f"  [INFO] Posting invoice {invoice_id}...")
                    
                    post_params = {
                        "jsonrpc": "2.0",
                        "method": "call",
                        "params": {
                            "model": "account.move",
                            "method": "action_post",
                            "args": [[invoice_id]],  # Pass as list for Odoo
                            "kwargs": {}
                        },
                        "id": random.randint(0, 1000000)
                    }
                    
                    response = session.post(url, json=post_params, timeout=10)
                    post_result = response.json()
                    
                    if 'result' in post_result:
                        print(f"  [OK] Invoice Posted successfully!")
                        print(f"  Status: Posted")
                        print()
                        print(f"  View Posted Invoice: {config['url']}/web#model=account.move&id={invoice_id}&view_type=form")
                    else:
                        print(f"  [WARN] Could not auto-post: {post_result}")
                        print(f"  Please post manually in Odoo UI")
                
                return True
            else:
                print(f"  [ERROR] Invoice ID not returned")
                return False
        else:
            print(f"  [ERROR] Failed to create invoice: {result}")
            print()
            print("  Possible reasons:")
            print("    - Invoicing app not installed")
            print("    - Insufficient permissions")
            print("    - Odoo configuration issue")
            return False
        
    except Exception as e:
        print(f"  [ERROR] {str(e)}")
        print()
        print("  This might be because:")
        print("    1. Invoicing app is not installed in Odoo")
        print("    2. Wrong credentials in odoo_config.json")
        print("    3. Odoo server issue")
        return False

def show_manual_invoice_steps():
    print("=" * 70)
    print("MANUAL INVOICE CREATION IN ODOO")
    print("=" * 70)
    print()
    print("If you have Odoo installed, follow these steps:")
    print()
    print("1. Open Odoo in browser:")
    print("   http://localhost:8069")
    print()
    print("2. Login with:")
    print("   Email: admin@example.com")
    print("   Password: admin")
    print()
    print("3. Click on 'Invoicing' app")
    print()
    print("4. Click 'Create' button")
    print()
    print("5. Fill in invoice details:")
    print("   - Customer: Test Customer")
    print("   - Invoice Date: Today")
    print("   - Due Date: 30 days from today")
    print("   - Add product line:")
    print("     * Label: Test Invoice")
    print("     * Quantity: 1")
    print("     * Price: Rs. 10,000")
    print()
    print("6. Click 'Confirm'")
    print()
    print("7. Invoice created!")
    print()
    print("=" * 70)

if __name__ == "__main__":
    print()
    print("Select option:")
    print("  1. Create invoice (requires Odoo)")
    print("  2. Show manual steps")
    print("  3. Test Odoo connection only")
    print()
    
    choice = input("Enter choice [1-3]: ").strip()
    
    if choice == "1":
        create_invoice_in_odoo()
    elif choice == "2":
        show_manual_invoice_steps()
    elif choice == "3":
        # Just test connection
        config_file = Path('odoo_config.json')
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = json.load(f)
            try:
                response = requests.get(config['url'], timeout=5)
                print(f"[OK] Odoo is running at {config['url']}")
            except:
                print(f"[ERROR] Cannot connect to {config['url']}")
        else:
            print("[ERROR] odoo_config.json not found")
    else:
        print("Invalid choice")
