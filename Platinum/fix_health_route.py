#!/usr/bin/env python3
"""Fix health route to use psutil"""

with open('approval_web.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the health check function
old_health = """@app.route('/health')
def health_check():
    \"\"\"Health check page - opens in new tab\"\"\"
    from pathlib import Path

    # Check service status
    services = {
        'Gmail Watcher': False,
        'WhatsApp Watcher': False,
        'Cloud Agent': False,
        'Local Agent': False,
        'Orchestrator': False,
        'Health Monitor': False
    }

    # Check running processes
    import subprocess
    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *Gmail*'],
            capture_output=True, text=True, timeout=5
        )
        services['Gmail Watcher'] = 'python' in result.stdout.lower()
    except:
        pass

    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *WhatsApp*'],
            capture_output=True, text=True, timeout=5
        )
        services['WhatsApp Watcher'] = 'python' in result.stdout.lower()
    except:
        pass

    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *Cloud*'],
            capture_output=True, text=True, timeout=5
        )
        services['Cloud Agent'] = 'python' in result.stdout.lower()
    except:
        pass

    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *Local*'],
            capture_output=True, text=True, timeout=5
        )
        services['Local Agent'] = 'python' in result.stdout.lower()
    except:
        pass

    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *Orchestrator*'],
            capture_output=True, text=True, timeout=5
        )
        services['Orchestrator'] = 'python' in result.stdout.lower()
    except:
        pass

    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'WINDOWTITLE eq *Health*'],
            capture_output=True, text=True, timeout=5
        )
        services['Health Monitor'] = 'python' in result.stdout.lower()
    except:
        pass"""

new_health = """@app.route('/health')
def health_check():
    \"\"\"Health check page - opens in new tab\"\"\"
    from pathlib import Path
    import psutil
    
    # Check service status by looking at process command lines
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

# Replace all occurrences
new_content = content.replace(old_health, new_health)

with open('approval_web.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Health route updated to use psutil!')
