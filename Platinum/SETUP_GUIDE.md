# AI Employee - Gold Tier - Complete Setup Guide

**For:** New System Setup / Git Clone / Fresh Installation

**Time Required:** 15-20 minutes

---

## 📋 Prerequisites

Before starting, ensure you have:

### 1. Python 3.13+ (Required)
```bash
# Check if installed
python --version

# Download from: https://www.python.org/downloads/
# ✅ Make sure to check "Add Python to PATH" during installation
```

### 2. Node.js 24+ (Required for some features)
```bash
# Check if installed
node --version

# Download from: https://nodejs.org/
```

### 3. Git (Required for cloning)
```bash
# Check if installed
git --version

# Download from: https://git-scm.com/
```

### 4. Obsidian (Optional but Recommended)
```bash
# Download from: https://obsidian.md/
# For viewing the AI Employee Vault
```

---

## 🚀 Installation Steps

### Step 1: Clone/Download Repository

```bash
# Clone from Git
git clone <your-repository-url>
cd Gold

# OR extract downloaded ZIP
cd Gold
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

**You should see `(.venv)` in your terminal prompt.**

### Step 3: Install Python Dependencies

```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

### Step 4: Install Playwright Browsers

```bash
# Required for WhatsApp and LinkedIn watchers
playwright install chromium
```

### Step 5: Set Up Environment Variables

```bash
# Copy example file
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac

# Edit .env file and add your API keys
# At minimum, add your Gemini API key
```

**Get Gemini API Key:**
1. Go to: https://makersuite.google.com/app/apikey
2. Create API key
3. Copy and paste into `.env` file

### Step 6: Initialize Obsidian Vault

```bash
# The vault folder should already exist
# If not, create it:
mkdir AI_Employee_Vault

# Create required folders:
mkdir AI_Employee_Vault\Inbox
mkdir AI_Employee_Vault\Needs_Action
mkdir AI_Employee_Vault\Pending_Approval
mkdir AI_Employee_Vault\Approved
mkdir AI_Employee_Vault\Done
mkdir AI_Employee_Vault\Briefings
mkdir AI_Employee_Vault\Reports
mkdir AI_Employee_Vault\Logs
mkdir AI_Employee_Vault\Plans
mkdir AI_Employee_Vault\Skills
```

### Step 7: Verify Installation

```bash
# Test if all imports work
python -c "from approval_web import app; print('✅ Flask app OK')"
python -c "from ceo_briefing_generator import CEOBriefingGenerator; print('✅ CEO Briefing OK')"
python -c "from gemini_wrapper import GeminiWrapper; print('✅ Gemini Wrapper OK')"
```

---

## ⚙️ Configuration (Optional Features)

### Gmail Integration (Optional)

```bash
# Run Gmail setup
py setup_gmail.py

# Follow the instructions to authenticate
# This will create gmail_credentials.json and gmail_token.json
```

### Twitter Integration (Optional)

```bash
# 1. Get Twitter Developer credentials from https://developer.twitter.com/
# 2. Create twitter_config.json:
{
  "api_key": "YOUR_API_KEY",
  "api_secret": "YOUR_API_SECRET",
  "bearer_token": "YOUR_BEARER_TOKEN",
  "access_token": "YOUR_ACCESS_TOKEN",
  "access_token_secret": "YOUR_ACCESS_TOKEN_SECRET",
  "timeout": 30
}
```

### Facebook/Instagram Integration (Optional)

```bash
# 1. Get Meta Developer credentials from https://developers.facebook.com/
# 2. Create social_media_config.json:
{
  "facebook_app_id": "YOUR_APP_ID",
  "facebook_app_secret": "YOUR_APP_SECRET",
  "facebook_page_access_token": "YOUR_PAGE_ACCESS_TOKEN",
  "instagram_business_account_id": "YOUR_IG_ACCOUNT_ID",
  "timeout": 30
}
```

### Odoo Accounting Integration (Optional)

```bash
# 1. Install Odoo Community Edition (https://www.odoo.com/)
# 2. Create odoo_config.json:
{
  "url": "http://localhost:8069",
  "db": "odoo",
  "username": "admin",
  "password": "your_password",
  "timeout": 30
}
```

---

## ▶️ Running the System

### Option 1: Start All Services (Recommended)

```bash
# Windows
start_fresh.bat

# This starts:
# - Gmail Watcher
# - WhatsApp Watcher
# - LinkedIn Watcher
# - FileSystem Watcher
# - AI Orchestrator
# - Web Approval Dashboard
```

### Option 2: Web Dashboard Only

```bash
py approval_web.py

# Open browser: http://localhost:5000
```

### Option 3: Individual Components

```bash
# Gmail Watcher
py run_gmail_watcher.py

# WhatsApp Watcher
py whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session

# LinkedIn Watcher
py linkedin_watcher.py ./AI_Employee_Vault

# Orchestrator
py orchestrator.py AI_Employee_Vault --continuous --interval 30
```

---

## ✅ Quick Test

### Test 1: Web Dashboard
```bash
py approval_web.py
# Open: http://localhost:5000
# You should see the dashboard
```

### Test 2: CEO Briefing
```bash
py -c "from ceo_briefing_generator import CEOBriefingGenerator; g = CEOBriefingGenerator('./AI_Employee_Vault'); g.generate_weekly_briefing()"
# Check: AI_Employee_Vault/Briefings/
```

### Test 3: AI Content Generator
```bash
# Open dashboard → AI Content Generator
# Enter subject: "Test Post"
# Click: Generate AI Content
```

---

## 🐛 Troubleshooting

### Issue: `ModuleNotFoundError: No module named '...'`
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: `Playwright not installed`
```bash
# Solution: Install browsers
playwright install chromium
```

### Issue: `GEMINI_API_KEY not found`
```bash
# Solution: Check .env file exists and has the key
# Copy .env.example to .env and add your key
```

### Issue: `Port 5000 already in use`
```bash
# Windows: Find and kill process
netstat -ano | findstr :5000
taskkill /F /PID <process_id>

# Or use different port:
py approval_web.py --port 5001
```

### Issue: `Permission denied` errors
```bash
# Run as Administrator (Windows)
# Or use sudo (Linux/Mac)
```

---

## 📁 Project Structure

```
Gold/
├── .env                    # Your API keys (DO NOT COMMIT!)
├── .env.example            # Template for .env
├── .gitignore              # Git ignore rules
├── requirements.txt        # Python dependencies
├── README.md               # Main documentation
├── SETUP_GUIDE.md          # This file
│
├── approval_web.py         # Web dashboard
├── orchestrator.py         # Main AI coordinator
├── ceo_briefing_generator.py  # Weekly/Monthly briefings
├── gemini_wrapper.py       # Gemini API wrapper
│
├── mcp_servers/            # MCP server implementations
│   ├── email_mcp.py
│   ├── browser_mcp.py
│   ├── odoo_mcp.py
│   ├── social_media_mcp.py
│   └── twitter_mcp.py
│
├── AI_Employee_Vault/      # Obsidian vault
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── Briefings/
│   ├── Reports/
│   ├── Logs/
│   └── ...
│
└── ... (other files)
```

---

## 🔒 Security Notes

### NEVER Commit These Files:
- `.env` - Contains API keys
- `*_credentials.json` - OAuth credentials
- `*_token.json` - Access tokens
- `*_config.json` - Service configurations with secrets
- `whatsapp_session/` - WhatsApp session data
- `linkedin_session/` - LinkedIn session data

### Always Safe to Commit:
- `.env.example` - Template without values
- Python source code (`.py` files)
- Documentation (`.md` files)
- `requirements.txt`
- `.gitignore`

---

## 📞 Support

### Documentation:
- `README.md` - Overview and features
- `README_GOLD.md` - Gold Tier specific docs
- `QUICK_START.md` - Quick start guide
- `SETUP_GUIDE.md` - This file

### Common Issues:
1. Check `.env` file exists and has API keys
2. Ensure virtual environment is activated
3. Verify all dependencies are installed
4. Check logs in `AI_Employee_Vault/Logs/`

---

## ✅ Setup Checklist

- [ ] Python 3.13+ installed
- [ ] Node.js 24+ installed
- [ ] Git installed
- [ ] Repository cloned/extracted
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Playwright browsers installed
- [ ] `.env` file created from `.env.example`
- [ ] Gemini API key added to `.env`
- [ ] Obsidian vault initialized
- [ ] Test run successful

---

**🎉 Congratulations! Your AI Employee is ready to use!**

For usage instructions, see `README.md` or `QUICK_START.md`.
