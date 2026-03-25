# Personal AI Employee - Bronze Tier

## Overview
This is a Bronze Tier implementation of the Personal AI Employee as described in the hackathon document. It includes the foundational components for an autonomous digital employee.

## Components Implemented

### 1. Obsidian Vault Structure
- Dashboard.md - Central monitoring dashboard
- Company_Handbook.md - Rules of engagement and procedures
- Folder structure:
  - /Inbox - Incoming items to process
  - /Needs_Action - Items requiring processing
  - /Done - Completed items
  - /Pending_Approval - Items awaiting human approval
  - /Approved - Approved items
  - /Rejected - Rejected items
  - /skills - AI skills directory

### 2. File System Watcher
- Monitors file drops and moves them to appropriate folders
- Creates metadata files for tracking
- Implemented in `filesystem_watcher.py`

### 3. Orchestrator
- Manages the workflow between different folders
- Processes items in Needs_Action
- Moves completed items to Done folder
- Implements continuous monitoring mode

### 4. Agent Skills Framework
- Skills documented in SKILLS.md
- Modular skill architecture for extensibility
- Example skills implemented: Process_Email, Manage_Tasks

## How to Run

### Prerequisites
- Python 3.13 or higher
- Claude Code (with appropriate subscription)
- Required Python packages (install with `pip install watchdog`)

### Execution
1. Run the batch file: `start_ai_employee.bat`
2. Or run components separately:
   - File watcher: `python filesystem_watcher.py "AI_Employee_Vault"`
   - Orchestrator: `python orchestrator.py "AI_Employee_Vault" --continuous --interval 30`

## Features
- Local-first architecture for privacy
- File-based workflow management
- Human-in-the-loop approval system
- Continuous monitoring capability
- Extensible skill system

## Architecture
The system follows the architecture described in the hackathon document:
- Perception: File system watcher monitors inputs
- Reasoning: Claude Code processes tasks
- Action: Orchestrator manages file movements and state
- Memory: Obsidian-style markdown files in vault

## Security
- All data stored locally
- Human approval required for sensitive actions
- Audit logging for all operations

## Next Steps (Silver/Gold Tier)
- Add Gmail and WhatsApp watchers
- Implement MCP servers for external actions
- Add automated scheduling and reporting
- Enhance with accounting integration