# Gold Tier AI Employee - Quick Start Guide

## .bat Files Created

| File | Purpose | Command |
|------|---------|---------|
| `gold_tier_menu.bat` | **Interactive Menu** (Recommended) | Double-click |
| `start_all_services.bat` | **Start ALL Services** (Best) | Double-click |
| `test_gold_tier.bat` | Run Tests | Double-click |
| `start_approval_dashboard.bat` | Web Dashboard Only | Double-click |

---

## Quick Start

### Option 1: Interactive Menu
```
Double-click: gold_tier_menu.bat
```
Shows menu with all options

### Option 2: Start ALL Services (RECOMMENDED)
```
Double-click: start_all_services.bat
```
Opens 6 separate windows:
1. Gmail Watcher
2. WhatsApp Watcher
3. LinkedIn Watcher
4. FileSystem Watcher
5. AI Orchestrator
6. Web Approval Dashboard (main window)

### Option 3: Test System
```
Double-click: test_gold_tier.bat
```
Verifies all Gold Tier files

### Option 4: Web Dashboard Only
```
Double-click: start_approval_dashboard.bat
```
Starts approval web server only

---

## Web Dashboard Access

After starting services, open browser:
```
http://localhost:5000
```

---

## Gold Tier Features

✅ Email Approval (Gmail)
✅ WhatsApp Approval  
✅ LinkedIn Approval
✅ Odoo Accounting Approval
✅ Social Media (Facebook/Instagram) Approval
✅ Twitter (X) Approval
✅ CEO Briefing Approval
✅ Audit Logging (90-day retention)
✅ Error Recovery (Circuit Breakers)
✅ FileSystem Monitoring
✅ AI Orchestrator (Continuous)

---

## Service Details

### Gmail Watcher
- Monitors Gmail for new emails
- Creates approval requests in Pending_Approval
- Sends approved emails

### WhatsApp Watcher
- Monitors WhatsApp messages
- Creates approval requests
- Processes approved messages

### LinkedIn Watcher
- Monitors LinkedIn for opportunities
- Posts business updates
- Manages LinkedIn connections

### FileSystem Watcher
- Monitors Inbox folder
- Moves files to Needs_Action
- Triggers AI processing

### AI Orchestrator
- Coordinates all services
- Processes Needs_Action items
- Manages approvals
- Runs every 30 seconds

### Web Approval Dashboard
- Web interface for approvals
- Real-time status updates
- Filter by category
- Auto-refresh every 30 seconds

---

## Stop Services

**Individual Windows:** Close each window or press Ctrl+C

**Web Dashboard:** Press Ctrl+C in the command window

---

## Requirements

- Python 3.x installed
- All dependencies installed:
  ```
  pip install flask playwright google-generativeai pyyaml python-dotenv
  ```
- Environment variables configured in `.env`
- Playwright browsers installed:
  ```
  playwright install
  ```

---

## Troubleshooting

### Services not starting?
1. Run `test_gold_tier.bat` to verify files
2. Check Python is installed: `py --version`
3. Check dependencies: `pip list`

### Web Dashboard not loading?
1. Check if port 5000 is available
2. Try: `netstat -ano | findstr :5000`
3. Kill process if needed

### Gmail/WhatsApp not working?
1. Check `.env` file has correct credentials
2. Check log files in `AI_Employee_Vault/Logs/`
3. Verify API access

---

## Logs Location

All logs are stored in:
```
AI_Employee_Vault/Logs/
```

Check these files for debugging:
- `orchestrator_YYYYMMDD.log`
- `audit_YYYYMMDD.log`
- `error_recovery_YYYYMMDD.log`
- `watcher_*.log`

---

## First Time Setup

1. Run `test_gold_tier.bat`
2. Configure `.env` file with your API keys
3. Run `start_all_services.bat`
4. Open http://localhost:5000
5. Place test file in `AI_Employee_Vault/Inbox/`
6. Watch the system process it!
