# Create Invoice in Local Odoo - Complete Guide

**Date:** March 8, 2026

---

## **QUICK START**

### **Option 1: Install Odoo & Create Invoice**

```bash
# Step 1: Download & Install Odoo
install_odoo.bat

# Step 2: Create database at http://localhost:8069
# Database: odoo
# Email: admin@example.com
# Password: admin

# Step 3: Install "Invoicing" app

# Step 4: Create invoice
py create_odoo_invoice.py
```

---

## **STEP-BY-STEP INSTRUCTIONS**

### **Step 1: Download Odoo**

**Download Link:**
```
https://www.odoo.com/page/download
```

**OR GitHub:**
```
https://github.com/odoo/odoo/releases/download/17.0/odoo_17.0.latest.exe
```

**File Size:** ~200 MB
**Time:** 5-10 minutes

---

### **Step 2: Install Odoo**

1. **Run installer:** `odoo_17.0.latest.exe`
2. **Click:** Next → Next → Install
3. **Default location:** `C:\Program Files\Odoo`
4. **Wait:** Installation takes 3-5 minutes
5. **Finish:** Odoo will open in browser

---

### **Step 3: Create Database**

1. **Browser opens:** http://localhost:8069
2. **Fill form:**
   - **Email:** admin@example.com
   - **Database Name:** odoo
   - **Password:** admin
   - **Phone:** (optional)
   - **Company:** (optional)
3. **Click:** "Create Database"
4. **Wait:** 1-2 minutes

---

### **Step 4: Install Invoicing App**

1. **Login** with admin@example.com / admin
2. **Click:** "Apps" in top menu
3. **Search:** "Invoicing"
4. **Click:** "Install" on "Invoicing" app
5. **Wait:** 1 minute

---

### **Step 5: Create Test Invoice**

#### **Method A: Using Script (Automated)**

```bash
py create_odoo_invoice.py
```

**Follow prompts:**
- Customer Name: Test Customer
- Amount: 10000
- Description: Test Invoice
- Due Days: 30

---

#### **Method B: Manual in Odoo UI**

1. **Open:** Invoicing app
2. **Click:** Customers → Create
3. **Fill customer:**
   - Name: Test Customer
   - Email: test@example.com
4. **Save**

5. **Click:** Invoices → Create
6. **Fill invoice:**
   - Customer: Test Customer
   - Invoice Date: Today
   - Due Date: Auto (30 days)
7. **Add product line:**
   - Label: Test Invoice
   - Quantity: 1
   - Unit Price: 10,000
8. **Click:** Confirm
9. **Invoice created!**

---

## **CONFIGURE GOLD TIER**

### **Update odoo_config.json**

```bash
notepad odoo_config.json
```

**Update with:**
```json
{
  "url": "http://localhost:8069",
  "db": "odoo",
  "username": "admin",
  "password": "admin",
  "timeout": 30
}
```

**Save and close.**

---

## **TEST INTEGRATION**

### **Test 1: MCP Server**
```bash
py test_odoo_mcp.py
```

**Expected:**
```
[OK] Config file found
[OK] OdooMCPServer created successfully
[OK] InvoiceRequest created
[OK] Available Odoo MCP Tools
```

---

### **Test 2: Connection**
```bash
py -c "import requests; r=requests.get('http://localhost:8069'); print('Status:', r.status_code)"
```

**Expected:**
```
Status: 200
```

---

### **Test 3: Create Invoice**
```bash
py create_odoo_invoice.py
```

**Select:** Option 1 (Create invoice)

---

## **TROUBLESHOOTING**

### **Issue 1: Cannot Connect to Odoo**

**Solution:**
```bash
# Check if Odoo is running
netstat -ano | findstr :8069

# If not running, start Odoo service
# Go to: Services → Odoo → Start
```

---

### **Issue 2: Database Error**

**Solution:**
1. Open: http://localhost:8069/web/database/manager
2. Delete old database
3. Create new: odoo

---

### **Issue 3: Invoicing App Not Found**

**Solution:**
1. Login to Odoo
2. Go to: Apps
3. Remove filter: "Apps"
4. Search: "Invoicing"
5. Install

---

### **Issue 4: MCP Connection Failed**

**Solution:**
```bash
# Verify config
type odoo_config.json

# Should show:
{
  "url": "http://localhost:8069",
  "db": "odoo",
  "username": "admin",
  "password": "admin"
}
```

---

## **INVOICE WORKFLOW**

### **Gold Tier Integration:**

```
Email Received (Gmail)
    ↓
Orchestrator Detects Invoice Request
    ↓
Creates InvoiceRequest
    ↓
Odoo MCP Server
    ↓
Creates Invoice in Odoo
    ↓
Sends Invoice to Customer
    ↓
Logs in Audit Logger
    ↓
Updates Dashboard
```

---

## **QUICK COMMANDS**

```bash
# Install Odoo
install_odoo.bat

# Create invoice
py create_odoo_invoice.py

# Test MCP Server
py test_odoo_mcp.py

# Check Odoo status
py -c "import requests; print(requests.get('http://localhost:8069').status_code)"

# Open Odoo
start http://localhost:8069

# Open dashboard
start http://localhost:5000
```

---

## **FILES CREATED**

| File | Purpose |
|------|---------|
| `install_odoo.bat` | Download & install guide |
| `create_odoo_invoice.py` | Create invoice script |
| `odoo_config.json` | Configuration |
| `ODOO_INVOICE_GUIDE.md` | This guide |

---

## **CONCLUSION**

✅ **Odoo Local Setup:** 10-15 minutes
✅ **Invoice Creation:** 1 minute
✅ **Gold Tier Integration:** Automatic

**Ready to create invoices!** 🚀
