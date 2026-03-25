# Quick Fix Guide for Silver Tier Completion

## Issue 1: Gmail SMTP Error (555 Syntax Error)

**Root Cause:** Email address format is malformed or Gmail token expired

**Solution:**
```bash
# 1. Delete old token
del gmail_token.json

# 2. Re-run OAuth setup
python setup_gmail.py

# 3. Follow browser flow to get new token
# 4. Restart orchestrator
python orchestrator.py ./AI_Employee_Vault --continuous --interval 30
```

## Issue 2: LinkedIn Auto-Posting (Silver Requirement)

**Create:** `linkedin_poster.py`
```python
# Simple LinkedIn poster using LinkedIn API
# Posts business updates automatically
```

## Issue 3: Task Scheduler (Silver Requirement)

**Create:** `start_all.bat` for Windows:
```batch
@echo off
start python gmail_watcher.py ./AI_Employee_Vault gmail_credentials.json
start python orchestrator.py ./AI_Employee_Vault --continuous --interval 30
```

Then schedule via Task Scheduler to run at login.

## Issue 4: Plan.md Creator

Already partially implemented in `orchestrator.py` via `create_email_response_plan()`

---

## Silver Tier Demo Checklist:
- [ ] Gmail watcher detects new emails ✓
- [ ] Emails go to Pending_Approval ✓
- [ ] User approves via approve_emails.py ✓
- [ ] Invoice generated with template ✓
- [ ] Email sent to original sender (FIX THIS)
- [ ] Dashboard updated ✓
- [ ] LinkedIn auto-post (ADD THIS)
- [ ] Scheduled startup (ADD THIS)
