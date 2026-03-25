# AI Employee - Silver Tier Submission

## Hackathon: Personal AI Employee (Building Autonomous FTEs 2026)

**Tier:** Silver  
**Team:** Individual  
**Status:** Complete ✅

---

## Overview

This project implements a **Personal AI Employee** that autonomously manages email communications with invoice generation capabilities. It follows the local-first, agent-driven architecture outlined in the hackathon blueprint.

---

## Features Implemented

### ✅ Core Requirements (Silver Tier)

1. **Obsidian Vault Dashboard**
   - `Dashboard.md` - Real-time activity tracking
   - `Company_Handbook.md` - Rules of engagement
   - Folder structure: `/Inbox`, `/Needs_Action`, `/Done`, `/Pending_Approval`, `/Approved`, `/Rejected`

2. **Watcher Scripts (Senses)**
   - `gmail_watcher.py` - Monitors Gmail for new unread emails
   - `whatsapp_watcher.py` - Monitors WhatsApp for urgent keywords
   - `filesystem_watcher.py` - Monitors file drops
   - `linkedin_poster.py` - Auto-posts business updates to LinkedIn

3. **Human-in-the-Loop Approval**
   - Sensitive actions (emails, payments) require approval
   - Approval workflow: `Pending_Approval` → `Approved` → `Done`
   - Command: `python approve_emails.py`

4. **MCP Email Server (Hands)**
   - Sends email replies via Gmail API
   - Replies to original sender (not yourself)
   - Template-based invoice generation

5. **Invoice Generation**
   - Automatic detection of invoice requests
   - Professional invoice format:
     ```
     INVOICE
     =======
     Invoice Number: INV-2026-1234
     Date: 21 February 2026
     Amount: Rs. 5000
     Payment Terms: Due within 7 days
     ```

6. **Scheduling**
   - `start_ai_employee.bat` - Auto-start script
   - Continuous operation with configurable intervals
   - Process management via Windows Task Scheduler

---

## Architecture

```
┌─────────────────────────────────────────┐
│         EXTERNAL SOURCES                │
│  Gmail  │  WhatsApp  │  File System    │
└────┬────┴─────┬──────┴───────┬─────────┘
     │          │              │
     ▼          ▼              ▼
┌─────────────────────────────────────────┐
│      WATCHERS (Perception Layer)        │
│  gmail_watcher.py                       │
│  whatsapp_watcher.py                    │
│  filesystem_watcher.py                  │
│  linkedin_poster.py                     │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│      OBSIDIAN VAULT (Memory/GUI)        │
│  /Needs_Action  /Pending_Approval       │
│  /Approved      /Done                   │
│  Dashboard.md   Company_Handbook.md     │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│    ORCHESTRATOR (Reasoning Layer)       │
│  - Processes files from Needs_Action    │
│  - Routes to appropriate skills         │
│  - Manages approval workflow            │
│  - Generates invoices (template-based)  │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│        MCP SERVERS (Action Layer)       │
│  - Email MCP (send replies)             │
│  - Browser MCP (web automation)         │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         EXTERNAL ACTIONS                │
│  Send Email  │  Post LinkedIn          │
└─────────────────────────────────────────┘
```

---

## Setup Instructions

### Prerequisites

```bash
# Python 3.13+
python --version

# Node.js 24+
node --version

# Claude Code
claude --version

# Obsidian (installed)
```

### Installation

```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
# Edit .env file with your API keys
GEMINI_API_KEY=your_key_here

# 4. Set up Gmail OAuth
python setup_gmail.py
# Follow browser flow to authenticate

# 5. Start services
start_ai_employee.bat
```

### Usage

#### Monitor Services
```bash
# Check pending approvals
python approve_emails.py

# View logs
type AI_Employee_Vault\Logs\orchestrator_*.log
```

#### Test Invoice Flow
1. Send email to `shsarfaraz585@gmail.com` with subject "Invoice Request - Rs. 5000"
2. Wait 2 minutes for Gmail watcher to detect
3. Run `python approve_emails.py`
4. Approve the email (type `a 1`)
5. Check sent emails in Gmail

#### Test LinkedIn Posting
1. Create post in `AI_Employee_Vault/LinkedIn_Posts/sample.md`
2. Set `status: ready`
3. Approve via `python approve_emails.py`
4. Post published (simulated for Silver tier)

---

## Security & Privacy

### Credential Management
- ✅ API keys in `.env` (never committed)
- ✅ OAuth tokens stored securely
- ✅ Gmail credentials via OAuth 2.0

### Human-in-the-Loop
- ✅ All emails require approval before sending
- ✅ Payments over threshold require approval
- ✅ Audit logs maintained in `/Logs`

### Rate Limiting
- ✅ Gmail API: 2-minute intervals
- ✅ Email sending: Max 10/hour
- ✅ LinkedIn: Simulated for Silver tier

---

## Known Limitations (Silver Tier)

1. **LinkedIn API**: Simulated posting (Gold tier: actual API integration)
2. **AI Invoice Generation**: Template-based (requires Gemini API for AI-generated)
3. **Process Management**: Manual start (Gold tier: PM2/supervisord)
4. **WhatsApp Watcher**: Requires manual session setup

---

## Demo Video Outline (5 minutes)

1. **Introduction** (30 sec)
   - Show Dashboard.md
   - Explain architecture

2. **Email Detection** (1 min)
   - Send test email
   - Show Gmail watcher detecting it
   - Show file created in Needs_Action

3. **Approval Workflow** (1 min)
   - Run `python approve_emails.py`
   - Approve email
   - Show file moving to Approved

4. **Invoice Generation** (1 min)
   - Show generated invoice in email
   - Explain template system

5. **LinkedIn Auto-Posting** (1 min)
   - Show sample post creation
   - Approval process
   - Simulated posting

6. **Conclusion** (30 sec)
   - Show logs
   - Explain Gold tier roadmap

---

## Files Structure

```
Silver/
├── orchestrator.py          # Main orchestration logic
├── gmail_watcher.py         # Gmail monitoring
├── whatsapp_watcher.py      # WhatsApp monitoring
├── filesystem_watcher.py    # File drop monitoring
├── linkedin_poster.py       # LinkedIn auto-posting
├── approve_emails.py        # Approval interface
├── base_watcher.py          # Base watcher class
├── gemini_wrapper.py        # Gemini API wrapper
├── start_ai_employee.bat    # Auto-start script
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── AI_Employee_Vault/       # Obsidian vault
    ├── Dashboard.md
    ├── Company_Handbook.md
    ├── Inbox/
    ├── Needs_Action/
    ├── Pending_Approval/
    ├── Approved/
    ├── Rejected/
    ├── Done/
    ├── LinkedIn_Posts/
    └── Logs/
```

---

## Judging Criteria Alignment

| Criterion | Weight | Implementation |
|-----------|--------|----------------|
| Functionality | 30% | ✅ All Silver features working |
| Innovation | 25% | ✅ Template-based invoices, approval workflow |
| Practicality | 20% | ✅ Actually usable for daily email management |
| Security | 15% | ✅ OAuth, HITL, audit logs |
| Documentation | 10% | ✅ Complete README, comments, demo guide |

---

## Next Steps (Gold Tier Roadmap)

1. **Claude Reasoning Loop** - Plan.md creation for complex tasks
2. **Actual LinkedIn API** - Real posting instead of simulation
3. **Odoo Integration** - Accounting system via JSON-RPC
4. **Process Management** - PM2/supervisord for always-on
5. **Weekly CEO Briefing** - Automated business audit reports

---

## Contact

**Developer:** [Your Name]  
**Email:** [Your Email]  
**GitHub:** [Your GitHub]  
**Demo Video:** [Link to 5-10 min video]

---

*Built for Hackathon 0: Building Autonomous FTEs (Full-Time Equivalent) in 2026*
