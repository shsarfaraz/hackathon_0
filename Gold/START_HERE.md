# Gold Tier - Quick Start Guide

## ✅ **RECOMMENDED: Start All Services**

### **Option 1: Fresh Start (Best)**
```bash
Double-click: start_fresh.bat
```
**Starts:**
- Gmail Watcher
- WhatsApp Watcher (new window)
- LinkedIn Watcher (new window)
- FileSystem Watcher (new window)
- AI Orchestrator (new window)
- Web Approval Dashboard (this window)

**Web Dashboard:** http://localhost:5000

---

### **Option 2: Interactive Menu**
```bash
Double-click: gold_tier_menu.bat
```
**Menu Options:**
- [1] Start ALL Services
- [2] Web Dashboard Only
- [3] Gmail Watcher Only
- [4] WhatsApp Watcher Only
- [5] Test WhatsApp (Simulate)
- [6] Run Tests
- [7] System Status
- [8] Fix Duplicate Issues
- [9] Exit

---

### **Option 3: Direct Batch Files**

| File | Purpose |
|------|---------|
| `start_fresh.bat` | **Start all services** (Recommended) |
| `start_gold_tier.bat` | Start all services (alternative) |
| `start_all_services.bat` | Start all services (direct) |
| `test_gold_tier.bat` | Run tests |
| `fix_duplicates.bat` | Clear duplicate issues |

---

## 🛠️ **Troubleshooting**

### **Services Not Starting?**

1. **Run Tests First:**
   ```bash
   test_gold_tier.bat
   ```

2. **Fix Duplicates:**
   ```bash
   fix_duplicates.bat
   ```

3. **Start Fresh:**
   ```bash
   start_fresh.bat
   ```

---

### **WhatsApp Not Working?**

**Test Mode (No QR Required):**
```bash
gold_tier_menu.bat → [5] Test WhatsApp (Simulate)
```

**Real WhatsApp (Requires QR Scan):**
```bash
gold_tier_menu.bat → [4] Start WhatsApp Watcher Only
```
- Browser khule ga
- QR code scan karein phone se
- WhatsApp → Settings → Linked Devices

---

### **Email Not Working?**

**Check Pending Emails:**
```bash
gold_tier_menu.bat → [3] Start Gmail Watcher Only
```

**Interactive Mode:**
```bash
py approve_emails.py
```

**Background Check:**
```bash
py approve_emails.py --background
```

---

### **Web Dashboard Issues?**

**Port 5000 Busy?**
```bash
netstat -ano | findstr :5000
```

**Kill Process:**
```bash
taskkill /F /PID [process_id]
```

**Restart Dashboard:**
```bash
py approval_web.py
```

---

## 📊 **Expected Behavior**

### **On Startup:**
1. ✅ 5 windows open (Gmail, WhatsApp, LinkedIn, FileSystem, Orchestrator)
2. ✅ Web dashboard opens at http://localhost:5000
3. ✅ Each window shows its status

### **Web Dashboard:**
- Shows pending approvals
- Filter by category (Email, WhatsApp, LinkedIn, etc.)
- Approve/Reject buttons
- Auto-refresh every 30 seconds
- "Approved Today" count (based on actual approval time)

### **When New Messages Arrive:**
- Gmail: New emails → Pending_Approval
- WhatsApp: Keyword messages → Pending_Approval
- LinkedIn: Opportunities → Needs_Action
- FileSystem: New files → Needs_Action

### **After Approve/Reject:**
- Approved → Moves to Approved folder
- Rejected → Moves to Rejected folder
- Won't appear again
- Count updates correctly

---

## 🧪 **Test Workflow**

1. **Start Services:**
   ```bash
   start_fresh.bat
   ```

2. **Create Test WhatsApp:**
   ```bash
   gold_tier_menu.bat → [5] Test WhatsApp
   ```

3. **Check Dashboard:**
   - Open http://localhost:5000
   - Should see test WhatsApp message
   - Click "Approve" or "Reject"

4. **Verify:**
   - Approved count should increase
   - File moves to Approved folder
   - Won't appear again on restart

5. **Restart Test:**
   - Stop services (Ctrl+C)
   - Run `start_fresh.bat` again
   - Old approved item should NOT reappear

---

## 📝 **Quick Commands**

```bash
# Start everything
start_fresh.bat

# Test system
test_gold_tier.bat

# Fix duplicates
fix_duplicates.bat

# Menu
gold_tier_menu.bat

# Individual services
py approve_emails.py          # Gmail interactive
py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
py approval_web.py            # Web dashboard only
```

---

## ✅ **Status: Ready to Use**

All issues fixed:
- ✅ Email working
- ✅ WhatsApp not repeating old messages
- ✅ Approved Today count persists
- ✅ No duplicates on restart

**Start with:** `start_fresh.bat` 🚀
