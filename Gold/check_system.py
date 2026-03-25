#!/usr/bin/env python3
"""
Quick System Check Script for AI Employee Silver Tier
Run this to verify everything is working
"""

import sys
from pathlib import Path

def check_virtual_env():
    """Check if running in virtual environment"""
    import sys
    in_venv = sys.prefix != sys.base_prefix
    return in_venv, sys.prefix

def check_packages():
    """Check if all required packages are installed"""
    required = [
        'watchdog', 'yaml', 'playwright', 'googleapiclient',
        'google.oauth2', 'apscheduler', 'pydantic', 'requests', 'dotenv'
    ]
    
    installed = {}
    for pkg in required:
        try:
            __import__(pkg)
            installed[pkg] = True
        except ImportError:
            installed[pkg] = False
    
    return installed

def check_directories():
    """Check if required directories exist"""
    vault_path = Path('./AI_Employee_Vault')
    required_dirs = [
        'Inbox', 'Needs_Action', 'Done', 'Pending_Approval',
        'Approved', 'Rejected', 'Skills', 'Logs', 'Plans',
        'LinkedIn_Posts', 'Briefings', 'Reports'
    ]
    
    existing = []
    missing = []
    
    for dir_name in required_dirs:
        dir_path = vault_path / dir_name
        if dir_path.exists():
            existing.append(dir_name)
        else:
            missing.append(dir_name)
    
    return existing, missing

def check_files():
    """Check if required files exist"""
    required_files = [
        'orchestrator.py',
        'gmail_watcher.py',
        'whatsapp_watcher.py',
        'linkedin_watcher.py',
        'filesystem_watcher.py',
        'scheduler.py',
        'ralph_wiggum_loop.py',
        'base_watcher.py',
        'gemini_wrapper.py',
        'start_ai_employee.bat',
        '.env'
    ]
    
    existing = []
    missing = []
    
    for file_name in required_files:
        if Path(file_name).exists():
            existing.append(file_name)
        else:
            missing.append(file_name)
    
    return existing, missing

def check_mcp_servers():
    """Check MCP servers"""
    mcp_dir = Path('./mcp_servers')
    if not mcp_dir.exists():
        return [], ['mcp_servers directory not found']
    
    required = ['email_mcp.py', 'browser_mcp.py']
    existing = []
    missing = []
    
    for file_name in required:
        file_path = mcp_dir / file_name
        if file_path.exists():
            existing.append(file_name)
        else:
            missing.append(file_name)
    
    return existing, missing

def main():
    # Fix Windows console encoding
    import os
    os.system('')  # Enable ANSI escape codes on Windows
    
    print("=" * 60)
    print("AI Employee Silver Tier - System Check")
    print("=" * 60)
    print()
    
    # Check Virtual Environment
    print("1. Virtual Environment")
    print("-" * 40)
    in_venv, venv_path = check_virtual_env()
    if in_venv:
        print(f"[OK] Running in virtual environment")
        print(f"     Path: {venv_path}")
    else:
        print(f"[FAIL] NOT running in virtual environment")
        print(f"       Run: .venv\\Scripts\\activate")
    print()
    
    # Check Packages
    print("2. Required Packages")
    print("-" * 40)
    packages = check_packages()
    for pkg, installed in packages.items():
        status = "[OK]" if installed else "[FAIL]"
        print(f"   {status} {pkg}")
    print()
    
    # Check Directories
    print("3. Vault Directories")
    print("-" * 40)
    existing, missing = check_directories()
    for dir_name in existing:
        print(f"   [OK] {dir_name}")
    for dir_name in missing:
        print(f"   [FAIL] {dir_name} (missing)")
    print()
    
    # Check Files
    print("4. Core Files")
    print("-" * 40)
    existing, missing = check_files()
    for file_name in existing:
        print(f"   [OK] {file_name}")
    for file_name in missing:
        print(f"   [FAIL] {file_name} (missing)")
    print()
    
    # Check MCP Servers
    print("5. MCP Servers")
    print("-" * 40)
    existing, missing = check_mcp_servers()
    for file_name in existing:
        print(f"   [OK] {file_name}")
    for file_name in missing:
        print(f"   [FAIL] {file_name} (missing)")
    print()
    
    # Check Vault Files
    print("6. Vault Configuration")
    print("-" * 40)
    dashboard = Path('./AI_Employee_Vault/Dashboard.md')
    handbook = Path('./AI_Employee_Vault/Company_Handbook.md')
    
    if dashboard.exists():
        print(f"   [OK] Dashboard.md exists")
    else:
        print(f"   [FAIL] Dashboard.md missing")
    
    if handbook.exists():
        print(f"   [OK] Company_Handbook.md exists")
    else:
        print(f"   [FAIL] Company_Handbook.md missing")
    print()
    
    # Final Summary
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    all_checks = [
        in_venv,
        all(packages.values()),
        len(missing) == 0,  # directories
        len([f for f in check_files()[1]]) == 0,  # core files
        len([f for f in check_mcp_servers()[1]]) == 0  # MCP servers
    ]
    
    if all(all_checks):
        print("[SUCCESS] ALL CHECKS PASSED!")
        print()
        print("System is ready to run.")
        print("Use: start_ai_employee.bat")
    else:
        print("[WARNING] Some checks failed!")
        print()
        if not in_venv:
            print("> Activate virtual environment:")
            print("  .venv\\Scripts\\activate")
        if not all(packages.values()):
            print("> Install missing packages:")
            print("  pip install -r requirements_packages.txt")
        if check_directories()[1]:
            print("> Create missing directories")
        if check_files()[1]:
            print("> Check missing core files")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    main()
