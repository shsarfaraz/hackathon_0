# AI Content Generator - Stable Setup Guide

## ⚡ Quick Fix for Inconsistent AI

### Problem:
- AI content sometimes generates, sometimes doesn't
- Takes too long
- Timeout errors

### Solution:

## 🚀 Step-by-Step Fix

### Step 1: Start Ollama Service (BEFORE using AI)

**Option A: Command Prompt**
```bash
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve
```

**Keep this window OPEN while using AI!**

**Option B: Double-click this file:**
```
start_ollama.bat
```

### Step 2: Load Model (First Time Only)

**New Command Prompt kholain:**
```bash
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" run phi3
```

**Wait for ">>>" prompt. Then type:**
```
exit
```

**Model ab loaded hai!**

### Step 3: Start Web Server

**New Command Prompt:**
```bash
cd E:\GenerativeAI\hackathon_0\Gold
.venv\Scripts\activate
python approval_web.py
```

### Step 4: Test AI

1. Open: http://localhost:5000
2. Go to: AI Content Generator
3. Subject: "Test"
4. Click: Generate AI Content
5. Wait 15-30 seconds

---

## ✅ Pre-Use Checklist (Every Time)

Before clicking "Generate AI Content":

```bash
□ Ollama service running (Step 1)
□ Model loaded at least once (Step 2)
□ Web server running (Step 3)
□ Wait 15-30 seconds for generation
```

---

## 🐛 Troubleshooting

### Issue: "Ollama not running"

**Solution:**
```bash
# Start Ollama service
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve

# Keep window open!
```

### Issue: "Request timed out"

**Solution:**
```bash
# Download phi3 model (faster)
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" run phi3

# Wait for download (5-10 min)
# Then type: exit
```

### Issue: "All models failed"

**Solution:**
```bash
# Check Ollama is running
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" list

# If error, restart Ollama:
# 1. Close all Ollama windows
# 2. Run: "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve
# 3. Try AI again
```

---

## ⚡ Quick Start Script

**Create file: `start_ai.bat`**

```batch
@echo off
echo Starting Ollama...
start "Ollama Service" "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" serve
timeout /t 5 /nobreak >nul

echo Starting Web Server...
cd E:\GenerativeAI\hackathon_0\Gold
.venv\Scripts\activate
python approval_web.py
```

**Double-click `start_ai.bat` every time!**

---

## 📊 Expected Performance

| Model | Speed | Quality | Size |
|-------|-------|---------|------|
| **phi3** | ⚡⚡⚡ Fast (15-30s) | Good | 2GB |
| **llama3.2** | ⚡⚡ Medium (30-60s) | Better | 2GB |

**Default:** phi3 (faster)
**Fallback:** llama3.2 (if phi3 fails)

---

## ✅ Success Indicators

AI is working properly when:

1. ✅ Ollama service running (check taskbar)
2. ✅ Model loaded (ran `ollama run phi3` once)
3. ✅ Web server running (port 5000)
4. ✅ Content generates in 15-60 seconds
5. ✅ No timeout errors

---

## 🎯 Quick Test

```bash
# 1. Test Ollama
"C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" list
# Should show: phi3, llama3.2

# 2. Test Generation
echo Hello | "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" run phi3
# Should reply in 5-10 seconds

# 3. Test Web AI
# Open: http://localhost:5000
# Generate content
# Should work in 15-60 seconds
```

---

## 📞 Still Having Issues?

### Check These:

1. **Ollama installed?**
   ```bash
   "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" --version
   ```

2. **Models downloaded?**
   ```bash
   "C:\Users\Moon\AppData\Local\Programs\Ollama\ollama.exe" list
   ```

3. **Service running?**
   ```bash
   powershell -Command "Invoke-WebRequest -Uri 'http://localhost:11434' -UseBasicParsing"
   ```

4. **Web server running?**
   ```bash
   netstat -ano | findstr :5000
   ```

---

## 🎉 Working Checklist

```bash
□ Ollama installed and running
□ phi3 model downloaded
□ llama3.2 model available
□ Web server running
□ AI generates content in 15-60 seconds
□ No timeout errors
□ Consistent generation
```

---

**🚀 AI should now work consistently!**

**If still having issues, run: `start_ai.bat`**
