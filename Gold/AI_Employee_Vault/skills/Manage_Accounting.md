# Manage_Accounting Skill

## Purpose
Manage accounting operations including invoice creation, payment tracking, and financial reporting via Odoo integration.

## Gold Tier Feature
This skill integrates with Odoo Community Edition via JSON-RPC API for full accounting capabilities.

## Capabilities

### 1. Create Invoice
```python
# Request format
{
    "action": "create_invoice",
    "partner_name": "Client Name",
    "partner_email": "client@email.com",
    "amount": 5000.0,
    "description": "Services rendered",
    "due_days": 7
}

# Response
{
    "status": "success",
    "invoice_id": 123,
    "amount": 5000.0,
    "due_date": "2026-03-05"
}
```

### 2. Get Invoices
```python
# Request format
{
    "action": "get_invoices",
    "partner_id": 123,  # Optional
    "limit": 10
}

# Response
{
    "status": "success",
    "invoices": [
        {
            "name": "INV/2026/02/001",
            "partner_id": [123, "Client Name"],
            "amount_total": 5000.0,
            "state": "posted",
            "invoice_date": "2026-02-26"
        }
    ]
}
```

### 3. Get Account Summary
```python
# Request format
{
    "action": "get_account_summary"
}

# Response
{
    "status": "success",
    "total_receivable": 50000.0,
    "total_payable": 20000.0,
    "net_position": 30000.0,
    "invoice_count": 15
}
```

### 4. Confirm Invoice
```python
# Request format
{
    "action": "confirm_invoice",
    "invoice_id": 123
}

# Response
{
    "status": "success",
    "invoice_id": 123,
    "state": "posted"
}
```

## Configuration

Create `odoo_config.json` in the project root:

```json
{
    "url": "http://localhost:8069",
    "db": "odoo",
    "username": "admin",
    "password": "your_password_or_api_key",
    "timeout": 30
}
```

## Usage in Orchestrator

```python
from mcp_servers.odoo_mcp import OdooMCPServer

# Initialize
odoo = OdooMCPServer()
await odoo.initialize()

# Create invoice
result = await odoo.create_invoice(invoice_request)

# Get summary
summary = await odoo.get_account_summary()
```

## Error Handling

- Connection errors are logged and retried
- Authentication failures require manual intervention
- Invoice creation failures create error files for review

## Approval Requirements

| Action | Auto-Approve | Requires Approval |
|--------|-------------|-------------------|
| Create invoice < Rs. 10,000 | ✅ | |
| Create invoice > Rs. 10,000 | | ✅ |
| Confirm invoice | | ✅ |
| View invoices/summary | ✅ | |

## Related Files

- `mcp_servers/odoo_mcp.py` - Odoo MCP Server implementation
- `skills/Manage_Accounting.md` - This file
- `AI_Employee_Vault/Accounting/` - Accounting records folder
