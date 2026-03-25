#!/usr/bin/env python3
"""
Email Approval Helper
View and approve/reject pending emails easily
"""

from pathlib import Path
import shutil
import sys

def list_pending_emails():
    """List all pending approval emails"""
    pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
    
    if not pending_dir.exists():
        print("\n[INFO] No Pending_Approval folder found.")
        return []
    
    files = list(pending_dir.glob('*.md'))
    
    if not files:
        print("\n[INFO] No pending approval items.")
        return []
    
    print("\n" + "=" * 70)
    print("PENDING APPROVAL ITEMS")
    print("=" * 70)
    print()
    
    for i, file in enumerate(files, 1):
        try:
            # Try UTF-8 first, then fallback to latin-1
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                with open(file, 'r', encoding='latin-1') as f:
                    content = f.read()

            # Extract key info - handle both quoted and unquoted YAML values
            from_name = 'Unknown'
            subject = 'No Subject'
            
            # Try to extract from frontmatter
            for line in content.split('\n'):
                line_lower = line.lower().strip()
                if line_lower.startswith('from:'):
                    from_name = line.split(':', 1)[1].strip().strip('"').strip("'")[:50]
                elif line_lower.startswith('subject:'):
                    subject = line.split(':', 1)[1].strip().strip('"').strip("'")[:50]
                
                # Stop at end of frontmatter
                if line.strip() == '---' and 'from:' in content[:content.find(line)]:
                    break
            
            # Fallback: search entire file
            if from_name == 'Unknown' and 'from:' in content:
                import re
                match = re.search(r'from:\s*["\']?([^"\']+)["\']?', content, re.IGNORECASE)
                if match:
                    from_name = match.group(1).strip()[:50]
            
            if subject == 'No Subject' and 'subject:' in content:
                import re
                match = re.search(r'subject:\s*["\']?([^"\']+)["\']?', content, re.IGNORECASE)
                if match:
                    subject = match.group(1).strip()[:50]

            print(f"[{i}] {file.name}")
            print(f"    From: {from_name}")
            print(f"    Subject: {subject}")
            print()
        except Exception as e:
            print(f"[{i}] {file.name}")
            print(f"    Error reading file: {type(e).__name__}")
            print()
    
    return files

def approve_email(file_path):
    """Move file to Approved folder"""
    approved_dir = Path('./AI_Employee_Vault/Approved')
    approved_dir.mkdir(exist_ok=True)
    
    dest = approved_dir / file_path.name
    shutil.move(str(file_path), str(dest))
    print(f"\n[OK] Approved: {file_path.name}")
    print(f"     Moved to: AI_Employee_Vault/Approved/")

def reject_email(file_path):
    """Move file to Rejected folder"""
    rejected_dir = Path('./AI_Employee_Vault/Rejected')
    rejected_dir.mkdir(exist_ok=True)
    
    dest = rejected_dir / file_path.name
    shutil.move(str(file_path), str(dest))
    print(f"\n[OK] Rejected: {file_path.name}")
    print(f"     Moved to: AI_Employee_Vault/Rejected/")

def view_email(file_path):
    """View email content"""
    try:
        # Try UTF-8 first, then fallback to latin-1
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
    except Exception as e:
        print(f"\n[ERROR] Could not read file: {type(e).__name__}")
        return
    
    print("\n" + "=" * 70)
    print(f"EMAIL: {file_path.name}")
    print("=" * 70)
    print()
    print(content)
    print()

def main():
    print("\n" + "=" * 70)
    print("AI EMPLOYEE - EMAIL APPROVAL SYSTEM")
    print("=" * 70)
    
    files = list_pending_emails()
    
    if not files:
        print("\n[INFO] Nothing to approve.")
        print("=" * 70)
        return
    
    print("-" * 70)
    print("COMMANDS:")
    print("  [number] - View email details (e.g., type '1')")
    print("  a [number] - Approve email (e.g., type 'a 1')")
    print("  r [number] - Reject email (e.g., type 'r 1')")
    print("  a all - Approve all emails")
    print("  r all - Reject all emails")
    print("  q - Quit")
    print("-" * 70)
    
    while True:
        print()
        cmd = input("Enter command> ").strip().lower()
        
        if cmd == 'q':
            print("\n[INFO] Exiting approval system.")
            break
        
        elif cmd == 'a all':
            confirm = input(f"Approve all {len(files)} emails? (y/n): ").strip().lower()
            if confirm == 'y':
                for file in files:
                    approve_email(file)
                print(f"\n[SUCCESS] Approved all {len(files)} emails!")
            break
        
        elif cmd == 'r all':
            confirm = input(f"Reject all {len(files)} emails? (y/n): ").strip().lower()
            if confirm == 'y':
                for file in files:
                    reject_email(file)
                print(f"\n[SUCCESS] Rejected all {len(files)} emails!")
            break
        
        elif cmd.startswith('a '):
            try:
                num = int(cmd.split()[1])
                if 1 <= num <= len(files):
                    approve_email(files[num - 1])
                else:
                    print(f"[ERROR] Invalid number. Choose 1-{len(files)}")
            except (IndexError, ValueError):
                print("[ERROR] Invalid command. Use: a [number]")
        
        elif cmd.startswith('r '):
            try:
                num = int(cmd.split()[1])
                if 1 <= num <= len(files):
                    reject_email(files[num - 1])
                else:
                    print(f"[ERROR] Invalid number. Choose 1-{len(files)}")
            except (IndexError, ValueError):
                print("[ERROR] Invalid command. Use: r [number]")
        
        elif cmd.isdigit():
            num = int(cmd)
            if 1 <= num <= len(files):
                view_email(files[num - 1])
            else:
                print(f"[ERROR] Invalid number. Choose 1-{len(files)}")
        
        else:
            print("[ERROR] Unknown command. Use: [number], a [number], r [number], a all, r all, or q")
    
    print("\n" + "=" * 70)
    print("Next: Run orchestrator to process approved emails")
    print("      python orchestrator.py ./AI_Employee_Vault --continuous --interval 30")
    print("=" * 70)

if __name__ == "__main__":
    main()
