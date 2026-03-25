#!/usr/bin/env python3
"""
Force update the dashboard to see improvements
"""

from orchestrator import AI_Employee_Orchestrator
from datetime import datetime

def force_dashboard_update():
    print("Force updating dashboard...")
    
    # Create orchestrator instance
    orchestrator = AI_Employee_Orchestrator('./AI_Employee_Vault')
    
    # Force update dashboard with a test activity
    activity = f"Forced dashboard update at {datetime.now().strftime('%H:%M:%S')}"
    
    # Update dashboard sections directly
    dashboard_path = orchestrator.vault_path / "Dashboard.md"
    
    if dashboard_path.exists():
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Update all sections
        updated_content = orchestrator.update_dashboard_sections(content)
        
        # Write back the updated content
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        print("Dashboard updated successfully!")
        
        # Read and display the updated dashboard
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            updated_content = f.read()
        
        print("\n--- UPDATED DASHBOARD CONTENT ---")
        print(updated_content)
        
    else:
        print("Dashboard file does not exist")

if __name__ == "__main__":
    force_dashboard_update()