# Ollama Setup Guide - FREE Unlimited AI

**Problem:** Google Gemini API quota exceeded / API key limits

**Solution:** Ollama - **Local, FREE, UNLIMITED** AI!

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Download Ollama

**Windows:**
1. Visit: https://ollama.ai
2. Click "Download for Windows"
3. Run installer
4. Wait for installation

### Step 2: Install Llama 3.2 Model

```bash
# Open Command Prompt or PowerShell
ollama run llama3.2
```

**First time download:** ~2GB (takes 2-5 minutes)

### Step 3: Verify Installation

```bash
# Test Ollama
ollama list

# Should show:
# NAME          ID              SIZE      MODIFIED
# llama3.2      ...             2.0 GB    ...
```

### Step 4: Test AI Content Generator

```bash
# Start the web server
cd E:\GenerativeAI\hackathon_0\Gold
.venv\Scripts\activate
python approval_web.py

# Open browser: http://localhost:5000
# Go to: AI Content Generator section
# Enter subject and click Generate
```

---

## ✅ Benefits of Ollama

| Feature | Gemini API | Ollama |
|---------|------------|--------|
| **Cost** | Free tier limited | ✅ FREE Unlimited |
| **Quota** | Daily limits | ✅ No limits |
| **API Key** | Required | ✅ Not needed |
| **Privacy** | Cloud processing | ✅ Local only |
| **Speed** | Network dependent | ✅ Fast (local) |
| **Availability** | Internet required | ✅ Works offline |

---

## 🛠️ Troubleshooting

### Issue: "Ollama not running"

**Solution:**
```bash
# Start Ollama service
ollama serve

# In another terminal, run model
ollama run llama3.2
```

### Issue: "Model not found"

**Solution:**
```bash
# Download model
ollama pull llama3.2
```

### Issue: "Connection refused"

**Solution:**
```bash
# Check if Ollama is running
ollama list

# If not running, start it
ollama serve
```

### Issue: Slow responses

**Solution:**
- Use smaller model: `ollama run phi3` (1.8GB)
- Or use: `ollama run mistral` (4GB)

---

## 📦 Alternative Models

```bash
# Lightweight (fast, less smart)
ollama run phi3           # 1.8GB
ollama run tinyllama      # 0.6GB

# Balanced (recommended)
ollama run llama3.2       # 2.0GB
ollama run mistral        # 4.0GB

# Heavy (smartest, slower)
ollama run llama3.1       # 8.0GB
ollama run mixtral        # 12GB
```

---

## 🔧 Switch Models

Edit `gemini_wrapper.py`:

```python
# Line ~115: Change model name
payload = {
    "model": "llama3.2",  # Change to: phi3, mistral, etc.
    ...
}
```

---

## ✅ Verification Checklist

```bash
□ Ollama installed
□ Model downloaded (llama3.2)
□ Ollama running (ollama serve)
□ Test query works (ollama run llama3.2)
□ Web server started
□ AI Content Generator tested
□ Content generated successfully
```

---

## 🎯 Quick Start Commands

```bash
# 1. Install Ollama
# Download from https://ollama.ai

# 2. Install model
ollama run llama3.2

# 3. Keep Ollama running in background
ollama serve

# 4. Start web server
cd E:\GenerativeAI\hackathon_0\Gold
.venv\Scripts\activate
python approval_web.py

# 5. Test AI Content Generator
# Open: http://localhost:5000
# Subject: "AI Product Launch"
# Click: Generate AI Content
```

---

## 💡 Pro Tips

1. **Auto-start Ollama:**
   - Add to Windows Startup
   - Or use Task Scheduler

2. **Use smaller models for speed:**
   - `phi3` for quick drafts
   - `llama3.2` for quality

3. **Keep Ollama running:**
   - Run `ollama serve` in background
   - Don't close the terminal

4. **Update models:**
   ```bash
   ollama pull llama3.2  # Get latest version
   ```

---

## 🆘 Still Having Issues?

### Check Ollama Status:
```bash
ollama list
ollama show llama3.2
```

### Check Logs:
```bash
# Ollama logs
ollama serve --debug

# Web server logs
# Check AI_Employee_Vault/Logs/
```

### Manual Test:
```bash
# Direct Ollama test
curl http://localhost:11434/api/generate -d "{\"model\":\"llama3.2\",\"prompt\":\"Hello\",\"stream\":false}"
```

---

**🎉 With Ollama, you have UNLIMITED FREE AI for your AI Employee!**

No more quota errors, no API keys, completely private! 🚀
