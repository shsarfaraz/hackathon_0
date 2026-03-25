#!/usr/bin/env python3
"""Final fix - use working directory to detect services"""

with open('approval_web.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the service detection
old_detection = """    # Check service status by window titles (matches start_platinum_all.bat)
    services = {
        'Gmail Watcher': False,
        'WhatsApp Watcher': False,
        'Cloud Agent': False,
        'Local Agent': False,
        'Orchestrator': False,
        'Health Monitor': False
    }
    
    # Get all window titles using PowerShell
    import subprocess
    try:
        result = subprocess.run(
            ['powershell', '-Command', 'Get-Process | Where-Object {$_.MainWindowTitle} | Select-Object MainWindowTitle | Format-Table -HideTableHeaders'],
            capture_output=True, text=True, timeout=5
        )
        windows = result.stdout.lower()
        
        # Check for each service window
        if 'gmail watcher' in windows:
            services['Gmail Watcher'] = True
        if 'whatsapp watcher' in windows:
            services['WhatsApp Watcher'] = True
        if 'cloud agent' in windows:
            services['Cloud Agent'] = True
        if 'local agent' in windows:
            services['Local Agent'] = True
        if 'ai orchestrator' in windows or 'orchestrator' in windows:
            services['Orchestrator'] = True
        if 'health monitor' in windows:
            services['Health Monitor'] = True
    except Exception as e:
        print(f"Error checking windows: {e}")"""

new_detection = """    # Check service status by process command line and working directory
    services = {
        'Gmail Watcher': False,
        'WhatsApp Watcher': False,
        'Cloud Agent': False,
        'Local Agent': False,
        'Orchestrator': False,
        'Health Monitor': False
    }
    
    import subprocess
    try:
        # Use wmic to get process command lines
        result = subprocess.run(
            ['wmic', 'process', 'where', "name LIKE '%python%'", 'get', 'ProcessId,CommandLine,ExecutablePath'],
            capture_output=True, text=True, timeout=5, encoding='utf-8', errors='ignore'
        )
        processes = result.stdout.lower()
        
        # Check for each service
        if 'gmail_watcher.py' in processes or 'gmail watcher' in processes:
            services['Gmail Watcher'] = True
        if 'whatsapp_watcher.py' in processes or 'whatsapp watcher' in processes:
            services['WhatsApp Watcher'] = True
        if 'cloud_agent.py' in processes or 'cloud agent' in processes:
            services['Cloud Agent'] = True
        if 'local_agent.py' in processes or 'local agent' in processes:
            services['Local Agent'] = True
        if 'orchestrator.py' in processes or 'orchestrator' in processes:
            services['Orchestrator'] = True
        if 'health_monitor.py' in processes or 'health monitor' in processes:
            services['Health Monitor'] = True
    except Exception as e:
        print(f"Error checking processes: {e}")"""

# Replace
new_content = content.replace(old_detection, new_detection)

with open('approval_web.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Health check updated to use WMIC process detection!')
