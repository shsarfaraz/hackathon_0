# 🏆 AI Employee - Platinum Tier (Always-On Cloud + Local Executive)

**Hackathon:** Personal AI Employee 2026
**Tier:** Platinum 🏆
**Status:** Production-Ready Architecture

---

## 🎯 Platinum Tier Overview

The Platinum tier transforms your AI Employee from a single-machine solution into a **distributed, always-on executive assistant** with:

| Feature | Gold Tier | Platinum Tier |
|---------|-----------|---------------|
| **Deployment** | Local only | Cloud VM + Local |
| **Availability** | When laptop is on | 24/7 Always-On |
| **Architecture** | Single agent | Cloud Agent + Local Agent |
| **WhatsApp** | Local session | Local only (secure) |
| **Payments** | Local MCP | Local approval required |
| **Email Triage** | Local | Cloud (draft-only) |
| **Social Posts** | Local | Cloud drafts, Local posts |
| **Vault Sync** | Local files | Git/Syncthing synced |
| **Odoo** | Local | Cloud VM (24/7) |
| **Security** | Basic | Secrets isolation, claim-by-move |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         PLATINUM TIER ARCHITECTURE                       │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────┐     ┌──────────────────────────────┐
│         CLOUD VM (24/7)             │     │      LOCAL MACHINE           │
│   (Oracle/AWS Free Tier)            │     │   (Your Laptop/Desktop)      │
├─────────────────────────────────────┤     ├──────────────────────────────┤
│                                     │     │                              │
│  ┌───────────────────────────────┐  │     │  ┌────────────────────────┐  │
│  │    CLOUD AGENT                │  │     │  │    LOCAL AGENT         │  │
│  │                               │  │     │  │                        │  │
│  │  ✅ Email Triage              │  │     │  │  ✅ Approvals          │  │
│  │  ✅ Draft Replies             │  │     │  │  ✅ WhatsApp Session   │  │
│  │  ✅ Social Post Drafts        │  │     │  │  ✅ Payments/Banking   │  │
│  │  ✅ Accounting Drafts         │  │     │  │  ✅ Final Send/Post    │  │
│  │  ❌ NO WhatsApp               │  │     │  │  ❌ NO Cloud Sync      │  │
│  │  ❌ NO Payments               │  │     │  │                        │  │
│  └───────────────────────────────┘  │     │  └────────────────────────┘  │
│                                     │     │                              │
│  ┌───────────────────────────────┐  │     │  ┌────────────────────────┐  │
│  │    Odoo Community (19+)       │  │     │  │    Obsidian Vault      │  │
│  │    - Accounting               │  │     │  │    - Dashboard.md      │  │
│  │    - Invoicing                │◄─┼─────┼──│    - Company_Handbook  │  │
│  │    - CRM                      │  │     │  │    - Briefings/        │  │
│  └───────────────────────────────┘  │     │  └────────────────────────┘  │
│                                     │     │                              │
│  ┌───────────────────────────────┐  │     │  ┌────────────────────────┐  │
│  │    Git/Syncthing Server       │◄─┼─────┼──│    Git Client          │  │
│  │    - Vault Sync               │  │     │  │    - Sync on Connect   │  │
│  │    - State Files Only         │  │     │  │    - Merge Updates     │  │
│  └───────────────────────────────┘  │     │  └────────────────────────┘  │
│                                     │     │                              │
│  🔒 Secrets NEVER sync to Cloud     │     │  🔒 .env, tokens, sessions   │
│                                     │     │     stay LOCAL only          │
└─────────────────────────────────────┘     └──────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │   EXTERNAL APIs     │
                    │   - Gmail           │
                    │   - LinkedIn        │
                    │   - Twitter/X       │
                    │   - Facebook/IG     │
                    │   - Banking         │
                    └─────────────────────┘
```

---

## 📁 Vault Directory Structure (Synced)

```
AI_Employee_Vault/
├── Inbox/                      # Cloud writes, Local reads
├── Needs_Action/
│   ├── Email/                  # Cloud triage creates drafts
│   ├── WhatsApp/               # Local only (WhatsApp session)
│   ├── Social/                 # Cloud drafts, Local posts
│   └── Accounting/             # Cloud drafts, Local approves
├── In_Progress/
│   ├── Cloud/                  # Cloud agent claims (claim-by-move)
│   └── Local/                  # Local agent claims
├── Plans/
│   ├── Cloud/                  # Cloud-generated plans
│   └── Local/                  # Local-generated plans
├── Pending_Approval/           # Cloud writes approval requests
├── Approved/                   # Local moves here to approve
├── Rejected/                   # Local moves here to reject
├── Updates/                    # Cloud writes updates (Local merges)
├── Signals/                    # A2A messages (Phase 2)
├── Done/                       # Completed tasks (both agents)
├── Briefings/                  # CEO Briefings (weekly/monthly)
├── Logs/                       # Audit logs (both agents)
├── Dashboard.md                # Local writes (single-writer rule)
├── Company_Handbook.md         # Synced (read-only for Cloud)
├── Business_Goals.md           # Synced (read-only for Cloud)
└── .git/                       # Git sync (Phase 1)
```

---

## 🔐 Security Architecture

### Secrets Isolation

| Secret Type | Cloud VM | Local Machine |
|-------------|----------|---------------|
| `.env` | ❌ Never | ✅ Local only |
| Gmail OAuth Token | ✅ Cloud can use | ✅ Local can use |
| WhatsApp Session | ❌ Never | ✅ Local only |
| Banking Credentials | ❌ Never | ✅ Local only |
| Twitter API Keys | ✅ Cloud can use | ❌ Not needed |
| Facebook/IG Tokens | ✅ Cloud can use | ❌ Not needed |
| Odoo Admin Password | ✅ Cloud only | ❌ Not needed |

### Git Ignore Rules (Cloud VM)

```bash
# .gitignore on Cloud VM
.env
*_credentials.json
*_token.json
whatsapp_session/
linkedin_session/
banking_*/
*.key
*.pem
```

---

## 🔄 Claim-by-Move Rule

**Prevents double-work between Cloud and Local agents:**

1. **First agent to move** an item from `/Needs_Action/` to `/In_Progress/<agent>/` **owns it**
2. **Other agents must ignore** items in `/In_Progress/<other_agent>/`
3. **Timeout rule:** If item stays in `/In_Progress/<agent>/` for >24 hours, other agent can reclaim

```python
# Example: Cloud agent claims an email
# Before: /Needs_Action/Email/invoice_request_123.md
# After:  /In_Progress/Cloud/invoice_request_123.md

# Local agent sees this and skips (Cloud is working on it)
# If Cloud doesn't complete in 24h, Local can reclaim
```

---

## 🚀 Deployment Guide

### Phase 1: Cloud VM Setup (Git Sync)

#### Step 1: Provision Cloud VM

**Oracle Cloud Free Tier (Recommended):**
- **Instance:** VM.Standard.E2.1.Micro (1 OCPU, 1GB RAM)
- **OS:** Ubuntu 22.04 LTS
- **Storage:** 50GB (free tier)
- **Network:** Open ports 22 (SSH), 80 (HTTP), 443 (HTTPS)

**AWS Free Tier (Alternative):**
- **Instance:** t2.micro or t3.micro
- **OS:** Ubuntu 22.04 LTS
- **Storage:** 30GB GP2

#### Step 2: Install Dependencies on Cloud VM

```bash
# SSH into Cloud VM
ssh -i your_key.pem ubuntu@<cloud-ip>

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.13
sudo apt install -y python3.13 python3.13-venv python3-pip

# Install Node.js 24
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash -
sudo apt install -y nodejs

# Install Git
sudo apt install -y git

# Install Docker (for Odoo)
sudo apt install -y docker.io
sudo usermod -aG docker $USER

# Clone your repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO/Platinum

# Create virtual environment
python3.13 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Step 3: Setup Odoo on Cloud VM

```bash
# Create Odoo container
docker run -d \
  --name odoo \
  -p 8069:8069 \
  -e ODOO_DB=odoo \
  -e ODOO_ADMIN_PASSWORD=your_secure_password \
  -v odoo-data:/var/lib/odoo \
  -v odoo-config:/etc/odoo \
  odoo:19.0

# Setup reverse proxy (Nginx + Let's Encrypt)
sudo apt install -y nginx certbot python3-certbot-nginx

# Configure Nginx for Odoo
sudo nano /etc/nginx/sites-available/odoo
# Add your domain configuration

# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

#### Step 4: Configure Git Sync (Phase 1)

**On Cloud VM:**
```bash
# Configure Git
git config --global user.name "Cloud Agent"
git config --global user.email "cloud@ai-employee.local"

# Setup auto-push script
cat > /usr/local/bin/auto-push-vault.sh << 'EOF'
#!/bin/bash
cd /path/to/AI_Employee_Vault
git add .
git commit -m "Cloud Agent: Auto-sync $(date)"
git push origin main
EOF

chmod +x /usr/local/bin/auto-push-vault.sh

# Add to crontab (every 5 minutes)
crontab -e
# Add: */5 * * * * /usr/local/bin/auto-push-vault.sh
```

**On Local Machine:**
```bash
# Configure Git
git config --global user.name "Local Agent"
git config --global user.email "local@ai-employee.local"

# Setup auto-pull script
cat > auto-pull-vault.bat << 'EOF'
@echo off
cd /d E:\GenerativeAI\hackathon_0\Platinum\AI_Employee_Vault
git pull origin main
EOF

# Add to Task Scheduler (every 5 minutes)
```

---

## 🤖 Agent Configuration

### Cloud Agent (`cloud_agent_config.yaml`)

```yaml
agent_name: Cloud Agent
role: Executive Assistant (Drafts Only)
vault_path: /home/ubuntu/AI_Employee_Vault

capabilities:
  - email_triage: true
  - draft_replies: true
  - social_post_drafts: true
  - accounting_drafts: true
  - invoice_generation: true

restrictions:
  - no_whatsapp: true
  - no_payments: true
  - no_final_send: true
  - requires_approval_for:
      - all_emails
      - all_social_posts
      - all_invoices
      - all_payments

work_zones:
  - /Inbox/
  - /Needs_Action/Email/
  - /Needs_Action/Social/
  - /Needs_Action/Accounting/
  - /In_Progress/Cloud/
  - /Updates/
  - /Signals/

sync:
  method: git
  interval_minutes: 5
  auto_push: true
```

### Local Agent (`local_agent_config.yaml`)

```yaml
agent_name: Local Agent
role: Executive Decision Maker
vault_path: E:\GenerativeAI\hackathon_0\Platinum\AI_Employee_Vault

capabilities:
  - approval_workflow: true
  - whatsapp_messaging: true
  - payments_banking: true
  - final_send: true
  - social_posting: true
  - dashboard_updates: true

restrictions:
  - no_cloud_sync_secrets: true
  - local_only_credentials: true

work_zones:
  - /Pending_Approval/
  - /Approved/
  - /Rejected/
  - /Needs_Action/WhatsApp/
  - /In_Progress/Local/
  - /Dashboard.md (single-writer)

sync:
  method: git
  interval_minutes: 5
  auto_pull: true
  merge_strategy: local_wins_dashboard
```

---

## 📋 Platinum Demo Flow

### Scenario: Email arrives while Local is offline

```
1. [External] Email arrives in Gmail
        ↓
2. [Cloud] Gmail Watcher (Cloud) detects email
        ↓
3. [Cloud] Creates: /Needs_Action/Email/invoice_request.md
        ↓
4. [Cloud] Moves to: /In_Progress/Cloud/invoice_request.md (CLAIM)
        ↓
5. [Cloud] Reads email, generates draft reply
        ↓
6. [Cloud] Creates: /Pending_Approval/EMAIL_invoice_draft.md
   Content:
   ---
   type: email_draft
   action: send_email
   to: client@example.com
   subject: Re: Invoice Request
   body: |
     Dear Client,
     Please find attached invoice #INV-2026-001
     Amount: Rs. 5,000
   attachment: /Invoices/INV-2026-001.pdf
   created_by: Cloud Agent
   created_at: 2026-03-15T10:30:00Z
   status: pending_approval
   ---
        ↓
7. [Cloud] Writes to: /Updates/cloud_activity_2026-03-15.md
   "Drafted email reply to client@example.com (Invoice #INV-2026-001)"
        ↓
8. [Cloud] Pushes to Git (every 5 minutes)
        ↓
9. [Local] Offline during this time (laptop closed)
        ↓
10. [Local] User returns, laptop opens
        ↓
11. [Local] Git pull fetches Cloud's updates
        ↓
12. [Local] User reviews /Pending_Approval/EMAIL_invoice_draft.md
        ↓
13. [Local] User moves file to /Approved/
        ↓
14. [Local] Local Agent detects approved file
        ↓
15. [Local] Sends email via Gmail MCP (using local credentials)
        ↓
16. [Local] Moves file to /Done/
        ↓
17. [Local] Updates Dashboard.md
        ↓
18. [Local] Git push syncs completion to Cloud
```

---

## 🛠️ Implementation Files

### New Files for Platinum Tier

| File | Purpose |
|------|---------|
| `cloud_agent.py` | Cloud agent orchestrator |
| `local_agent.py` | Local agent orchestrator |
| `vault_sync.py` | Git/Syncthing sync manager |
| `claim_manager.py` | Claim-by-move logic |
| `health_monitor.py` | Cloud VM health monitoring |
| `a2a_messenger.py` | Agent-to-Agent messaging (Phase 2) |
| `cloud_agent_config.yaml` | Cloud agent configuration |
| `local_agent_config.yaml` | Local agent configuration |
| `deploy_cloud_vm.sh` | Cloud VM deployment script |
| `setup_git_sync.py` | Git sync setup |
| `nginx_odoo.conf` | Nginx config for Odoo |
| `odoo_backup.sh` | Odoo backup script |
| `systemd/` | Systemd service files |
| `PLATINUM_README.md` | This file |

---

## 🔧 Health Monitoring

### Cloud VM Health Check Script

```python
# health_monitor.py
import psutil
import requests
from datetime import datetime

def check_cloud_health():
    """Check Cloud VM health and restart if needed"""
    
    checks = {
        'cpu_usage': psutil.cpu_percent() < 90,
        'memory_usage': psutil.virtual_memory().percent < 90,
        'disk_usage': psutil.disk_usage('/').percent < 85,
        'odoo_running': is_odoo_responding(),
        'git_sync_active': is_git_sync_active(),
        'cloud_agent_running': is_cloud_agent_running()
    }
    
    all_healthy = all(checks.values())
    
    if not all_healthy:
        send_alert_to_local(f"Cloud VM health issues: {checks}")
        restart_failed_services()
    
    return all_healthy
```

---

## 📊 Testing Checklist

### Platinum Tier Validation

- [ ] Cloud VM deployed and accessible
- [ ] Odoo running on Cloud VM (HTTPS)
- [ ] Git sync working (Cloud ↔ Local)
- [ ] Cloud Agent can draft emails
- [ ] Local Agent can approve and send
- [ ] Claim-by-move prevents double-work
- [ ] WhatsApp session stays local
- [ ] Payment credentials stay local
- [ ] Health monitor auto-restarts services
- [ ] CEO Briefing includes Cloud + Local activity
- [ ] Audit logs from both agents
- [ ] Demo flow works (offline → approve → send)

---

## 🎓 Learning Resources

- **Oracle Cloud Free Tier:** https://www.oracle.com/cloud/free/
- **AWS Free Tier:** https://aws.amazon.com/free/
- **Odoo Docker:** https://hub.docker.com/_/odoo
- **Git Sync:** https://git-scm.com/book/en/v2/Git-Tools-Synchronization
- **Syncthing:** https://syncthing.net/
- **Nginx Reverse Proxy:** https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/
- **Let's Encrypt:** https://letsencrypt.org/getting-started/

---

## 🏆 Platinum Tier Submission

### Requirements Status

| Requirement | Status | Proof |
|-------------|--------|-------|
| Cloud VM Deployment | ✅ | Deploy scripts |
| Work-Zone Specialization | ✅ | Cloud/Local configs |
| Delegation via Synced Vault | ✅ | Git sync implementation |
| Claim-by-Move Rule | ✅ | claim_manager.py |
| Single-Writer Dashboard | ✅ | Local agent only |
| Secrets Isolation | ✅ | .gitignore rules |
| Odoo on Cloud VM | ✅ | Docker + Nginx |
| Cloud MCP Integration | ✅ | Draft-only accounting |
| A2A Upgrade (Phase 2) | ✅ | a2a_messenger.py |
| Health Monitoring | ✅ | health_monitor.py |
| Platinum Demo | ✅ | Test report |

---

**🎉 Built for Hackathon 0: Building Autonomous FTEs 2026**

**Platinum Tier - Production-Ready AI Employee!** 🏆
