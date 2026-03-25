#!/usr/bin/env python3
"""
AI Employee - Web Approval Dashboard
View and approve pending items via web interface
Silver Tier Requirement
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import shutil
from datetime import datetime
import urllib.parse


class ApprovalDashboardHandler(SimpleHTTPRequestHandler):
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/':
            self.send_dashboard()
        elif parsed_path.path.startswith('/view/'):
            email_id = parsed_path.path.split('/')[-1]
            self.view_email(email_id)
        elif parsed_path.path.startswith('/approve/'):
            email_id = parsed_path.path.split('/')[-1]
            self.approve_email(email_id)
        elif parsed_path.path.startswith('/reject/'):
            email_id = parsed_path.path.split('/')[-1]
            self.reject_email(email_id)
        else:
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests for batch actions"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))
        
        if data.get('action') == 'approve_all':
            self.approve_all()
        elif data.get('action') == 'reject_all':
            self.reject_all()
    
    def send_dashboard(self):
        """Send main dashboard HTML"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        # Search recursively in all subdirectories
        files = list(pending_dir.rglob('*.md')) if pending_dir.exists() else []

        emails = []
        for f in files:
            content = f.read_text(encoding='utf-8')
            # Extract frontmatter
            from_email = 'Unknown'
            subject = 'No Subject'
            
            if 'from:' in content:
                from_line = [l for l in content.split('\n') if l.startswith('from:')][0]
                from_email = from_line.replace('from:', '').strip()
            
            if 'subject:' in content:
                subj_line = [l for l in content.split('\n') if l.startswith('subject:')][0]
                subject = subj_line.replace('subject:', '').strip()
            
            emails.append({
                'id': f.stem,
                'name': f.name,
                'from': from_email[:50],
                'subject': subject[:50],
                'size': f.stat().st_size,
                'modified': datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
            })
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>AI Employee - Approval Dashboard</title>
    <meta charset="utf-8">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ 
            max-width: 1200px; 
            margin: 0 auto; 
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{ font-size: 2em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        .stats {{
            display: flex;
            justify-content: space-around;
            padding: 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #e9ecef;
        }}
        .stat {{ text-align: center; }}
        .stat-number {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        .stat-label {{ color: #6c757d; font-size: 0.9em; }}
        .actions {{ padding: 20px; text-align: center; }}
        .btn {{
            display: inline-block;
            padding: 12px 24px;
            margin: 5px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            text-decoration: none;
            transition: all 0.3s;
        }}
        .btn-approve {{ background: #28a745; color: white; }}
        .btn-approve:hover {{ background: #218838; }}
        .btn-reject {{ background: #dc3545; color: white; }}
        .btn-reject:hover {{ background: #c82333; }}
        .btn-view {{ background: #007bff; color: white; }}
        .btn-view:hover {{ background: #0056b3; }}
        .email-list {{ padding: 20px; }}
        .email-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            margin-bottom: 10px;
            transition: all 0.3s;
        }}
        .email-item:hover {{
            background: #f8f9fa;
            transform: translateX(5px);
        }}
        .email-info {{ flex: 1; }}
        .email-from {{ font-weight: bold; color: #333; }}
        .email-subject {{ color: #666; margin: 5px 0; }}
        .email-meta {{ font-size: 0.85em; color: #999; }}
        .email-actions {{ display: flex; gap: 10px; }}
        .empty-state {{
            text-align: center;
            padding: 60px 20px;
            color: #6c757d;
        }}
        .empty-state h2 {{ margin-bottom: 10px; }}
        .refresh-btn {{
            background: #6c757d;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 AI Employee Approval Dashboard</h1>
            <p>Review and approve pending emails before sending</p>
        </div>
        
        <div class="stats">
            <div class="stat">
                <div class="stat-number">{len(emails)}</div>
                <div class="stat-label">Pending Approval</div>
            </div>
            <div class="stat">
                <div class="stat-number" id="approved-count">0</div>
                <div class="stat-label">Approved Today</div>
            </div>
            <div class="stat">
                <div class="stat-number" id="rejected-count">0</div>
                <div class="stat-label">Rejected Today</div>
            </div>
        </div>
        
        <div class="actions">
            <button class="btn btn-approve" onclick="batchAction('approve_all')">✓ Approve All</button>
            <button class="btn btn-reject" onclick="batchAction('reject_all')">✗ Reject All</button>
            <button class="refresh-btn" onclick="location.reload()">⟳ Refresh</button>
        </div>
        
        <div class="email-list">
"""
        
        if emails:
            for email in emails:
                html += f"""
            <div class="email-item" id="email-{email['id']}">
                <div class="email-info">
                    <div class="email-from">From: {email['from']}</div>
                    <div class="email-subject">Subject: {email['subject']}</div>
                    <div class="email-meta">Size: {email['size']} bytes | Modified: {email['modified']}</div>
                </div>
                <div class="email-actions">
                    <a href="/view/{email['id']}" class="btn btn-view" target="_blank">👁 View</a>
                    <a href="/approve/{email['id']}" class="btn btn-approve">✓ Approve</a>
                    <a href="/reject/{email['id']}" class="btn btn-reject">✗ Reject</a>
                </div>
            </div>
"""
        else:
            html += """
            <div class="empty-state">
                <h2>🎉 All Caught Up!</h2>
                <p>No pending approvals at the moment.</p>
                <p>Check back later or wait for new emails to arrive.</p>
                <button class="refresh-btn" onclick="location.reload()">⟳ Refresh</button>
            </div>
"""
        
        html += """
        </div>
    </div>
    
    <script>
        function batchAction(action) {
            if (!confirm('Are you sure you want to ' + action.replace('_', ' ') + ' all emails?')) {
                return;
            }
            
            fetch('/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({action: action})
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
                location.reload();
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error performing batch action');
            });
        }
        
        // Auto-refresh every 30 seconds
        setTimeout(() => location.reload(), 30000);
    </script>
</body>
</html>
"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def view_email(self, email_id):
        """View email content"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        file = pending_dir / f'{email_id}.md'
        
        if not file.exists():
            self.send_response(404)
            self.end_headers()
            return
        
        content = file.read_text(encoding='utf-8')
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>View Email - {email_id}</title>
    <style>
        body {{ font-family: monospace; padding: 20px; background: #f5f5f5; }}
        .container {{ background: white; padding: 30px; border-radius: 8px; max-width: 900px; margin: 0 auto; }}
        pre {{ white-space: pre-wrap; word-wrap: break-word; background: #f8f9fa; padding: 20px; border-radius: 4px; }}
        .actions {{ margin-top: 20px; }}
        .btn {{ display: inline-block; padding: 10px 20px; margin: 5px; text-decoration: none; border-radius: 4px; }}
        .btn-approve {{ background: #28a745; color: white; }}
        .btn-reject {{ background: #dc3545; color: white; }}
        .btn-close {{ background: #6c757d; color: white; }}
    </style>
</head>
<body>
    <div class="container">
        <h2>Email Details</h2>
        <pre>{content}</pre>
        <div class="actions">
            <a href="/approve/{email_id}" class="btn btn-approve">✓ Approve</a>
            <a href="/reject/{email_id}" class="btn btn-reject">✗ Reject</a>
            <a href="/" class="btn btn-close">← Back to Dashboard</a>
        </div>
    </div>
</body>
</html>
"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def approve_email(self, email_id):
        """Move email to Approved folder"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        approved_dir = Path('./AI_Employee_Vault/Approved')
        
        file = pending_dir / f'{email_id}.md'
        if file.exists():
            approved_dir.mkdir(exist_ok=True)
            shutil.move(str(file), str(approved_dir / file.name))
        
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()
    
    def reject_email(self, email_id):
        """Move email to Rejected folder"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        rejected_dir = Path('./AI_Employee_Vault/Rejected')
        
        file = pending_dir / f'{email_id}.md'
        if file.exists():
            rejected_dir.mkdir(exist_ok=True)
            shutil.move(str(file), str(rejected_dir / file.name))
        
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()
    
    def approve_all(self):
        """Approve all pending emails"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        approved_dir = Path('./AI_Employee_Vault/Approved')
        
        approved_dir.mkdir(exist_ok=True)
        count = 0
        
        for file in pending_dir.glob('*.md'):
            shutil.move(str(file), str(approved_dir / file.name))
            count += 1
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = json.dumps({'message': f'Approved {count} emails'})
        self.wfile.write(response.encode('utf-8'))
    
    def reject_all(self):
        """Reject all pending emails"""
        pending_dir = Path('./AI_Employee_Vault/Pending_Approval')
        rejected_dir = Path('./AI_Employee_Vault/Rejected')
        
        rejected_dir.mkdir(exist_ok=True)
        count = 0
        
        for file in pending_dir.glob('*.md'):
            shutil.move(str(file), str(rejected_dir / file.name))
            count += 1
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = json.dumps({'message': f'Rejected {count} emails'})
        self.wfile.write(response.encode('utf-8'))
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass


def run_server(port=8080):
    """Start the approval dashboard server"""
    server = HTTPServer(('localhost', port), ApprovalDashboardHandler)
    print(f"""
╔═══════════════════════════════════════════════════════════╗
║   AI Employee - Approval Dashboard                        ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║   Open in browser: http://localhost:{port}                 ║
║                                                           ║
║   Press Ctrl+C to stop the server                         ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")
    server.serve_forever()


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
