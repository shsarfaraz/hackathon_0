#!/usr/bin/env python3
"""
Web-Based Approval System for AI Employee
Simple Flask web interface to approve/reject pending items
"""

from flask import Flask, render_template_string, request, redirect, url_for
import json
from pathlib import Path
from datetime import datetime
import shutil

app = Flask(__name__)

# Configuration
VAULT_PATH = Path('./AI_Employee_Vault')
PENDING_APPROVAL_DIR = VAULT_PATH / 'Pending_Approval'
APPROVED_DIR = VAULT_PATH / 'Approved'
REJECTED_DIR = VAULT_PATH / 'Rejected'

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Employee - Approval Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 30px;
            text-align: center;
        }

        .header h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .header p {
            color: #666;
            font-size: 1.1em;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            text-align: center;
        }

        .stat-number {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
        }

        /* Filter Tabs */
        .filter-tabs {
            background: white;
            padding: 15px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            justify-content: center;
        }

        .filter-btn {
            padding: 12px 25px;
            border: 2px solid #667eea;
            background: white;
            color: #667eea;
            border-radius: 25px;
            cursor: pointer;
            font-size: 1em;
            font-weight: bold;
            transition: all 0.3s ease;
        }

        .filter-btn:hover {
            background: #667eea;
            color: white;
            transform: scale(1.05);
        }

        .filter-btn.active {
            background: #667eea;
            color: white;
        }

        .filter-btn .count {
            background: rgba(102, 126, 234, 0.2);
            padding: 3px 10px;
            border-radius: 15px;
            margin-left: 8px;
            font-size: 0.9em;
        }

        .approval-card {
            background: white;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin-bottom: 20px;
            overflow: hidden;
            transition: transform 0.3s ease;
        }

        .approval-card:hover {
            transform: translateY(-5px);
        }

        .card-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .card-header h3 {
            font-size: 1.3em;
        }

        .card-badge {
            background: rgba(255,255,255,0.2);
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
        }

        .card-body {
            padding: 20px;
        }

        .info-row {
            display: flex;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 1px solid #eee;
        }

        .info-label {
            font-weight: bold;
            color: #667eea;
            min-width: 100px;
        }

        .info-value {
            color: #333;
        }

        .email-content {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
            max-height: 200px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            white-space: pre-wrap;
        }

        .action-buttons {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }

        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
        }

        .btn-approve {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
        }

        .btn-approve:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(17, 153, 142, 0.4);
        }

        .btn-reject {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
            color: white;
        }

        .btn-reject:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(235, 51, 73, 0.4);
        }

        .btn-view {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-view:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }

        .empty-state {
            background: white;
            padding: 60px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }

        .empty-state h2 {
            color: #667eea;
            margin-bottom: 20px;
        }

        .empty-state p {
            color: #666;
            font-size: 1.2em;
        }

        .auto-refresh {
            text-align: right;
            color: white;
            margin-bottom: 10px;
            font-size: 0.9em;
        }

        .success-message {
            background: #38ef7d;
            color: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
            animation: slideDown 0.5s ease;
        }

        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .section-title {
            background: white;
            padding: 15px 25px;
            border-radius: 10px;
            margin: 20px 0 15px 0;
            display: flex;
            align-items: center;
            gap: 15px;
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }
        
        .section-title h2 {
            color: #667eea;
            font-size: 1.5em;
        }
        
        .section-icon {
            font-size: 1.8em;
        }
        
        .hidden {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 AI Employee Approval Dashboard</h1>
            <p>Review and approve pending items</p>
        </div>

        {% if message %}
        <div class="success-message">
            {{ message }}
        </div>
        {% endif %}

        <div class="auto-refresh">
            Auto-refresh: {{ refresh_count }}s
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ total_pending }}</div>
                <div class="stat-label">Total Pending</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ email_count }}</div>
                <div class="stat-label">📧 Emails</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ whatsapp_count }}</div>
                <div class="stat-label">📱 WhatsApp</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ linkedin_count }}</div>
                <div class="stat-label">💼 LinkedIn</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ approved_today }}</div>
                <div class="stat-label">Approved Today</div>
            </div>
        </div>

        <!-- Filter Tabs -->
        <div class="filter-tabs">
            <button class="filter-btn active" onclick="filterItems('all')">
                All <span class="count">{{ total_pending }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('email')">
                📧 Email <span class="count">{{ email_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('whatsapp')">
                📱 WhatsApp <span class="count">{{ whatsapp_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('linkedin')">
                💼 LinkedIn <span class="count">{{ linkedin_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('other')">
                📁 Other <span class="count">{{ other_count }}</span>
            </button>
        </div>
        
        {% if items %}
            {% for item in items %}
            <div class="approval-card hidden" data-type="{{ item.type_category }}" id="item-{{ item.id }}">
                <div class="card-header">
                    {% if item.type_category == 'whatsapp' %}
                    <h3>📱 {{ item.subject }}</h3>
                    {% elif item.type_category == 'email' %}
                    <h3>📧 {{ item.subject }}</h3>
                    {% elif item.type_category == 'linkedin' %}
                    <h3>💼 {{ item.subject }}</h3>
                    {% else %}
                    <h3>📁 {{ item.subject }}</h3>
                    {% endif %}
                    <span class="card-badge">{{ item.type }}</span>
                </div>
                <div class="card-body">
                    <div class="info-row">
                        <span class="info-label">From:</span>
                        <span class="info-value">{{ item.from }}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Received:</span>
                        <span class="info-value">{{ item.received }}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Priority:</span>
                        <span class="info-value">{{ item.priority }}</span>
                    </div>

                    <div class="email-content">{{ item.content_preview }}</div>

                    <div class="action-buttons">
                        <a href="/approve/{{ item.id }}" class="btn btn-approve">✓ Approve</a>
                        <a href="/reject/{{ item.id }}" class="btn btn-reject">✗ Reject</a>
                        <button onclick="toggleContent('content-{{ item.id }}')" class="btn btn-view">👁 View Full</button>
                    </div>

                    <div id="content-{{ item.id }}" style="display: none; margin-top: 15px;">
                        <strong>Full Content:</strong>
                        <div class="email-content" style="max-height: 400px;">{{ item.full_content }}</div>
                    </div>
                </div>
            </div>
            {% endfor %}
        {% else %}
        <div class="empty-state">
            <h2>🎉 All Caught Up!</h2>
            <p>No pending approvals at the moment.</p>
            <p style="margin-top: 20px; font-size: 0.9em;">Check back later or wait for new items to arrive.</p>
        </div>
        {% endif %}
    </div>

    <script>
        function toggleContent(id) {
            const element = document.getElementById(id);
            if (element.style.display === 'none') {
                element.style.display = 'block';
            } else {
                element.style.display = 'none';
            }
        }
        
        function filterItems(category) {
            // Update active button
            document.querySelectorAll('.filter-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            
            // Show/hide items based on category
            document.querySelectorAll('.approval-card').forEach(card => {
                if (category === 'all' || card.dataset.type === category) {
                    card.classList.remove('hidden');
                } else {
                    card.classList.add('hidden');
                }
            });
        }

        // Auto-refresh every 30 seconds
        let refreshCount = 30;
        setInterval(() => {
            refreshCount--;
            document.querySelector('.auto-refresh').textContent = `Auto-refresh: ${refreshCount}s`;
            if (refreshCount <= 0) {
                location.reload();
            }
        }, 1000);
    </script>
</body>
</html>
"""

def parse_frontmatter(content):
    """Parse YAML frontmatter from markdown content"""
    frontmatter = {}
    if content.startswith('---'):
        try:
            end_frontmatter = content.find('---', 3)
            if end_frontmatter != -1:
                frontmatter_str = content[3:end_frontmatter].strip()
                for line in frontmatter_str.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        frontmatter[key.strip()] = value.strip().strip('"\'')
        except:
            pass
    return frontmatter

def get_pending_items():
    """Get all pending approval items"""
    items = []

    if not PENDING_APPROVAL_DIR.exists():
        return items

    for file in PENDING_APPROVAL_DIR.glob('*.md'):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file, 'r', encoding='latin-1') as f:
                content = f.read()

        frontmatter = parse_frontmatter(content)

        # Extract content preview
        content_start = content.find('##')
        if content_start == -1:
            content_start = 0
        content_preview = content[content_start:content_start+300]
        
        # Determine type and subject based on file content
        item_type = frontmatter.get('type', 'Unknown')
        
        # Determine type category for filtering
        type_category = 'other'
        if 'whatsapp' in item_type.lower():
            type_category = 'whatsapp'
        elif 'email' in item_type.lower():
            type_category = 'email'
        elif 'linkedin' in item_type.lower() or 'social' in item_type.lower():
            type_category = 'linkedin'

        # For WhatsApp messages, use sender name as subject
        if 'whatsapp' in item_type.lower():
            subject = frontmatter.get('from', 'WhatsApp Message')
            # Get message content if available
            if '## Message Content' in content:
                msg_start = content.find('## Message Content') + len('## Message Content')
                msg_end = content.find('##', msg_start)
                if msg_end == -1:
                    msg_end = len(content)
                content_preview = content[msg_start:msg_end].strip()[:300]
            elif '## Message' in content:
                msg_start = content.find('## Message') + len('## Message')
                msg_end = content.find('##', msg_start)
                if msg_end == -1:
                    msg_end = len(content)
                content_preview = content[msg_start:msg_end].strip()[:300]
        else:
            subject = frontmatter.get('subject', 'No Subject')

        items.append({
            'id': file.stem,
            'filename': file.name,
            'type': item_type,
            'type_category': type_category,
            'from': frontmatter.get('from', 'Unknown'),
            'to': frontmatter.get('to', ''),
            'subject': subject,
            'received': frontmatter.get('received', 'Unknown'),
            'priority': frontmatter.get('priority', 'medium'),
            'status': frontmatter.get('status', 'pending'),
            'content_preview': content_preview,
            'full_content': content
        })

    return items

def approve_item(filename):
    """Move item to Approved folder with proper naming for email processing"""
    source = PENDING_APPROVAL_DIR / filename
    dest = APPROVED_DIR / filename
    
    if source.exists():
        APPROVED_DIR.mkdir(exist_ok=True)
        
        # Read the file to check if it's an email
        try:
            with open(source, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(source, 'r', encoding='latin-1') as f:
                content = f.read()
        
        # If it's an email (has type: email), rename it to EMAIL_APPROVAL_ format
        if 'type: email' in content.lower() and not filename.startswith('EMAIL_APPROVAL_'):
            # Rename to EMAIL_APPROVAL_ format so orchestrator processes it correctly
            new_filename = f'EMAIL_APPROVAL_{filename}'
            dest = APPROVED_DIR / new_filename
            print(f"Renaming email to approval format: {new_filename}")
        
        shutil.move(str(source), str(dest))
        return True
    return False

def reject_item(filename):
    """Move item to Rejected folder"""
    source = PENDING_APPROVAL_DIR / filename
    dest = REJECTED_DIR / filename
    
    if source.exists():
        REJECTED_DIR.mkdir(exist_ok=True)
        shutil.move(str(source), str(dest))
        return True
    return False

def get_today_count(directory):
    """Count items created/approved today"""
    if not directory.exists():
        return 0

    today = datetime.now().strftime('%Y-%m-%d')
    count = 0
    for file in directory.glob('*.md'):
        # Check file modification time
        try:
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            if mtime.strftime('%Y-%m-%d') == today:
                count += 1
        except:
            # Fallback to filename check
            if today in file.name:
                count += 1
    return count

@app.route('/')
def index():
    """Main dashboard page"""
    items = get_pending_items()

    # Sort by priority
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    items.sort(key=lambda x: priority_order.get(x['priority'].lower(), 1))
    
    # Count by category
    email_count = sum(1 for item in items if item['type_category'] == 'email')
    whatsapp_count = sum(1 for item in items if item['type_category'] == 'whatsapp')
    linkedin_count = sum(1 for item in items if item['type_category'] == 'linkedin')
    other_count = sum(1 for item in items if item['type_category'] == 'other')

    return render_template_string(
        HTML_TEMPLATE,
        items=items,
        total_pending=len(items),
        email_count=email_count,
        whatsapp_count=whatsapp_count,
        linkedin_count=linkedin_count,
        other_count=other_count,
        approved_today=get_today_count(APPROVED_DIR),
        rejected_today=get_today_count(REJECTED_DIR),
        refresh_count=30,
        message=request.args.get('message')
    )

@app.route('/approve/<item_id>')
def approve(item_id):
    """Approve an item"""
    filename = item_id + '.md'
    if approve_item(filename):
        return redirect(url_for('index', message=f'✅ Approved: {filename}'))
    return redirect(url_for('index'))

@app.route('/reject/<item_id>')
def reject(item_id):
    """Reject an item"""
    filename = item_id + '.md'
    if reject_item(filename):
        return redirect(url_for('index', message=f'❌ Rejected: {filename}'))
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Ensure directories exist - Updated 2026-02-23 v2
    PENDING_APPROVAL_DIR.mkdir(exist_ok=True)
    APPROVED_DIR.mkdir(exist_ok=True)
    REJECTED_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("🚀 AI Employee Approval Web Server v2")
    print("=" * 60)
    print()
    print("📍 Open your browser and visit:")
    print("   http://localhost:5000")
    print("   http://192.168.x.x:5000 (network)")
    print()
    print("⏹  Press Ctrl+C to stop")
    print("=" * 60)

    app.run(debug=True, port=5000, host='0.0.0.0', threaded=True)
