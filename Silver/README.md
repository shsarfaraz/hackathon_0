# AI Employee - Silver Tier Implementation

## Overview
This project implements the Silver Tier of the Personal AI Employee as described in the hackathon document. The system consists of an Obsidian-based knowledge management system with automated processing capabilities, multiple watchers, MCP servers, and scheduling functionality.

## Components Implemented

### 1. Obsidian Vault Structure
- **Dashboard.md**: Central dashboard for monitoring activities
- **Company_Handbook.md**: Rules and guidelines for the AI Employee
- **Folders**:
  - `/Inbox`: Incoming items to be processed
  - `/Needs_Action`: Items requiring action
  - `/Done`: Completed items
  - `/Pending_Approval`: Items awaiting human approval
  - `/Approved`: Approved items
  - `/Rejected`: Rejected items
  - `/Skills`: Agent skills definitions
  - `/Logs`: System logs
  - `/Plans`: Plan.md files for multi-step tasks
  - `/LinkedIn_Posts`: LinkedIn posts awaiting approval
  - `/Briefings`: Weekly and daily briefings
  - `/Reports`: Monthly reports

### 2. Watcher Scripts
Multiple watcher implementations:
- **File System Watcher**: Monitors a designated folder for new files
- **Gmail Watcher**: Monitors Gmail for new important emails
- **WhatsApp Watcher**: Monitors WhatsApp for new messages with keywords
- **LinkedIn Watcher**: Monitors LinkedIn for business opportunities

### 3. MCP Servers
Model Context Protocol servers for external actions:
- **Email MCP**: Send emails via SMTP
- **Browser MCP**: Web automation capabilities

### 4. Agent Skills
Core skills implemented:
- **Process_Email**: Process incoming emails based on company handbook rules
- **Process_WhatsApp**: Handle WhatsApp messages appropriately
- **Manage_Tasks**: Move tasks between system folders and update dashboard
- **Generate_Report**: Create various reports about system status

### 5. Orchestrator
- Main coordination system
- Scans folders for items to process
- Executes appropriate skills
- Manages file movement between folders
- Handles approval workflows
- Maintains system logs
- Integrates with MCP servers

### 6. Scheduler
- Automated scheduling of periodic tasks
- Daily CEO briefings generation
- Weekly business audits
- Monthly reports

## Setup Instructions

1. Ensure Python 3.14+ and Node.js 24+ are installed
2. Install required Python packages:
   ```
   pip install watchdog pyyaml playwright google-api-python-client google-auth-oauthlib google-auth-httplib2 apscheduler
   ```
3. Install Playwright browsers:
   ```
   playwright install chromium
   ```
4. Verify Claude Code is installed
5. Run the system:
   ```
   start_ai_employee.bat
   ```

## Running the System

### Using the Batch Script
On Windows, run:
```
start_ai_employee.bat
```

### Manual Start
```bash
python orchestrator.py "AI_Employee_Vault" --continuous --interval 30
```

## How It Works

1. Multiple watchers monitor different sources (files, Gmail, WhatsApp, LinkedIn)
2. New items are placed in the `/Inbox` or `/Needs_Action` folder
3. The orchestrator processes items based on type and content
4. Items requiring approval are placed in `/Pending_Approval`
5. Approved items are processed and moved to `/Done`
6. Plans are created for multi-step tasks
7. The scheduler generates periodic reports and briefings
8. MCP servers handle external actions (emails, web automation)

## Security Features

- Human-in-the-loop approval for sensitive actions
- Rule-based processing following company handbook guidelines
- Comprehensive logging of all actions
- File-based approval workflow
- Credential isolation in separate config files

## Silver Tier Completion

This implementation satisfies all Silver Tier requirements:
- ✅ All Bronze requirements
- ✅ Two or more Watcher scripts (Gmail, WhatsApp, LinkedIn, File System)
- ✅ Automatically Post on LinkedIn about business to generate sales
- ✅ Claude reasoning loop that creates Plan.md files
- ✅ One working MCP server for external action (email and browser)
- ✅ Human-in-the-loop approval workflow for sensitive actions
- ✅ Basic scheduling via cron or Task Scheduler
- ✅ All AI functionality implemented as Agent Skills

## Troubleshooting

- If watchers don't start, ensure all required packages are installed
- Check the Logs folder for system activity and error messages
- Verify all required folders exist in the vault
- For Gmail watcher, ensure credentials file exists and has proper permissions
- For Playwright-based watchers, ensure browsers are installed with `playwright install chromium`