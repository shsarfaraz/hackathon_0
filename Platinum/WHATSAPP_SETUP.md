# WhatsApp Integration Setup Guide

## Current Status
✅ **Email working properly** - No changes needed
⚠️ **WhatsApp needs setup** - Browser integration working, but login required

## Problem
WhatsApp Web automation requires you to log in once by scanning a QR code.

## Solution Options

### Option 1: Use WhatsApp Web Automation (Current Setup)

**Step 1: First-time Login**
```bash
# Run the WhatsApp watcher manually
python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session
```

This will:
1. Open Chrome browser
2. Load WhatsApp Web
3. Show QR code

**Step 2: Scan QR Code**
1. Open WhatsApp on your phone
2. Go to Settings → Linked Devices
3. Tap "Link a Device"
4. Scan the QR code shown in browser

**Step 3: Session Saved**
- After scanning, your session is saved in `./whatsapp_session` folder
- Future runs will auto-login using saved session

**Step 4: Start Full System**
```bash
start_all.bat
```

---

### Option 2: Use Twilio WhatsApp Business API (Recommended for Production)

This is more reliable and doesn't require browser automation.

**Setup:**
1. Create account at [Twilio](https://www.twilio.com/)
2. Get WhatsApp-enabled number
3. Add credentials to `.env`:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

4. Install Twilio library:
```bash
pip install twilio
```

5. Use the Twilio watcher:
```bash
python whatsapp_twilio.py ./AI_Employee_Vault
```

**Benefits:**
- ✅ No browser needed
- ✅ More reliable
- ✅ Official WhatsApp API
- ✅ Can send replies programmatically

**Limitations:**
- Paid service (after free trial)
- Messages must follow WhatsApp templates

---

### Option 3: Manual Testing (Quick Test)

If you just want to test the system:

```bash
python test_whatsapp_manual.py
```

This creates test WhatsApp messages without needing actual WhatsApp integration.

---

## Troubleshooting

### Browser doesn't open
- Check if Chrome is installed: `C:\Program Files\Google\Chrome\Application\chrome.exe`
- Run: `playwright install chromium`

### QR code keeps showing
- Session not being saved properly
- Delete `./whatsapp_session` folder and try again
- Make sure you complete login within 60 seconds

### WhatsApp Web not loading
- Check internet connection
- WhatsApp Web might be temporarily unavailable
- Try refreshing the browser window

### Keywords not matching
Default keywords: `urgent`, `asap`, `invoice`, `payment`, `help`, `problem`, `question`, `need`, `now`

Edit `whatsapp_watcher.py` to add more keywords:
```python
self.keywords = ['urgent', 'asap', 'your_keyword']
```

---

## Current Configuration

- **Vault Path:** `./AI_Employee_Vault`
- **Session Path:** `./whatsapp_session`
- **Check Interval:** 30 seconds
- **Monitored Keywords:** urgent, asap, invoice, payment, help, problem, question, need, now

## Next Steps

1. **For immediate testing:** Use Option 3 (Manual Testing)
2. **For personal use:** Use Option 1 (WhatsApp Web with QR login)
3. **For business/production:** Use Option 2 (Twilio API)
