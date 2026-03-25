---
name: Manage_Tasks
version: 1.0
description: Manage tasks in the AI Employee system based on incoming requests
author: AI Employee
---

# Task Management Skill

## Purpose
This skill manages tasks by moving them between different folders (Inbox, Needs_Action, Done) and updating the Dashboard as needed.

## Parameters
- task_file: Path to the task file to manage
- destination: Where to move the task (inbox, needs_action, done, pending_approval)

## Process
1. Read the task file
2. Validate the task content
3. Move the file to the appropriate folder
4. Update Dashboard.md with task status
5. Log the action taken

## Example Usage
```
skill Manage_Tasks --task_file "EMAIL_sample.md" --destination "done"
```

## Implementation
```python
import os
from pathlib import Path
from datetime import datetime
import shutil

def manage_tasks(task_file, destination="done"):
    """
    Manage tasks by moving them between folders and updating dashboard
    """
    # Validate inputs
    if destination not in ["inbox", "needs_action", "done", "pending_approval"]:
        return {"error": f"Invalid destination: {destination}"}
    
    task_path = Path(task_file)
    if not task_path.exists():
        return {"error": f"Task file {task_file} not found"}
    
    # Define destination folder
    vault_path = task_path.parent  # Assuming task is in vault
    dest_folder = get_destination_folder(vault_path, destination)
    
    if not dest_folder.exists():
        return {"error": f"Destination folder {dest_folder} does not exist"}
    
    # Move the file
    new_path = dest_folder / task_path.name
    shutil.move(str(task_path), str(new_path))
    
    # Update dashboard
    update_dashboard(vault_path, task_path.name, destination)
    
    return {
        "status": "moved",
        "original_path": str(task_path),
        "new_path": str(new_path),
        "destination": destination,
        "timestamp": datetime.now().isoformat()
    }

def get_destination_folder(vault_path, destination):
    """
    Get the destination folder path based on the destination parameter
    """
    folders = {
        "inbox": vault_path / "Inbox",
        "needs_action": vault_path / "Needs_Action",
        "done": vault_path / "Done",
        "pending_approval": vault_path / "Pending_Approval"
    }
    
    return folders.get(destination, vault_path / "Done")

def update_dashboard(vault_path, task_name, destination):
    """
    Update the Dashboard.md file with the task status
    """
    dashboard_path = vault_path / "Dashboard.md"
    
    if not dashboard_path.exists():
        return
    
    with open(dashboard_path, 'r') as f:
        content = f.read()
    
    # Add activity entry
    activity_entry = f"- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] Task '{task_name}' moved to {destination}\n"
    
    # Find the Recent Activity section and add the entry
    lines = content.split('\n')
    updated_lines = []
    activity_section_found = False
    
    for line in lines:
        updated_lines.append(line)
        if line.strip() == "## Recent Activity":
            activity_section_found = True
        elif activity_section_found and line.startswith('- [ ] No recent activity recorded'):
            # Replace the placeholder
            updated_lines[-1] = activity_entry.rstrip('\n')
            activity_section_found = False  # Reset flag
        elif activity_section_found and line.startswith('- [') and not line.startswith('- [ ]'):
            # Insert before the first actual activity item
            updated_lines.insert(-1, activity_entry.rstrip('\n'))
            activity_section_found = False  # Reset flag
    
    # If no activity section was found, append it
    if not any('## Recent Activity' in line for line in updated_lines):
        updated_lines.extend([
            '',
            '## Recent Activity',
            activity_entry.rstrip('\n')
        ])
    
    # Write back to dashboard
    with open(dashboard_path, 'w') as f:
        f.write('\n'.join(updated_lines))

# Additional helper functions for task management
def validate_task_content(task_path):
    """
    Validate that the task file has required content
    """
    with open(task_path, 'r') as f:
        content = f.read()
    
    # Basic validation - check if it has frontmatter
    lines = content.split('\n')
    has_frontmatter = any(line.strip() == '---' for line in lines[:5])
    
    return has_frontmatter
```

## Configuration
The skill expects the vault structure to have the appropriate folders (Inbox, Needs_Action, Done, Pending_Approval).

## Output
The skill returns information about the task movement and updates the Dashboard with the activity.