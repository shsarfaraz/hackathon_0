# 🤖 AI Employee - Gold Tier

**Hackathon:** Personal AI Employee 2026  
**Tier:** Gold ✅  
**Status:** Complete & Ready for Submission

---

## 🚀 Quick Start (5 Minutes)

### Installation

```bash
# 1. Clone repository
git clone <your-repo-url>
cd Gold

# 2. Install dependencies
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

# 3. Setup environment
copy .env.example .env

# 4. Install Ollama (FREE AI)
# Download: https://ollama.ai
ollama run llama3.2

# 5. Start project
start_fresh.bat
```

### Open Dashboard

```
http://localhost:5000
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| **[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)** | **Complete setup guide (Roman Urdu + English)** |
| [SETUP_GUIDE.md](SETUP_GUIDE.md) | Detailed setup instructions |
| [GIT_DEPLOYMENT.md](GIT_DEPLOYMENT.md) | Git deployment guide |
| [OLLAMA_SETUP.md](OLLAMA_SETUP.md) | Ollama (FREE AI) setup |
| [README_GOLD.md](README_GOLD.md) | Gold Tier features |
| [QUICK_START.md](QUICK_START.md) | Quick start guide |

---

## ✨ Gold Tier Features

### ✅ All Silver Requirements
- ✅ Obsidian vault with Dashboard & Handbook
- ✅ Multiple Watchers (Gmail, WhatsApp, LinkedIn, FileSystem)
- ✅ LinkedIn auto-posting
- ✅ Claude reasoning loop with Plan.md
- ✅ MCP servers for external actions
- ✅ Human-in-the-loop approval workflow
- ✅ Scheduler
- ✅ Agent Skills

### ✅ Gold Tier Additions
- ✅ **Full cross-domain integration** (Personal + Business)
- ✅ **Odoo Accounting MCP Server**
- ✅ **Facebook & Instagram MCP Server**
- ✅ **Twitter (X) MCP Server**
- ✅ **AI Content Generator** (Ollama - FREE Unlimited)
- ✅ **Weekly CEO Briefings** (TESTED & WORKING)
- ✅ **Monthly CEO Briefings**
- ✅ **Error Recovery System**
- ✅ **Comprehensive Audit Logging**
- ✅ **Ralph Wiggum Loop** (autonomous tasks)
- ✅ **Web Approval Dashboard**

---

## 🎯 What's Included

### MCP Servers (5)
- ✅ Email MCP (Gmail)
- ✅ Browser MCP (Web automation)
- ✅ Odoo MCP (Accounting)
- ✅ Social Media MCP (Facebook/Instagram)
- ✅ Twitter MCP (Twitter/X)

### AI Features
- ✅ AI Content Generator (Ollama - FREE)
- ✅ Weekly CEO Briefings
- ✅ Monthly CEO Briefings
- ✅ Error Recovery
- ✅ Audit Logging

### Watchers (4)
- ✅ Gmail Watcher
- ✅ WhatsApp Watcher
- ✅ LinkedIn Watcher
- ✅ FileSystem Watcher

### Web Dashboard
- ✅ Approval Dashboard
- ✅ Twitter Post Creator
- ✅ Facebook/Instagram Post Creator
- ✅ AI Content Generator
- ✅ CEO Briefing Generator

---

## 📁 Project Structure

```
Gold/
├── .env                    # API keys (DO NOT COMMIT!)
├── .env.example            # Template
├── .gitignore              # Git rules
├── requirements.txt        # Dependencies
├── INSTALLATION_GUIDE.md   # Complete setup guide
├── README.md               # This file
│
├── approval_web.py         # Web dashboard
├── orchestrator.py         # AI coordinator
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
├── facebook_instagram_manual_poster.py
├── twitter_manual_poster.py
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

## 🔒 Security

### NEVER Commit These Files:
- `.env` - API keys
- `*_credentials.json` - OAuth credentials
- `*_token.json` - Access tokens
- `*_config.json` - Service configurations
- `whatsapp_session/` - Session files
- `linkedin_session/` - Session files

### Always Safe to Commit:
- `.env.example` - Template
- Python source code
- Documentation
- `requirements.txt`
- `.gitignore`

---

## 🧪 Testing

### Test Web Dashboard
```bash
python approval_web.py
# Open: http://localhost:5000
```

### Test CEO Briefing
```bash
python -c "from ceo_briefing_generator import CEOBriefingGenerator; g = CEOBriefingGenerator('./AI_Employee_Vault'); g.generate_weekly_briefing()"
```

### Test AI Content Generator
```bash
# 1. Start Ollama
ollama serve

# 2. Start web server
python approval_web.py

# 3. Open browser and test AI Content Generator
```

---

## 📋 Installation Checklist

```bash
□ Python 3.13+ installed
□ Git installed
□ Repository cloned
□ Virtual environment created
□ Virtual environment activated
□ Dependencies installed
□ Playwright browsers installed
□ .env file created
□ Ollama installed (recommended)
□ Ollama model downloaded (llama3.2)
□ Web dashboard running
```

---

## 🆘 Need Help?

### Common Issues:

**1. ModuleNotFoundError**
```bash
pip install -r requirements.txt --force-reinstall
```

**2. GEMINI_API_KEY not found**
```bash
# Check .env file exists
# Or use Ollama (FREE - no key needed)
```

**3. Ollama not found**
```bash
# Install from https://ollama.ai
ollama run llama3.2
```

**4. Port 5000 in use**
```bash
netstat -ano | findstr :5000
taskkill /F /PID <process_id>
```

### Documentation:
- [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) - Complete guide
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Setup instructions
- [GIT_DEPLOYMENT.md](GIT_DEPLOYMENT.md) - Git deployment
- [OLLAMA_SETUP.md](OLLAMA_SETUP.md) - Ollama setup

---

## 🏆 Gold Tier Submission Ready

### Requirements Status:
- ✅ All Silver requirements
- ✅ Full cross-domain integration
- ✅ Odoo accounting integration
- ✅ Facebook/Instagram integration
- ✅ Twitter (X) integration
- ✅ Multiple MCP servers
- ✅ Weekly CEO Briefing (TESTED)
- ✅ Error recovery system
- ✅ Comprehensive audit logging
- ✅ Ralph Wiggum loop
- ✅ Documentation complete
- ✅ All AI functionality as Agent Skills

### Files Ready:
- ✅ All Gold Tier code
- ✅ Complete documentation
- ✅ Setup guides (Roman Urdu + English)
- ✅ Git deployment ready
- ✅ Configuration templates

---

## 📞 Contact

**Documentation:** [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)  
**Issues:** Check [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md#troubleshooting)  
**Demo:** Run `start_fresh.bat` and visit http://localhost:5000

---

**🎉 Built for Hackathon 0: Building Autonomous FTEs 2026**

**Gold Tier - Complete & Ready!** ✅
