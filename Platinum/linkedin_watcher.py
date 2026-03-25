"""
LinkedIn Watcher/Poster for AI Employee
Monitors LinkedIn for opportunities and posts business updates
"""

import time
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher
from playwright.sync_api import sync_playwright
import json


class LinkedInWatcher(BaseWatcher):
    """
    Watches LinkedIn for new opportunities and can post business updates
    """
    
    def __init__(self, vault_path: str, session_path: str, check_interval: int = 300):  # Check every 5 minutes
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.keywords = ['opportunity', 'job', 'hiring', 'looking for', 'freelance', 'contract', 'business', 'partnership']
        
        # Create session directory if it doesn't exist
        self.session_path.mkdir(parents=True, exist_ok=True)

    def check_for_updates(self) -> list:
        """
        Check LinkedIn for new opportunities/posts matching keywords
        """
        opportunities = []
        
        try:
            with sync_playwright() as p:
                # Launch persistent context to maintain login
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=True,
                    viewport={'width': 1280, 'height': 800}
                )
                
                # Navigate to LinkedIn feed
                page = browser.new_page()
                page.goto('https://www.linkedin.com/feed/')
                
                # Wait for feed to load
                try:
                    page.wait_for_selector('article', timeout=10000)
                except:
                    print("Please log in to LinkedIn manually in the browser window that opened")
                    page.wait_for_timeout(30000)  # Wait 30 seconds for manual login
                    page.reload()
                    page.wait_for_selector('article', timeout=10000)
                
                # Look for posts containing keywords
                articles = page.query_selector_all('article')
                
                for article in articles[:10]:  # Check first 10 articles
                    article_text = article.inner_text().lower()
                    
                    if any(keyword in article_text for keyword in self.keywords):
                        # Extract relevant information
                        title_elem = article.query_selector('h3, .feed-shared-actor__name')
                        title = title_elem.inner_text() if title_elem else "Unknown"
                        
                        opportunities.append({
                            'title': title,
                            'preview': article_text[:200],
                            'timestamp': datetime.now().isoformat(),
                            'matched_keywords': [kw for kw in self.keywords if kw in article_text]
                        })
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f"Error checking LinkedIn: {str(e)}")
        
        self.logger.info(f"Found {len(opportunities)} LinkedIn opportunities with keywords")
        return opportunities

    def create_action_file(self, opportunity_data) -> Path:
        """
        Create an action file for a LinkedIn opportunity in the Needs_Action folder
        """
        content = f"""---
type: linkedin_opportunity
title: {opportunity_data['title']}
received: {opportunity_data['timestamp']}
priority: medium
status: pending
matched_keywords: {', '.join(opportunity_data['matched_keywords'])}
---

# New LinkedIn Opportunity

## Source
{opportunity_data['title']}

## Preview Content
{opportunity_data['preview']}

## Timestamp
{opportunity_data['timestamp']}

## Suggested Actions
- [ ] Review opportunity details
- [ ] Assess relevance to business goals
- [ ] Check Company Handbook for response guidelines
- [ ] Decide whether to engage or ignore
- [ ] Document decision in follow-up note

## Classification
- [ ] Business opportunity - potential client/project
- [ ] Networking opportunity - connect with poster
- [ ] Industry insight - valuable information
- [ ] Irrelevant - can be ignored
"""

        # Create filename based on title and timestamp
        title_clean = "".join(c for c in opportunity_data['title'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if len(title_clean) > 30:
            title_clean = title_clean[:30]
        
        filepath = self.needs_action / f'LINKEDIN_{title_clean.replace(" ", "_")}_{int(datetime.now().timestamp())}.md'
        filepath.write_text(content)
        
        self.logger.info(f"Created action file for LinkedIn opportunity: {filepath.name}")
        return filepath


class LinkedInPoster(BaseWatcher):
    """
    Posts business updates to LinkedIn
    """
    
    def __init__(self, vault_path: str, session_path: str, check_interval: int = 60):
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)

    def check_for_updates(self) -> list:
        """
        Check for posts that need to be published to LinkedIn
        Looks for files in a special LinkedIn_Posts folder
        """
        posts_to_publish = []
        
        # Create LinkedIn_Posts directory if it doesn't exist
        linkedin_posts_dir = self.vault_path / 'LinkedIn_Posts'
        linkedin_posts_dir.mkdir(exist_ok=True)
        
        # Look for draft posts that need publishing
        for draft_file in linkedin_posts_dir.glob('*.md'):
            with open(draft_file, 'r') as f:
                content = f.read()
                
            # Check if this is a draft ready for publishing
            if 'status: ready_to_post' in content.lower():
                posts_to_publish.append({
                    'file_path': draft_file,
                    'content': content,
                    'timestamp': datetime.now().isoformat()
                })
        
        self.logger.info(f"Found {len(posts_to_publish)} LinkedIn posts ready to publish")
        return posts_to_publish

    def create_action_file(self, post_data) -> Path:
        """
        Handle the posting of LinkedIn content
        """
        # Move the draft to a pending approval folder for human review
        pending_approval_dir = self.vault_path / 'Pending_Approval'
        pending_approval_dir.mkdir(exist_ok=True)
        
        # Create approval file
        approval_filename = f'LINKEDIN_POST_APPROVAL_{int(datetime.now().timestamp())}.md'
        approval_filepath = pending_approval_dir / approval_filename
        
        content = f"""---
type: linkedin_post_approval
original_file: {post_data['file_path'].name}
created: {post_data['timestamp']}
status: pending_approval
---

# LinkedIn Post Approval Request

## Post Content
{post_data['content']}

## Action Required
- [ ] Review post content for brand alignment
- [ ] Verify all information is accurate
- [ ] Approve for LinkedIn publication by moving to Approved folder
- [ ] Or reject by moving to Rejected folder

## To Approve
Move this file to the `/Approved` folder to publish to LinkedIn.

## To Reject
Move this file to the `/Rejected` folder to discard the post.
"""
        
        approval_filepath.write_text(content)
        
        self.logger.info(f"Created LinkedIn post approval request: {approval_filepath.name}")
        return approval_filepath


def main():
    """
    Main function to run the LinkedIn watcher
    """
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python linkedin_watcher.py <vault_path> <session_path>")
        print("Example: python linkedin_watcher.py ./AI_Employee_Vault ./linkedin_session")
        print("Or: python linkedin_watcher.py ./AI_Employee_Vault ./linkedin_session --poster")
        return

    vault_path = sys.argv[1]
    session_path = sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "watcher"

    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return

    try:
        if mode == "--poster":
            poster = LinkedInPoster(vault_path, session_path)
            poster.run()
        else:
            watcher = LinkedInWatcher(vault_path, session_path)
            watcher.run()
    except Exception as e:
        print(f"Error initializing LinkedIn watcher: {str(e)}")


if __name__ == "__main__":
    main()