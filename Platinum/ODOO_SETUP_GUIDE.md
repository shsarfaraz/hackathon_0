# Odoo Local Setup Guide - FREE

## **Quick Setup (5 Minutes)**

### **Step 1: Download Odoo**

1. **Open:** https://www.odoo.com/page/download
2. **Click:** "Download" (Windows version)
3. **Save:** `odoo_17.0.exe` (or latest version)

---

### **Step 2: Install Odoo**

1. **Run the installer** (odoo_17.0.exe)
2. **Click:** Next → Next → Install
3. **Default location:** `C:\Program Files\Odoo`
4. **Wait:** Installation takes 2-3 minutes
5. **Finish:** Odoo will open in browser automatically

---

### **Step 3: Create Database**

1. **Browser will open:** http://localhost:8069
2. **Fill in the form:**
   - **Email:** admin@example.com
   - **Database Name:** odoo
   - **Password:** admin
   - **Phone:** (optional)
   - **Company Name:** (optional)
3. **Click:** "Create Database"
4. **Wait:** Database creation takes 1-2 minutes

---

### **Step 4: Install Accounting Apps**

1. **Login with:**
   - Email: admin@example.com
   - Password: admin

2. **Go to Apps:**
   - Click "Apps" in top menu

3. **Install these apps:**
   - **Invoicing** (Free)
   - **Accounting** (Free)
   - Click "Install" button

4. **Wait:** Apps will install in 1-2 minutes

---

### **Step 5: Configure Gold Tier**

**Option A - Run Script:**
```bash
py configure_odoo.py
```

**Option B - Manual Edit:**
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

### **Step 6: Test Connection**

```bash
py test_odoo.py
```

**Expected output:**
```
ODOO CONNECTION TEST
======================================================================
Config loaded:
  URL: http://localhost:8069
  DB: odoo
  Username: admin

Testing Odoo connection...

[TEST 1] Initializing Odoo MCP Server...
  ✓ Server initialized

TEST COMPLETE!
Odoo MCP Server is working!
```

---

## **Access Odoo**

**Open browser:**
```
http://localhost:8069
```

**Login:**
- Email: admin@example.com
- Password: admin

---

## **Use Odoo with Gold Tier**

### **Dashboard Integration:**

1. **Start Gold Tier:**
   ```bash
   quick_start.bat
   ```

2. **Open Dashboard:**
   ```
   http://localhost:5000
   ```

3. **Filter by Odoo:**
   - Click "📊 Odoo" button
   - View invoices/approvals

---

## **Common Issues & Solutions**

### **Issue 1: Odoo Won't Start**

**Solution:**
```bash
# Check if port 8069 is in use
netstat -ano | findstr :8069

# If in use, kill the process
taskkill /F /PID <PID_NUMBER>

# Restart Odoo service
# Go to: Services → Odoo → Restart
```

---

### **Issue 2: Can't Login**

**Solution:**
- Reset password in Odoo
- Go to: Settings → Users → Reset Password

---

### **Issue 3: Database Error**

**Solution:**
```bash
# Recreate database
# Go to: http://localhost:8069/web/database/manager
# Delete old database
# Create new one with name: odoo
```

---

### **Issue 4: Config Not Working**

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

## **Quick Commands**

```bash
# Configure Odoo
py configure_odoo.py

# Test connection
py test_odoo.py

# Check config
type odoo_config.json

# Open Odoo in browser
start http://localhost:8069

# Open dashboard
start http://localhost:5000
```

---

## **What You Get:**

✅ **Free Odoo ERP** (locally installed)
✅ **Accounting & Invoicing**
✅ **Gold Tier Integration**
✅ **Invoice Approval Workflow**
✅ **No Monthly Fees**

---

## **Need Help?**

Agar koi problem ho toh batao! 🚀
