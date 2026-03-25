# AI Employee - Gold Tier
## Complete Installation & Running Guide

**Roman Urdu + English** | **اردو + انگریزی**

---

## 📋 Table of Contents / فہرست

1. [System Requirements](#system-requirements)
2. [Git Se Download](#git-se-download)
3. [Installation Steps](#installation-steps)
4. [Running The Project](#running-the-project)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## 🖥️ System Requirements / سسٹم کی ضروریات

### Minimum Requirements / کم از کم ضروریات

| Component | Requirement |
|-----------|-------------|
| **OS** | Windows 10/11, Linux, or Mac |
| **RAM** | 8 GB (16 GB recommended) |
| **Storage** | 10 GB free space |
| **Internet** | Required for initial setup |

### Required Software / ضروری سافٹ ویئر

1. **Python 3.13+**
   - Download: https://www.python.org/downloads/
   - ✅ Installation ke waqt "Add Python to PATH" zaroor check karein

2. **Git**
   - Download: https://git-scm.com/
   - Default settings mein install karein

3. **Node.js 24+** (Optional)
   - Download: https://nodejs.org/

4. **Ollama** (For FREE AI)
   - Download: https://ollama.ai
   - Installation ke baad: `ollama run llama3.2`

---

## 📥 Git Se Download / گٹ سے ڈاؤن لوڈ

### Method 1: Git Clone (Recommended)

```bash
# Terminal ya Command Prompt kholain
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd Gold
```

### Method 2: ZIP Download

```bash
# GitHub par jayen
# "Code" button par click karein
# "Download ZIP" select karein
# ZIP file extract karein
# Extracted folder mein jayen
cd Gold
```

---

## ⚙️ Installation Steps / انسٹالیشن کے مراحل

### Step 1: Virtual Environment Banayen / Create Virtual Environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

✅ **Success Indicator:** Terminal ke shuru mein `(.venv)` dikhai de

---

### Step 2: Dependencies Install Karein / Install Dependencies

```bash
# Pip ko upgrade karein
python -m pip install --upgrade pip

# Saare dependencies install karein
pip install -r requirements.txt
```

⏱️ **Time:** 5-10 minutes (internet speed par depend karta hai)

---

### Step 3: Playwright Browsers Install Karein / Install Playwright

```bash
# Browser automation ke liye zaroori
playwright install chromium
```

⏱️ **Time:** 2-5 minutes

---

### Step 4: Environment Variables Set Karein / Environment Variables Set Karein

```bash
# .env.example file ko copy karein
# Windows:
copy .env.example .env

# Linux/Mac:
cp .env.example .env
```

**.env File Edit Karein:**
```bash
# Notepad mein kholain
notepad .env

# Ya kisi bhi text editor mein
```

**.env File Content:**
```env
# Gemini API Key (Optional - Agar Ollama use kar rahe hain)
GEMINI_API_KEY=your_gemini_api_key_here

# Ollama (Recommended - FREE Unlimited AI)
# Koi API key nahi chahiye! Bas Ollama install karein
```

---

### Step 5: Ollama Install Karein (FREE AI) / Install Ollama

**Windows:**
1. Visit: https://ollama.ai
2. "Download for Windows" click karein
3. `OllamaSetup.exe` run karein
4. Installation complete hone tak wait karein

**Model Download Karein:**
```bash
# Command Prompt ya PowerShell mein
ollama run llama3.2
```

⏱️ **Time:** 5-10 minutes (2GB download)

**Verify Karein:**
```bash
ollama list
# Output mein "llama3.2" dikhai dena chahiye
```

---

### Step 6: Obsidian Vault Setup Karein / Setup Obsidian Vault

```bash
# Required folders create karein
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

---

## ▶️ Running The Project / پروجیکٹ چلانا

### Option 1: Start All Services (Recommended) / تمام سروسز شروع کریں

**Windows:**
```bash
# Double-click karein:
start_fresh.bat

# Ya Command Prompt mein:
start_fresh.bat
```

**What it starts:**
- ✅ Gmail Watcher
- ✅ WhatsApp Watcher
- ✅ LinkedIn Watcher
- ✅ FileSystem Watcher
- ✅ AI Orchestrator
- ✅ Web Approval Dashboard

---

### Option 2: Web Dashboard Only / صرف ویب ڈیش بورڈ

```bash
# Virtual environment activate karein
.venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Web server start karein
python approval_web.py
```

**Open Browser:**
```
http://localhost:5000
```

---

### Option 3: Individual Components / انفرادی اجزاء

```bash
# Gmail Watcher
python run_gmail_watcher.py

# WhatsApp Watcher
python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session

# LinkedIn Watcher
python linkedin_watcher.py ./AI_Employee_Vault

# AI Orchestrator
python orchestrator.py AI_Employee_Vault --continuous --interval 30
```

---

## ✅ Testing / ٹیسٹنگ

### Test 1: Web Dashboard / ویب ڈیش بورڈ ٹیسٹ

```bash
# Server start karein
python approval_web.py

# Browser mein jayen
http://localhost:5000
```

**Expected Result:**
- ✅ Dashboard dikhai de
- ✅ Pending approvals dikhein
- ✅ Quick Actions section ho

---

### Test 2: CEO Briefing / سی ای او بریفنگ ٹیسٹ

```bash
# Command run karein
python -c "from ceo_briefing_generator import CEOBriefingGenerator; g = CEOBriefingGenerator('./AI_Employee_Vault'); g.generate_weekly_briefing()"
```

**Expected Result:**
- ✅ Briefing generate ho
- ✅ `AI_Employee_Vault/Briefings/` folder mein file save ho

---

### Test 3: AI Content Generator / اے آئی کنٹینٹ جنریٹر ٹیسٹ

```bash
# Pehle Ollama start karein
ollama serve

# Phir web server start karein
python approval_web.py

# Browser mein jayen
http://localhost:5000

# AI Content Generator section mein:
# Subject: "Test Post"
# Click: Generate AI Content
```

**Expected Result:**
- ✅ AI content generate kare
- ✅ Twitter aur Facebook/Instagram posts dikhein

---

### Test 4: Twitter Integration / ٹوئٹر انٹیگریشن ٹیسٹ

```bash
# Manual poster test karein
python twitter_manual_poster.py --yes
```

**Expected Result:**
- ✅ Twitter compose page open ho

---

### Test 5: Facebook/Instagram / فیس بک انسٹاگرام ٹیسٹ

```bash
# Manual poster test karein
python facebook_instagram_manual_poster.py --yes
```

**Expected Result:**
- ✅ Facebook/Instagram pages open hon

---

## 🐛 Troubleshooting / مسائل کا حل

### Issue 1: ModuleNotFoundError / ماڈیول نہیں ملا

**Error:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```bash
# Virtual environment activate karein
.venv\Scripts\activate

# Dependencies dobara install karein
pip install -r requirements.txt --force-reinstall
```

---

### Issue 2: GEMINI_API_KEY Error / جیمنی API کی غلطی

**Error:**
```
ValueError: GEMINI_API_KEY not found in .env file
```

**Solution:**
```bash
# .env file check karein
notepad .env

# API key add karein (ya Ollama use karein)
GEMINI_API_KEY=your_key_here

# Ya Ollama use karein (FREE - no key needed)
```

---

### Issue 3: Ollama Not Found / اولاما نہیں ملا

**Error:**
```
'ollama' is not recognized as a command
```

**Solution:**
```bash
# Ollama dobara install karein
# Download: https://ollama.ai

# Ya full path use karein
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" run llama3.2
```

---

### Issue 4: Port 5000 Already in Use / پورٹ پہلے سے استعمال میں

**Error:**
```
OSError: [WinError 10013] Port 5000 already in use
```

**Solution:**
```bash
# Process dhundain
netstat -ano | findstr :5000

# Process kill karein
taskkill /F /PID <process_id>

# Ya different port use karein
python approval_web.py --port 5001
```

---

### Issue 5: Playwright Not Installed / پلے رائٹ انسٹال نہیں

**Error:**
```
playwright._impl._api_types.Error: Executable doesn't exist
```

**Solution:**
```bash
# Playwright browsers install karein
playwright install chromium
```

---

### Issue 6: Virtual Environment Activate Nahi Ho Raha

**Windows Error:**
```
cannot be loaded because running scripts is disabled
```

**Solution:**
```powershell
# PowerShell as Administrator kholain
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Phir try karein
.venv\Scripts\activate
```

---

## 📁 Project Structure / پروجیکٹ کی ساخت

```
Gold/
├── .env                    # API keys (DO NOT SHARE!)
├── .env.example            # Template
├── .gitignore              # Git rules
├── requirements.txt        # Python dependencies
├── INSTALLATION_GUIDE.md   # This file
├── README.md               # Documentation
│
├── approval_web.py         # Web dashboard
├── orchestrator.py         # Main AI coordinator
├── ceo_briefing_generator.py  # CEO briefings
├── gemini_wrapper.py       # AI wrapper (Ollama + Gemini)
│
├── mcp_servers/            # MCP servers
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
└── start_fresh.bat         # Start all services
```

---

## 🚀 Quick Start Commands / فوری شروعات کے کمانڈز

### Fresh Installation / نئی انسٹالیشن

```bash
# 1. Clone repository
git clone <your-repo-url>
cd Gold

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 4. Setup environment
copy .env.example .env

# 5. Install Ollama (FREE AI)
# Download from: https://ollama.ai
ollama run llama3.2

# 6. Start project
start_fresh.bat

# 7. Open browser
# http://localhost:5000
```

---

### Daily Use / روزانہ استعمال

```bash
# 1. Virtual environment activate karein
.venv\Scripts\activate

# 2. Start services
start_fresh.bat

# 3. Open browser
# http://localhost:5000

# 4. Stop services (Ctrl+C)
```

---

## ✅ Installation Checklist / انسٹالیشن چیک لسٹ

```bash
□ Python 3.13+ installed
□ Git installed
□ Repository cloned/extracted
□ Virtual environment created
□ Virtual environment activated
□ Dependencies installed (pip install -r requirements.txt)
□ Playwright browsers installed
□ .env file created
□ Ollama installed (optional but recommended)
□ Ollama model downloaded (llama3.2)
□ Test scripts passed
□ Web dashboard running
```

---

## 📞 Support / مدد

### Documentation Files / دستاویزات

- `README.md` - Main documentation
- `README_GOLD.md` - Gold Tier features
- `SETUP_GUIDE.md` - Detailed setup guide
- `GIT_DEPLOYMENT.md` - Git deployment guide
- `OLLAMA_SETUP.md` - Ollama setup guide
- `INSTALLATION_GUIDE.md` - This file

### Common Issues / عام مسائل

1. **Dependencies issue:** `pip install -r requirements.txt --force-reinstall`
2. **API key issue:** Check `.env` file exists
3. **Ollama issue:** `ollama serve` run karein
4. **Port issue:** Different port use karein

---

## 🎉 Success Indicators / کامیابی کی نشانیاں

Installation successful hai agar:

1. ✅ No errors in `pip install -r requirements.txt`
2. ✅ `playwright install chromium` completed
3. ✅ `.env` file created
4. ✅ Ollama running (`ollama list` shows llama3.2)
5. ✅ Web dashboard opens at http://localhost:5000
6. ✅ AI Content Generator works
7. ✅ CEO Briefing generates successfully

---

**🎊 Congratulations! Aapka AI Employee ready hai!**

**Happy Automating! خوش خودکار کاری!** 🚀🤖
