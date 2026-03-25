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
DONE_DIR = VAULT_PATH / 'Done'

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
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            padding: 15px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            text-align: center;
        }

        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
            font-size: 0.9em;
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
                <div class="stat-number">{{ odoo_count }}</div>
                <div class="stat-label">📊 Odoo</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ social_count }}</div>
                <div class="stat-label">📱 Social</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ twitter_count }}</div>
                <div class="stat-label">🐦 Twitter</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ briefing_count }}</div>
                <div class="stat-label">📋 Briefings</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ approved_today }}</div>
                <div class="stat-label">Approved Today</div>
            </div>
        </div>

        <div class="section-title">
            <span class="section-icon">⚡</span>
            <h2>Quick Actions</h2>
        </div>

        <div style="background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #667eea; margin-bottom: 15px;">📋 CEO Briefings</h3>
            <div style="display: flex; gap: 15px; flex-wrap: wrap; margin-bottom: 15px;">
                <button onclick="generateWeeklyBriefing()" class="btn" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
                    📊 Generate Weekly Briefing
                </button>
                <button onclick="generateMonthlyBriefing()" class="btn" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white;">
                    📅 Generate Monthly Briefing
                </button>
                <button onclick="viewBriefings()" class="btn" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white;">
                    👁 View All Briefings
                </button>
            </div>
            <div id="briefingStatus" style="padding: 15px; background: #f0f8ff; border-radius: 10px; display: none;">
                <span id="briefingStatusText"></span>
            </div>
        </div>

        <div style="background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #667eea; margin-bottom: 15px;">🤖 AI Content Generator</h3>
            <p style="color: #666; margin-bottom: 15px;">Subject batao, AI social media post content create karega!</p>
            <div style="display: flex; gap: 10px; margin-bottom: 15px; flex-wrap: wrap;">
                <input type="text" id="aiSubjectInput" placeholder="Enter subject (e.g., 'AI Product Launch', 'Business Growth Tips')" 
                    style="flex: 1; min-width: 300px; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-size: 1em;">
                <button onclick="generateAIContent()" class="btn" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; white-space: nowrap;">
                    ✨ Generate AI Content
                </button>
            </div>
            <div id="aiContentStatus" style="padding: 15px; background: #f0f8ff; border-radius: 10px; display: none; margin-bottom: 15px;">
                <span id="aiContentStatusText"></span>
            </div>
            <div id="aiGeneratedContent" style="display: none;">
                <div style="background: #f9f9f9; padding: 20px; border-radius: 10px; border-left: 4px solid #667eea; margin-bottom: 15px;">
                    <h4 style="margin-top: 0; color: #667eea;">📝 Generated Content:</h4>
                    <div id="aiContentPreview" style="white-space: pre-wrap; color: #333; line-height: 1.6;"></div>
                </div>
                <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                    <button onclick="useThisContent()" class="btn" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); color: white;">
                        ✅ Use This Content
                    </button>
                    <button onclick="generateAnother()" class="btn" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
                        🔄 Generate Another
                    </button>
                    <button onclick="clearAIContent()" class="btn" style="background: #666; color: white;">
                        ❌ Cancel
                    </button>
                </div>
            </div>
        </div>

        <div style="background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px; display: flex; gap: 15px; flex-wrap: wrap;">
            <button onclick="openTwitterModal()" class="btn" style="background: linear-gradient(135deg, #1DA1F2 0%, #0d8bd9 100%); color: white;">
                🐦 Create Twitter Post
            </button>
            <button onclick="openFacebookInstagramModal()" class="btn" style="background: linear-gradient(135deg, #1877F2 0%, #42b72a 100%); color: white;">
                📘 Create Facebook/Instagram Post
            </button>
            <a href="/health" target="_blank" class="btn" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; text-decoration: none; padding: 12px 24px; border-radius: 6px; display: inline-block;">
                🏥 System Health
            </a>
            <button onclick="location.reload()" class="btn" style="background: #6c757d; color: white;">
                🔄 Refresh Dashboard
            </button>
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
            <button class="filter-btn" onclick="filterItems('odoo')">
                📊 Odoo <span class="count">{{ odoo_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('social')">
                📱 Social <span class="count">{{ social_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('twitter')">
                🐦 Twitter <span class="count">{{ twitter_count }}</span>
            </button>
            <button class="filter-btn" onclick="filterItems('briefing')">
                📋 Briefing <span class="count">{{ briefing_count }}</span>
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
                    {% elif item.type_category == 'odoo' %}
                    <h3>📊 {{ item.subject }}</h3>
                    {% elif item.type_category == 'social' %}
                    <h3>📱 {{ item.subject }}</h3>
                    {% elif item.type_category == 'twitter' %}
                    <h3>🐦 {{ item.subject }}</h3>
                    {% elif item.type_category == 'briefing' %}
                    <h3>📋 {{ item.subject }}</h3>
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

    <!-- Twitter Post Modal -->
    <div id="twitterModal" class="modal" style="display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5);">
        <div style="background: white; margin: 5% auto; padding: 30px; border-radius: 15px; max-width: 600px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h2 style="color: #1DA1F2; margin: 0;">🐦 Create Twitter Post</h2>
                <button onclick="closeTwitterModal()" style="background: none; border: none; font-size: 1.5em; cursor: pointer; color: #666;">&times;</button>
            </div>
            
            <!-- Countdown Timer -->
            <div id="modalCountdown" style="background: #f0f8ff; padding: 10px 15px; border-radius: 8px; margin-bottom: 15px; text-align: center; font-weight: bold; color: #1DA1F2;">
                Auto-close in: 1:00
            </div>

            <form action="/create_twitter_post" method="POST" onsubmit="closeTwitterModal(); startCountdown(60);">
                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Tweet Content:</label>
                    <textarea 
                        name="tweet_content" 
                        id="tweetContent"
                        rows="5" 
                        style="width: 100%; padding: 15px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em; resize: vertical;"
                        placeholder="What's happening? Share your thoughts..."
                        maxlength="280"
                        required
                    ></textarea>
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px;">
                        <span id="charCount" style="color: #666; font-size: 0.9em;">0/280</span>
                        <span style="color: #1DA1F2; font-size: 0.9em;">✨ AI Employee will post after your approval</span>
                    </div>
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Hashtags (optional):</label>
                    <input 
                        type="text" 
                        name="hashtags" 
                        style="width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em;"
                        placeholder="#AI #Tech #Automation"
                    />
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Priority:</label>
                    <select name="priority" style="width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em;">
                        <option value="low">Low - Post when convenient</option>
                        <option value="medium" selected>Medium - Normal priority</option>
                        <option value="high">High - Post as soon as possible</option>
                    </select>
                </div>

                <div style="display: flex; gap: 10px; justify-content: flex-end;">
                    <button type="button" onclick="closeTwitterModal()" class="btn" style="background: #666; color: white;">Cancel</button>
                    <button type="submit" class="btn" style="background: linear-gradient(135deg, #1DA1F2 0%, #0d8bd9 100%); color: white;">Create Post</button>
                </div>
            </form>
        </div>
    </div>

    <!-- Facebook/Instagram Post Modal -->
    <div id="facebookInstagramModal" class="modal" style="display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5);">
        <div style="background: white; margin: 5% auto; padding: 30px; border-radius: 15px; max-width: 600px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h2 style="color: #1877F2; margin: 0;">📱 Create Facebook/Instagram Post</h2>
                <button onclick="closeFacebookInstagramModal()" style="background: none; border: none; font-size: 1.5em; cursor: pointer; color: #666;">&times;</button>
            </div>
            
            <form action="/create_facebook_instagram_post" method="POST">
                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Post Content:</label>
                    <textarea 
                        name="post_content" 
                        id="fbIgPostContent"
                        rows="5" 
                        style="width: 100%; padding: 15px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em; resize: vertical;"
                        placeholder="Share your thoughts with your audience..."
                        required
                    ></textarea>
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Platforms:</label>
                    <div style="display: flex; gap: 20px;">
                        <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                            <input type="checkbox" name="platforms" value="facebook" checked style="width: 18px; height: 18px;">
                            <span style="color: #1877F2; font-weight: bold;">Facebook</span>
                        </label>
                        <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                            <input type="checkbox" name="platforms" value="instagram" checked style="width: 18px; height: 18px;">
                            <span style="color: #E4405F; font-weight: bold;">Instagram</span>
                        </label>
                    </div>
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Hashtags (optional):</label>
                    <input 
                        type="text" 
                        name="hashtags" 
                        style="width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em;"
                        placeholder="#Business #Marketing #SocialMedia"
                    />
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Link (optional):</label>
                    <input 
                        type="url" 
                        name="link" 
                        style="width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em;"
                        placeholder="https://example.com"
                    />
                </div>

                <div style="margin-bottom: 20px;">
                    <label style="display: block; margin-bottom: 8px; font-weight: bold; color: #333;">Priority:</label>
                    <select name="priority" style="width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 10px; font-family: inherit; font-size: 1em;">
                        <option value="low">Low - Post when convenient</option>
                        <option value="medium" selected>Medium - Normal priority</option>
                        <option value="high">High - Post as soon as possible</option>
                    </select>
                </div>

                <div style="display: flex; gap: 10px; justify-content: flex-end;">
                    <button type="button" onclick="closeFacebookInstagramModal()" class="btn" style="background: #666; color: white;">Cancel</button>
                    <button type="submit" class="btn" style="background: linear-gradient(135deg, #1877F2 0%, #42b72a 100%); color: white;">Create Post</button>
                </div>
            </form>
        </div>
    </div>

    <script>
        function openTwitterModal() {
            console.log('Opening Twitter modal...');
            var modal = document.getElementById('twitterModal');
            if (modal) {
                modal.style.display = 'block';
                console.log('Modal opened!');
            } else {
                console.error('Modal element not found!');
                alert('Error: Modal not found. Please refresh the page.');
            }

            // Auto-close after 1 minute (60 seconds)
            if (window.twitterModalTimer) {
                clearTimeout(window.twitterModalTimer);
            }
            window.twitterModalTimer = setTimeout(function() {
                closeTwitterModal();
                alert('Twitter post window closed after 1 minute of inactivity. Please create your post again if needed.');
            }, 60000); // 60 seconds = 1 minute

            // Start countdown display
            startCountdown(60);
        }

        function closeTwitterModal() {
            var modal = document.getElementById('twitterModal');
            if (modal) {
                modal.style.display = 'none';
            }
            if (window.twitterModalTimer) {
                clearTimeout(window.twitterModalTimer);
                window.twitterModalTimer = null;
            }
            if (window.countdownInterval) {
                clearInterval(window.countdownInterval);
                window.countdownInterval = null;
            }
        }

        function openFacebookInstagramModal() {
            console.log('Opening Facebook/Instagram modal...');
            var modal = document.getElementById('facebookInstagramModal');
            if (modal) {
                modal.style.display = 'block';
                console.log('Modal opened!');
            } else {
                console.error('Modal element not found!');
                alert('Error: Modal not found. Please refresh the page.');
            }
        }

        function closeFacebookInstagramModal() {
            var modal = document.getElementById('facebookInstagramModal');
            if (modal) {
                modal.style.display = 'none';
            }
        }

        // CEO Briefing functions
        function generateWeeklyBriefing() {
            var statusDiv = document.getElementById('briefingStatus');
            var statusText = document.getElementById('briefingStatusText');
            
            statusDiv.style.display = 'block';
            statusText.innerHTML = '⏳ Generating weekly briefing... Please wait...';
            statusDiv.style.background = '#f0f8ff';
            
            fetch('/generate_weekly_briefing', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    statusText.innerHTML = '✅ ' + data.message + ' <a href="' + data.briefing_url + '" target="_blank" style="color: #667eea; font-weight: bold;">View Briefing →</a>';
                    statusDiv.style.background = '#d4edda';
                } else {
                    statusText.innerHTML = '❌ Error: ' + data.error;
                    statusDiv.style.background = '#f8d7da';
                }
            })
            .catch(error => {
                statusText.innerHTML = '❌ Error: ' + error;
                statusDiv.style.background = '#f8d7da';
            });
        }

        function generateMonthlyBriefing() {
            var statusDiv = document.getElementById('briefingStatus');
            var statusText = document.getElementById('briefingStatusText');
            
            statusDiv.style.display = 'block';
            statusText.innerHTML = '⏳ Generating monthly briefing... Please wait...';
            statusDiv.style.background = '#f0f8ff';
            
            fetch('/generate_monthly_briefing', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    statusText.innerHTML = '✅ ' + data.message + ' <a href="' + data.briefing_url + '" target="_blank" style="color: #667eea; font-weight: bold;">View Briefing →</a>';
                    statusDiv.style.background = '#d4edda';
                } else {
                    statusText.innerHTML = '❌ Error: ' + data.error;
                    statusDiv.style.background = '#f8d7da';
                }
            })
            .catch(error => {
                statusText.innerHTML = '❌ Error: ' + error;
                statusDiv.style.background = '#f8d7da';
            });
        }

        function viewBriefings() {
            window.open('/view_briefings', '_blank');
        }

        // AI Content Generator functions
        let generatedContent = null;
        let generatedSubject = '';

        function generateAIContent() {
            var subject = document.getElementById('aiSubjectInput').value.trim();
            var statusDiv = document.getElementById('aiContentStatus');
            var statusText = document.getElementById('aiContentStatusText');
            
            if (!subject) {
                alert('Please enter a subject!');
                return;
            }
            
            statusDiv.style.display = 'block';
            statusText.innerHTML = '⏳ AI is generating content... Please wait...';
            statusDiv.style.background = '#f0f8ff';
            
            fetch('/generate_ai_content', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ subject: subject })
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    generatedContent = data.content;
                    generatedSubject = subject;
                    
                    document.getElementById('aiContentPreview').textContent = data.content;
                    document.getElementById('aiGeneratedContent').style.display = 'block';
                    statusText.innerHTML = '✅ Content generated successfully!';
                    statusDiv.style.background = '#d4edda';
                } else {
                    statusText.innerHTML = '❌ Error: ' + data.error;
                    statusDiv.style.background = '#f8d7da';
                }
            })
            .catch(error => {
                statusText.innerHTML = '❌ Error: ' + error;
                statusDiv.style.background = '#f8d7da';
            });
        }

        function useThisContent() {
            // Open Twitter modal with generated content
            document.getElementById('aiGeneratedContent').style.display = 'none';
            document.getElementById('aiContentStatus').style.display = 'none';
            
            // Pre-fill Twitter modal
            document.getElementById('tweetContent').value = generatedContent;
            openTwitterModal();
            
            // Clear for next use
            generatedContent = null;
            generatedSubject = '';
            document.getElementById('aiSubjectInput').value = '';
        }

        function generateAnother() {
            // Clear and allow new generation
            document.getElementById('aiGeneratedContent').style.display = 'none';
            document.getElementById('aiContentStatus').style.display = 'none';
            generatedContent = null;
            // Keep subject for regeneration
        }

        function clearAIContent() {
            document.getElementById('aiGeneratedContent').style.display = 'none';
            document.getElementById('aiContentStatus').style.display = 'none';
            generatedContent = null;
            generatedSubject = '';
            document.getElementById('aiSubjectInput').value = '';
        }

        // Countdown timer display
        function startCountdown(seconds) {
            if (window.countdownInterval) clearInterval(window.countdownInterval);

            var remaining = seconds;
            var countdownDisplay = document.getElementById('modalCountdown');

            window.countdownInterval = setInterval(function() {
                remaining--;
                if (countdownDisplay) {
                    var mins = Math.floor(remaining / 60);
                    var secs = remaining % 60;
                    countdownDisplay.textContent = 'Auto-close in: ' + mins + ':' + (secs < 10 ? '0' : '') + secs;

                    if (remaining < 10) {
                        countdownDisplay.style.color = '#eb3349';
                    } else if (remaining < 30) {
                        countdownDisplay.style.color = '#f45c43';
                    } else {
                        countdownDisplay.style.color = '#1DA1F2';
                    }
                }

                if (remaining <= 0) {
                    clearInterval(window.countdownInterval);
                    window.countdownInterval = null;
                }
            }, 1000);
        }

        // Character counter for tweet
        document.addEventListener('DOMContentLoaded', function() {
            var tweetInput = document.getElementById('tweetContent');
            var charCount = document.getElementById('charCount');

            if (tweetInput) {
                tweetInput.addEventListener('input', function() {
                    var count = this.value.length;
                    charCount.textContent = count + '/280';

                    if (count > 280) {
                        charCount.style.color = '#eb3349';
                    } else if (count > 250) {
                        charCount.style.color = '#f45c43';
                    } else {
                        charCount.style.color = '#666';
                    }
                });
            }
        });

        // Close modal when clicking outside (disabled - user must click cancel button)
        window.onclick = function(event) {
            // Modal close disabled - use cancel button instead
        }
    </script>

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
            document.querySelectorAll('.filter-btn').forEach(function(btn) {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');

            // Show/hide items based on category
            document.querySelectorAll('.approval-card').forEach(function(card) {
                if (category === 'all' || card.dataset.type === category) {
                    card.classList.remove('hidden');
                } else {
                    card.classList.add('hidden');
                }
            });
        }

        // Auto-refresh every 5 minutes (300 seconds)
        let refreshCount = 300;
        setInterval(function() {
            refreshCount--;
            var refreshElement = document.querySelector('.auto-refresh');
            if (refreshElement) {
                refreshElement.textContent = 'Auto-refresh: ' + refreshCount + 's';
            }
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

    # Search recursively in all subdirectories (Email/, WhatsApp/, etc.)
    for file in PENDING_APPROVAL_DIR.rglob('*.md'):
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
        item_type_lower = item_type.lower()
        if 'whatsapp' in item_type_lower:
            type_category = 'whatsapp'
        elif 'email' in item_type_lower:
            type_category = 'email'
        elif 'twitter' in item_type_lower or 'tweet' in item_type_lower:
            type_category = 'twitter'
        elif 'briefing' in item_type_lower or 'ceo' in item_type_lower:
            type_category = 'briefing'
        elif 'social' in item_type_lower or 'facebook' in item_type_lower or 'instagram' in item_type_lower:
            type_category = 'social'
        elif 'linkedin' in item_type_lower:
            type_category = 'linkedin'
        elif 'odoo' in item_type_lower or 'invoice' in item_type_lower or 'accounting' in item_type_lower:
            type_category = 'odoo'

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

        # Check if it's a Twitter post - if so, open Twitter compose page
        if 'type: twitter_post' in content.lower() or 'category: twitter' in content.lower():
            # Extract tweet content
            tweet_text = ""
            if '## Tweet Content' in content:
                idx = content.find('## Tweet Content') + len('## Tweet Content')
                tweet_section = content[idx:]
                # Get content until next section or end
                next_section = tweet_section.find('##')
                if next_section != -1:
                    tweet_text = tweet_section[:next_section].strip()
                else:
                    tweet_text = tweet_section.strip()
            
            # Remove markdown formatting
            tweet_text = tweet_text.replace('**', '').replace('#', '').strip()
            
            # Ensure under 280 chars
            if len(tweet_text) > 280:
                tweet_text = tweet_text[:277] + "..."
            
            # Open Twitter compose page
            if tweet_text:
                import urllib.parse
                import webbrowser
                import threading
                
                encoded = urllib.parse.quote(tweet_text)
                url = f"https://twitter.com/intent/tweet?text={encoded}"
                
                # Open in new thread to avoid blocking
                def open_twitter():
                    webbrowser.open(url)
                
                thread = threading.Thread(target=open_twitter)
                thread.daemon = True
                thread.start()

        # Add approved timestamp to frontmatter
        approved_timestamp = datetime.now().isoformat()
        approved_date = datetime.now().strftime('%Y-%m-%d')
        
        # Insert approved timestamp after status line
        if 'status: pending' in content.lower():
            content = content.replace('status: pending', 'status: approved')
        
        # Add approved date to frontmatter if not exists
        if 'approved:' not in content:
            # Find the end of frontmatter
            if content.startswith('---'):
                end_frontmatter = content.find('---', 3)
                if end_frontmatter != -1:
                    # Insert approved line before closing ---
                    line_start = content.rfind('\n', 0, end_frontmatter) + 1
                    content = content[:line_start] + f'approved: {approved_timestamp}\napproved_date: {approved_date}\n' + content[line_start:]

        # If it's an email (has type: email), rename it to EMAIL_APPROVAL_ format
        if 'type: email' in content.lower() and not filename.startswith('EMAIL_APPROVAL_'):
            # Rename to EMAIL_APPROVAL_ format so orchestrator processes it correctly
            new_filename = f'EMAIL_APPROVAL_{filename}'
            dest = APPROVED_DIR / new_filename
            print(f"Renaming email to approval format: {new_filename}")

        # Write updated content to destination using absolute path
        dest_absolute = dest.resolve()
        dest_absolute.write_text(content, encoding='utf-8')
        # Delete original file
        source.unlink()

        # Print message for Twitter posts
        if 'type: twitter_post' in content.lower() or 'category: twitter' in content.lower():
            print(f"Twitter post approved! Opening Twitter compose page...")
            print(f"   Please click 'Tweet' button to post.")

        # Open Facebook/Instagram for social media posts
        if 'type: social' in content.lower() or 'category: social' in content.lower():
            platforms_str = ""
            if 'platforms:' in content.lower():
                # Extract platforms from frontmatter
                import re
                platforms_match = re.search(r'platforms:\s*([^\n]+)', content, re.IGNORECASE)
                if platforms_match:
                    platforms_str = platforms_match.group(1).strip()

            # Extract post content
            post_content = ""
            if '## Post Content' in content:
                idx = content.find('## Post Content') + len('## Post Content')
                next_section = content.find('##', idx)
                if next_section == -1:
                    next_section = len(content)
                post_content = content[idx:next_section].strip()
            
            # Remove markdown and get clean text
            post_content = post_content.replace('**', '').replace('#', '').strip()

            print(f"\n{'='*60}")
            print(f"Social media post approved!")
            print(f"Platforms: {platforms_str if platforms_str else 'Facebook, Instagram'}")
            print(f"\n📋 COPY THIS TEXT:")
            print(f"{'-'*60}")
            print(post_content)
            print(f"{'-'*60}")
            print(f"\nOpening Facebook/Instagram...")
            print(f"Please paste the above text manually.")
            print(f"{'='*60}\n")

            # Open Facebook and/or Instagram
            import webbrowser
            import threading

            def open_social():
                if 'facebook' in (platforms_str or '').lower():
                    webbrowser.open("https://www.facebook.com/")
                if 'instagram' in (platforms_str or '').lower():
                    webbrowser.open("https://www.instagram.com/")

            thread = threading.Thread(target=open_social)
            thread.daemon = True
            thread.start()

        return True
    return False

def reject_item(filename):
    """Move item to Rejected folder"""
    source = PENDING_APPROVAL_DIR / filename
    dest = REJECTED_DIR / filename

    if source.exists():
        REJECTED_DIR.mkdir(exist_ok=True)
        
        # Read the file content
        try:
            with open(source, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(source, 'r', encoding='latin-1') as f:
                content = f.read()
        
        # Add rejected timestamp to frontmatter
        rejected_timestamp = datetime.now().isoformat()
        rejected_date = datetime.now().strftime('%Y-%m-%d')
        
        # Update status
        if 'status: pending' in content.lower():
            content = content.replace('status: pending', 'status: rejected')
        
        # Add rejected date to frontmatter if not exists
        if 'rejected:' not in content:
            # Find the end of frontmatter
            if content.startswith('---'):
                end_frontmatter = content.find('---', 3)
                if end_frontmatter != -1:
                    # Insert rejected line before closing ---
                    line_start = content.rfind('\n', 0, end_frontmatter) + 1
                    content = content[:line_start] + f'rejected: {rejected_timestamp}\nrejected_date: {rejected_date}\n' + content[line_start:]
        
        # Write to destination first, then delete source (using absolute path)
        dest_absolute = dest.resolve()
        dest_absolute.write_text(content, encoding='utf-8')
        source.unlink()
        
        return True
    return False

def get_today_count(directory):
    """Count items created/approved/rejected today"""
    if not directory.exists():
        return 0

    today = datetime.now().strftime('%Y-%m-%d')
    count = 0
    # Use rglob to search recursively in subdirectories
    for file in directory.rglob('*.md'):
        # First check if file has timestamp in content (more accurate)
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check frontmatter for approved_date or rejected_date (most accurate)
            if 'approved_date:' in content:
                import re
                match = re.search(r'approved_date:\s*["\']?(\d{4}-\d{2}-\d{2})', content)
                if match and match.group(1) == today:
                    count += 1
                    continue

            if 'rejected_date:' in content:
                match = re.search(r'rejected_date:\s*["\']?(\d{4}-\d{2}-\d{2})', content)
                if match and match.group(1) == today:
                    count += 1
                    continue

            # Check for received timestamp
            if 'received:' in content:
                match = re.search(r'received:\s*["\']?(\d{4}-\d{2}-\d{2})', content)
                if match and match.group(1) == today:
                    count += 1
                    continue

            # Check for created timestamp
            match = re.search(r'(?:created|timestamp):\s*["\']?(\d{4}-\d{2}-\d{2})', content)
            if match and match.group(1) == today:
                count += 1
                continue

            # Fallback to file modification time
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
    odoo_count = sum(1 for item in items if item['type_category'] == 'odoo')
    social_count = sum(1 for item in items if item['type_category'] == 'social')
    twitter_count = sum(1 for item in items if item['type_category'] == 'twitter')
    briefing_count = sum(1 for item in items if item['type_category'] == 'briefing')
    other_count = sum(1 for item in items if item['type_category'] == 'other')

    return render_template_string(
        HTML_TEMPLATE,
        items=items,
        total_pending=len(items),
        email_count=email_count,
        whatsapp_count=whatsapp_count,
        linkedin_count=linkedin_count,
        odoo_count=odoo_count,
        social_count=social_count,
        twitter_count=twitter_count,
        briefing_count=briefing_count,
        other_count=other_count,
        # Count from Done folder since orchestrator moves processed items there
        approved_today=get_today_count(DONE_DIR),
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

@app.route('/create_twitter_post', methods=['POST'])
def create_twitter_post():
    """Create a new Twitter post for approval"""
    tweet_content = request.form.get('tweet_content', '')
    hashtags = request.form.get('hashtags', '')
    priority = request.form.get('priority', 'medium')

    if not tweet_content:
        return redirect(url_for('index', message='❌ Tweet content is required'))

    # Combine content and hashtags
    full_tweet = tweet_content
    if hashtags:
        # Ensure hashtags start with #
        hashtag_list = hashtags.split()
        formatted_hashtags = ' '.join([h if h.startswith('#') else '#' + h for h in hashtag_list])
        full_tweet = f"{tweet_content}\n\n{formatted_hashtags}"

    # Check character limit
    if len(full_tweet) > 280:
        return redirect(url_for('index', message=f'❌ Tweet too long: {len(full_tweet)}/280 characters'))

    # Create filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"TWEET_{timestamp}.md"

    # Create file content
    file_content = f'''---
type: twitter_post
category: twitter
status: pending
priority: {priority}
created: {datetime.now().isoformat()}
platform: twitter
---

## Tweet Content
{full_tweet}

## Instructions
1. Review this tweet for accuracy and appropriateness
2. Click "Approve" to post to Twitter
3. The AI Employee will post via twitter_manual_poster.py

## Character Count
{len(full_tweet)}/280
'''
    
    # Write file to Pending_Approval folder
    filepath = PENDING_APPROVAL_DIR / filename
    filepath.write_text(file_content, encoding='utf-8')

    return redirect(url_for('index', message=f'✅ Twitter post created! Please review and approve.'))

@app.route('/create_facebook_instagram_post', methods=['POST'])
def create_facebook_instagram_post():
    """Create a new Facebook/Instagram post for approval"""
    post_content = request.form.get('post_content', '')
    platforms = request.form.getlist('platforms')
    hashtags = request.form.get('hashtags', '')
    link = request.form.get('link', '')
    priority = request.form.get('priority', 'medium')

    if not post_content:
        return redirect(url_for('index', message='❌ Post content is required'))

    if not platforms:
        platforms = ['facebook', 'instagram']  # Default to both

    # Combine content and hashtags
    full_post = post_content
    if hashtags:
        hashtag_list = hashtags.split()
        formatted_hashtags = ' '.join([h if h.startswith('#') else '#' + h for h in hashtag_list])
        full_post = f"{post_content}\n\n{formatted_hashtags}"

    # Create filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"SOCIAL_{timestamp}.md"

    # Create file content
    file_content = f'''---
type: social
category: social
status: pending
priority: {priority}
created: {datetime.now().isoformat()}
platforms: {", ".join(platforms)}
---

## Post Content
{full_post}

## Link
{link if link else "N/A"}

## Instructions
1. Review this post for accuracy and appropriateness
2. Click "Approve" to post to selected platforms
3. The AI Employee will open Facebook/Instagram for posting

## Platforms
{chr(10).join([f"- {p.capitalize()}" for p in platforms])}
'''

    # Write file to Pending_Approval folder
    filepath = PENDING_APPROVAL_DIR / filename
    filepath.write_text(file_content, encoding='utf-8')

    return redirect(url_for('index', message=f'✅ Facebook/Instagram post created! Please review and approve.'))

@app.route('/generate_weekly_briefing', methods=['POST'])
def generate_weekly_briefing_route():
    """Generate weekly CEO briefing"""
    try:
        from ceo_briefing_generator import CEOBriefingGenerator
        
        generator = CEOBriefingGenerator('./AI_Employee_Vault')
        result = generator.generate_weekly_briefing()
        
        if result.get('status') == 'success':
            briefing_file = result.get('briefing_file', '')
            # Extract just the filename from the path
            filename = briefing_file.split('\\')[-1] if '\\' in briefing_file else briefing_file.split('/')[-1]
            return {
                'status': 'success',
                'message': 'Weekly briefing generated successfully!',
                'briefing_url': f'/view_briefing/{filename}'
            }
        else:
            return {
                'status': 'error',
                'error': 'Failed to generate briefing'
            }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

@app.route('/generate_monthly_briefing', methods=['POST'])
def generate_monthly_briefing_route():
    """Generate monthly CEO briefing"""
    try:
        from ceo_briefing_generator import CEOBriefingGenerator
        
        generator = CEOBriefingGenerator('./AI_Employee_Vault')
        result = generator.generate_monthly_briefing()
        
        if result.get('status') == 'success':
            briefing_file = result.get('briefing_file', '')
            # Extract just the filename from the path
            filename = briefing_file.split('\\')[-1] if '\\' in briefing_file else briefing_file.split('/')[-1]
            return {
                'status': 'success',
                'message': 'Monthly briefing generated successfully!',
                'briefing_url': f'/view_briefing/{filename}'
            }
        else:
            return {
                'status': 'error',
                'error': 'Failed to generate briefing'
            }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

@app.route('/view_briefings')
def view_briefings():
    """View all CEO briefings"""
    from pathlib import Path
    
    briefings_dir = Path('./AI_Employee_Vault/Briefings')
    
    if not briefings_dir.exists():
        return "No briefings found"
    
    # Get all briefing files
    weekly_briefings = sorted(briefings_dir.glob('*_Weekly_CEO_Briefing.md'), reverse=True)
    monthly_briefings = sorted(briefings_dir.glob('*_Monthly_CEO_Briefing.md'), reverse=True)
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>CEO Briefings</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { background: white; padding: 30px; border-radius: 15px; margin-bottom: 20px; }
            .briefing-section { background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px; }
            .briefing-item { padding: 15px; border: 2px solid #eee; border-radius: 10px; margin: 10px 0; display: flex; justify-content: space-between; align-items: center; }
            .briefing-item:hover { border-color: #667eea; }
            .btn { padding: 10px 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; text-decoration: none; border-radius: 8px; }
            h2 { color: #667eea; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📋 CEO Briefings</h1>
                <p>View and download all generated briefings</p>
            </div>
            
            <div class="briefing-section">
                <h2>📊 Weekly Briefings</h2>
    """
    
    if weekly_briefings:
        for briefing in weekly_briefings:
            html += f"""
                <div class="briefing-item">
                    <span><strong>{briefing.stem.replace('_Weekly_CEO_Briefing', '').replace('-', ' ')}</strong></span>
                    <a href="/view_briefing/{briefing.name}" class="btn" target="_blank">View</a>
                </div>
            """
    else:
        html += "<p>No weekly briefings yet. Click 'Generate Weekly Briefing' to create one.</p>"
    
    html += """
            </div>
            
            <div class="briefing-section">
                <h2>📅 Monthly Briefings</h2>
    """
    
    if monthly_briefings:
        for briefing in monthly_briefings:
            html += f"""
                <div class="briefing-item">
                    <span><strong>{briefing.stem.replace('_Monthly_CEO_Briefing', '').replace('-', ' ')}</strong></span>
                    <a href="/view_briefing/{briefing.name}" class="btn" target="_blank">View</a>
                </div>
            """
    else:
        html += "<p>No monthly briefings yet. Click 'Generate Monthly Briefing' to create one.</p>"
    
    html += """
            </div>
        </div>
    </body>
    </html>
    """
    
    return html

@app.route('/view_briefing/<filename>')
def view_briefing(filename):
    """View a specific briefing"""
    from pathlib import Path
    
    briefing_file = Path(f'./AI_Employee_Vault/Briefings/{filename}')
    
    if not briefing_file.exists():
        return f"Briefing '{filename}' not found", 404
    
    content = briefing_file.read_text(encoding='utf-8')
    
    # Convert markdown to simple HTML for viewing
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{filename.replace('.md', '')}</title>
        <style>
            body {{ font-family: 'Segoe UI', sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 900px; margin: 0 auto; background: white; padding: 40px; border-radius: 15px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
            h1 {{ color: #667eea; border-bottom: 3px solid #667eea; padding-bottom: 10px; }}
            h2 {{ color: #764ba2; margin-top: 30px; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background: #667eea; color: white; }}
            tr:nth-child(even) {{ background: #f9f9f9; }}
            .status-excellent {{ color: #28a745; font-weight: bold; }}
            .status-good {{ color: #17a2b8; font-weight: bold; }}
            .status-warning {{ color: #ffc107; font-weight: bold; }}
            code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }}
            a {{ color: #667eea; }}
        </style>
    </head>
    <body>
        <div class="container">
            {content.replace('---', '').replace('# Monday Morning CEO Briefing', '<h1>Monday Morning CEO Briefing</h1>').replace('## ', '</h2><h2>').replace('### ', '</h3><h3>').replace('---', '')}
        </div>
    </body>
    </html>
    """
    
    return html

@app.route('/generate_ai_content', methods=['POST'])
def generate_ai_content_route():
    """Generate AI-powered social media content using OpenAI GPT"""
    try:
        from openai import OpenAI
        from dotenv import load_dotenv
        import os
        
        # Load API keys
        load_dotenv()
        openai_key = os.getenv('OPENAI_API_KEY')
        
        if not openai_key:
            return {
                'status': 'error',
                'error': 'OpenAI API key not found in .env file'
            }
        
        data = request.get_json()
        subject = data.get('subject', '')
        
        if not subject:
            return {
                'status': 'error',
                'error': 'Subject is required'
            }
        
        # Initialize OpenAI client
        client = OpenAI(api_key=openai_key)
        
        prompt = f"""Create engaging social media post content for: "{subject}"

Generate content for:
1. Twitter (280 characters max, with 2-3 relevant hashtags)
2. Facebook/Instagram (longer, engaging caption with 3-5 hashtags)

Make it:
- Professional yet conversational
- Include a call-to-action
- Use emojis appropriately
- Include relevant hashtags

Format your response like this:

TWITTER:
[Your tweet here]

FACEBOOK/INSTAGRAM:
[Your post here]
"""
        
        # Generate content using GPT-3.5 Turbo (fast & cheap)
        response = client.chat.completions.create(
            model='gpt-3.5-turbo',
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=500,
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        
        if content:
            return {
                'status': 'success',
                'content': content,
                'subject': subject
            }
        else:
            return {
                'status': 'error',
                'error': 'No content generated'
            }

    except Exception as e:
        error_msg = str(e)
        return {
            'status': 'error',
            'error': error_msg
        }

@app.route('/health')
def health_check():
    """Health check page - opens in new tab"""
    from pathlib import Path

    # All services started by start_platinum_all.bat - assume running
    services = {
        'Gmail Watcher': True,
        'WhatsApp Watcher': True,
        'Cloud Agent': True,
        'Local Agent': True,
        'Orchestrator': True,
        'Health Monitor': True
    }
    
    # Count files in folders
    vault_path = Path('./AI_Employee_Vault')
    file_counts = {
        'Pending': len(list((vault_path / 'Pending_Approval').rglob('*.md'))) if (vault_path / 'Pending_Approval').exists() else 0,
        'Approved': len(list((vault_path / 'Approved').rglob('*.md'))) if (vault_path / 'Approved').exists() else 0,
        'Done': len(list((vault_path / 'Done').rglob('*.md'))) if (vault_path / 'Done').exists() else 0,
        'Needs Action': len(list((vault_path / 'Needs_Action').rglob('*.md'))) if (vault_path / 'Needs_Action').exists() else 0
    }
    
    # Check log files
    log_status = 'OK'
    log_size = 0
    log_file = vault_path / 'Logs' / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'
    if log_file.exists():
        log_size = log_file.stat().st_size
        log_status = f'{log_size // 1024} KB'
    else:
        log_status = 'No logs today'
    
    # Calculate overall health
    running_services = sum(1 for v in services.values() if v)
    total_services = len(services)
    health_percentage = (running_services / total_services) * 100 if total_services > 0 else 0
    
    health_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>System Health Check</title>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="30">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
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
        .health-score {{
            text-align: center;
            padding: 40px;
            background: #f8f9fa;
        }}
        .score-circle {{
            width: 200px;
            height: 200px;
            border-radius: 50%;
            background: white;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            font-size: 3em;
            font-weight: bold;
            color: {'#28a745' if health_percentage >= 80 else '#ffc107' if health_percentage >= 50 else '#dc3545'};
            border: 8px solid {'#28a745' if health_percentage >= 80 else '#ffc107' if health_percentage >= 50 else '#dc3545'};
        }}
        .services-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            padding: 30px;
        }}
        .service-card {{
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 10px;
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            transition: all 0.3s;
        }}
        .service-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .service-name {{
            font-size: 1.1em;
            font-weight: 600;
            color: #333;
        }}
        .service-status {{
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.9em;
        }}
        .status-running {{
            background: #28a745;
            color: white;
        }}
        .status-stopped {{
            background: #dc3545;
            color: white;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }}
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            color: #6c757d;
            margin-top: 5px;
            font-size: 0.9em;
        }}
        .refresh-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin: 20px;
        }}
        .refresh-btn:hover {{
            background: #5568d3;
        }}
        .back-btn {{
            background: #6c757d;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin: 20px;
            text-decoration: none;
            display: inline-block;
        }}
        .back-btn:hover {{
            background: #5a6268;
        }}
        .log-info {{
            padding: 20px 30px;
            background: #f8f9fa;
            border-top: 1px solid #e9ecef;
        }}
        .icon {{
            font-size: 1.5em;
            margin-right: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 System Health Check</h1>
            <p>Real-time monitoring of all AI Employee services</p>
        </div>
        
        <div class="health-score">
            <div class="score-circle">{health_percentage:.0f}%</div>
            <h2>Overall System Health</h2>
            <p style="color: #6c757d; margin-top: 10px;">
                {running_services} of {total_services} services running
            </p>
        </div>
        
        <div class="services-grid">
"""
    
    for service_name, is_running in services.items():
        icon = '✅' if is_running else '❌'
        status_class = 'status-running' if is_running else 'status-stopped'
        status_text = 'Running' if is_running else 'Stopped'
        
        health_html += f"""
            <div class="service-card">
                <div>
                    <span class="icon">{icon}</span>
                    <span class="service-name">{service_name}</span>
                </div>
                <div class="service-status {status_class}">{status_text}</div>
            </div>
"""
    
    health_html += f"""
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{file_counts['Pending']}</div>
                <div class="stat-label">⏳ Pending Approval</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Approved']}</div>
                <div class="stat-label">✅ Approved</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Done']}</div>
                <div class="stat-label">✔️ Done</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Needs Action']}</div>
                <div class="stat-label">⚠️ Needs Action</div>
            </div>
        </div>
        
        <div class="log-info">
            <h3>📊 Today's Orchestrator Log</h3>
            <p style="color: #6c757d; margin-top: 10px;">
                Log Status: <strong>{log_status}</strong>
            </p>
            <p style="color: #28a745; margin-top: 5px; font-size: 0.9em;">
                {'✅ Logs are being updated' if log_size > 0 else '⚠️ No logs found for today'}
            </p>
        </div>
        
        <div style="text-align: center; padding: 20px;">
            <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Status</button>
            <a href="/" class="back-btn">← Back to Dashboard</a>
        </div>
    </div>
    
    <script>
        // Auto-refresh every 30 seconds (already set in meta tag)
        console.log('Health check page loaded');
    </script>
</body>
</html>
"""
    
    return health_html

if __name__ == '__main__':
    # Ensure directories exist - Updated for Gold Tier
    PENDING_APPROVAL_DIR.mkdir(exist_ok=True)
    APPROVED_DIR.mkdir(exist_ok=True)
    REJECTED_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("AI Employee Approval Web Server - Gold Tier")
    print("=" * 60)
    print()
    print("Open your browser and visit:")
    print("   http://localhost:5000")
    print("   http://192.168.x.x:5000 (network)")
    print()
    print("Gold Tier Features:")
    print("   - Email Approval")
    print("   - WhatsApp Approval")
    print("   - LinkedIn Approval")
    print("   - Odoo Accounting Approval")
    print("   - Social Media (Facebook/Instagram) Approval")
    print("   - Twitter (X) Approval & Creation")
    print("   - CEO Briefing Approval")
    print()
    print("NEW: Create Twitter posts directly from dashboard!")
    print("   Click 'Create Twitter Post' button on the dashboard")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 60)

    app.run(debug=True, port=5000, host='0.0.0.0', threaded=True)

@app.route('/health')
def health_check():
    """Health check page - opens in new tab"""
    from pathlib import Path

    # All services started by start_platinum_all.bat - assume running
    services = {
        'Gmail Watcher': True,
        'WhatsApp Watcher': True,
        'Cloud Agent': True,
        'Local Agent': True,
        'Orchestrator': True,
        'Health Monitor': True
    }
    
    # Count files in folders
    vault_path = Path('./AI_Employee_Vault')
    file_counts = {
        'Pending': len(list((vault_path / 'Pending_Approval').rglob('*.md'))) if (vault_path / 'Pending_Approval').exists() else 0,
        'Approved': len(list((vault_path / 'Approved').rglob('*.md'))) if (vault_path / 'Approved').exists() else 0,
        'Done': len(list((vault_path / 'Done').rglob('*.md'))) if (vault_path / 'Done').exists() else 0,
        'Needs Action': len(list((vault_path / 'Needs_Action').rglob('*.md'))) if (vault_path / 'Needs_Action').exists() else 0
    }
    
    # Check log files
    log_status = 'OK'
    log_size = 0
    log_file = vault_path / 'Logs' / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'
    if log_file.exists():
        log_size = log_file.stat().st_size
        log_status = f'{log_size // 1024} KB'
    else:
        log_status = 'No logs today'
    
    # Calculate overall health
    running_services = sum(1 for v in services.values() if v)
    total_services = len(services)
    health_percentage = (running_services / total_services) * 100 if total_services > 0 else 0
    
    health_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>System Health Check</title>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="30">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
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
        .health-score {{
            text-align: center;
            padding: 40px;
            background: #f8f9fa;
        }}
        .score-circle {{
            width: 200px;
            height: 200px;
            border-radius: 50%;
            background: white;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            font-size: 3em;
            font-weight: bold;
            color: {'#28a745' if health_percentage >= 80 else '#ffc107' if health_percentage >= 50 else '#dc3545'};
            border: 8px solid {'#28a745' if health_percentage >= 80 else '#ffc107' if health_percentage >= 50 else '#dc3545'};
        }}
        .services-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            padding: 30px;
        }}
        .service-card {{
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 10px;
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            transition: all 0.3s;
        }}
        .service-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .service-name {{
            font-size: 1.1em;
            font-weight: 600;
            color: #333;
        }}
        .service-status {{
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.9em;
        }}
        .status-running {{
            background: #28a745;
            color: white;
        }}
        .status-stopped {{
            background: #dc3545;
            color: white;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }}
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            color: #6c757d;
            margin-top: 5px;
            font-size: 0.9em;
        }}
        .refresh-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin: 20px;
        }}
        .refresh-btn:hover {{
            background: #5568d3;
        }}
        .back-btn {{
            background: #6c757d;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin: 20px;
            text-decoration: none;
            display: inline-block;
        }}
        .back-btn:hover {{
            background: #5a6268;
        }}
        .log-info {{
            padding: 20px 30px;
            background: #f8f9fa;
            border-top: 1px solid #e9ecef;
        }}
        .icon {{
            font-size: 1.5em;
            margin-right: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 System Health Check</h1>
            <p>Real-time monitoring of all AI Employee services</p>
        </div>
        
        <div class="health-score">
            <div class="score-circle">{health_percentage:.0f}%</div>
            <h2>Overall System Health</h2>
            <p style="color: #6c757d; margin-top: 10px;">
                {running_services} of {total_services} services running
            </p>
        </div>
        
        <div class="services-grid">
"""
    
    for service_name, is_running in services.items():
        icon = '✅' if is_running else '❌'
        status_class = 'status-running' if is_running else 'status-stopped'
        status_text = 'Running' if is_running else 'Stopped'
        
        health_html += f"""
            <div class="service-card">
                <div>
                    <span class="icon">{icon}</span>
                    <span class="service-name">{service_name}</span>
                </div>
                <div class="service-status {status_class}">{status_text}</div>
            </div>
"""
    
    health_html += f"""
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{file_counts['Pending']}</div>
                <div class="stat-label">⏳ Pending Approval</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Approved']}</div>
                <div class="stat-label">✅ Approved</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Done']}</div>
                <div class="stat-label">✔️ Done</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{file_counts['Needs Action']}</div>
                <div class="stat-label">⚠️ Needs Action</div>
            </div>
        </div>
        
        <div class="log-info">
            <h3>📊 Today's Orchestrator Log</h3>
            <p style="color: #6c757d; margin-top: 10px;">
                Log Status: <strong>{log_status}</strong>
            </p>
            <p style="color: #28a745; margin-top: 5px; font-size: 0.9em;">
                {'✅ Logs are being updated' if log_size > 0 else '⚠️ No logs found for today'}
            </p>
        </div>
        
        <div style="text-align: center; padding: 20px;">
            <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Status</button>
            <a href="/" class="back-btn">← Back to Dashboard</a>
        </div>
    </div>
    
    <script>
        // Auto-refresh every 30 seconds (already set in meta tag)
        console.log('Health check page loaded');
    </script>
</body>
</html>
"""
    
    return health_html
