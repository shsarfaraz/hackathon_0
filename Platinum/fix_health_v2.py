#!/usr/bin/env python3
"""Update health check to use PowerShell window detection"""

with open('approval_web.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the health check function and replace the service detection part
old_detection = """    # Check service status by looking at process command lines
    services = {
        'Gmail Watcher': False,
        'WhatsApp Watcher': False,
        'Cloud Agent': False,
        'Local Agent': False,
        'Orchestrator': False,
        'Health Monitor': False
    }
    
    # Get all python processes
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info.get('cmdline', []) or [])
            if cmdline:
                cmdline_lower = cmdline.lower()
                if 'python' in cmdline_lower or 'python.exe' in cmdline_lower:
                    if 'gmail_watcher' in cmdline_lower:
                        services['Gmail Watcher'] = True
                    elif 'whatsapp_watcher' in cmdline_lower:
                        services['WhatsApp Watcher'] = True
                    elif 'cloud_agent' in cmdline_lower:
                        services['Cloud Agent'] = True
                    elif 'local_agent' in cmdline_lower:
                        services['Local Agent'] = True
                    elif 'orchestrator' in cmdline_lower:
                        services['Orchestrator'] = True
                    elif 'health_monitor' in cmdline_lower:
                        services['Health Monitor'] = True
        except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError, AttributeError):
            pass"""

new_detection = """    # Check service status by window titles (matches start_platinum_all.bat)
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

# Replace
new_content = content.replace(old_detection, new_detection)

# Also remove psutil import if it's only used in health_check
new_content = new_content.replace('    import psutil\n    ', '    ')

with open('approval_web.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Health check updated to use PowerShell window detection!')
