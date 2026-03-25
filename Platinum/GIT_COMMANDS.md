# Git Upload Commands / گٹ اپلوڈ کمانڈز

## 📤 Upload to Git / گٹ پر اپلوڈ

### Step 1: Initialize Git (First Time Only)

```bash
cd E:\GenerativeAI\hackathon_0\Gold
git init
```

### Step 2: Add All Files

```bash
git add .
```

### Step 3: Commit

```bash
git commit -m "Gold Tier - Complete AI Employee with FREE Unlimited AI"
```

### Step 4: Add Remote Repository

```bash
# GitHub par new repository banayen
# Phir yeh command run karein:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

### Step 5: Push to Git

```bash
git branch -M main
git push -u origin main
```

---

## 📥 Download from Git / گٹ سے ڈاؤن لوڈ

### On New System / نئے سسٹم پر

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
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

---

## 🔄 Update Existing Installation / موجودہ انسٹالیشن اپ ڈیٹ

```bash
# Changes push karne ke liye
git add .
git commit -m "Latest updates"
git push origin main

# Changes pull karne ke liye
git pull origin main
```

---

## ⚠️ Important Notes / اہم نوٹس

### NEVER Commit These / یہ کبھی کمٹ نہ کریں:

```bash
.env                    # API keys
*_credentials.json      # OAuth credentials
*_token.json            # Access tokens
*_config.json           # Service configs
whatsapp_session/       # Session files
linkedin_session/       # Session files
AI_Employee_Vault/Done/ # Processed files
AI_Employee_Vault/Logs/ # Log files
```

### Always Safe to Commit / ہمیشہ کمٹ کرنے کے لیے محفوظ:

```bash
.env.example            # Template
*.py                    # Python files
*.md                    # Documentation
requirements.txt        # Dependencies
.gitignore              # Git rules
start_fresh.bat         # Batch files
AI_Employee_Vault/*.md  # Vault structure
```

---

## 📋 Complete Git Workflow / مکمل گٹ ورک فلو

### First Time Setup / پہلی بار سیٹ اپ

```bash
# 1. Navigate to project
cd E:\GenerativeAI\hackathon_0\Gold

# 2. Initialize git
git init

# 3. Add all files
git add .

# 4. Commit
git commit -m "Initial commit - Gold Tier Complete"

# 5. Create GitHub repository (on github.com)
# Visit: https://github.com/new
# Create new repository

# 6. Add remote
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# 7. Push
git push -u origin main
```

### Regular Updates / باقاعدہ اپ ڈیٹس

```bash
# 1. Make changes
# Edit files, add features, etc.

# 2. Stage changes
git add .

# 3. Commit with message
git commit -m "Added new feature: AI Content Generator"

# 4. Push to GitHub
git push origin main
```

### On Another Computer / دوسرے کمپیوٹر پر

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd Gold

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 4. Setup environment
copy .env.example .env

# 5. Install Ollama
# Download from: https://ollama.ai
ollama run llama3.2

# 6. Start project
start_fresh.bat
```

---

## 🎯 Quick Reference / فوری حوالہ

| Command | Description / تفصیل |
|---------|-------------------|
| `git init` | Initialize git repository |
| `git add .` | Add all files to staging |
| `git commit -m "msg"` | Commit with message |
| `git push origin main` | Push to GitHub |
| `git pull origin main` | Pull from GitHub |
| `git clone <url>` | Clone repository |
| `git status` | Check git status |
| `git log` | View commit history |

---

## ✅ Pre-Upload Checklist / اپلوڈ سے پہلے چیک لسٹ

```bash
□ .env file deleted or in .gitignore
□ No credentials in repository
□ No session files in repository
□ All .py files included
□ requirements.txt updated
□ Documentation complete
□ .gitignore properly configured
□ Test installation on new system
```

---

## 🔒 Security Check / سیکیورٹی چیک

Before pushing to Git, verify:

```bash
# Check for .env file
dir .env
# Should NOT exist or be in .gitignore

# Check for credentials
dir *_credentials.json
# Should NOT exist

# Check .gitignore
cat .gitignore
# Should include all sensitive files
```

---

**🎉 Ready to Upload! / اپلوڈ کے لیے تیار!**

Push your project to Git and share it with the world! 🚀
