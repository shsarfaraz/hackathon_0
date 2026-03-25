"""
LinkedIn Watcher for AI Employee - Improved Version
Better detection and session handling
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

    def __init__(self, vault_path: str, session_path: str, check_interval: int = 300):
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.keywords = ['opportunity', 'job', 'hiring', 'looking for', 'freelance', 'contract', 'business', 'partnership']
        self.session_path.mkdir(parents=True, exist_ok=True)

    def check_for_updates(self) -> list:
        """Check LinkedIn for new opportunities"""
        opportunities = []

        try:
            with sync_playwright() as p:
                # Launch with VISIBLE browser for better LinkedIn compatibility
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,  # Visible browser
                    viewport={'width': 1280, 'height': 800},
                    args=['--no-sandbox', '--disable-setuid-sandbox']
                )

                page = browser.new_page()
                self.logger.info("Navigating to LinkedIn...")
                page.goto('https://www.linkedin.com/feed/', timeout=30000)
                
                # Wait for page to fully load
                page.wait_for_load_state('networkidle', timeout=30000)
                self.logger.info("Page loaded, waiting for content...")
                
                # Wait for feed with retries
                for attempt in range(3):
                    try:
                        # Try different LinkedIn selectors
                        for selector in ['div.feed-shared-update-v2', 'article', 'div.scaffold-update-card']:
                            try:
                                page.wait_for_selector(selector, timeout=5000)
                                self.logger.info(f"Feed found with: {selector}")
                                break
                            except:
                                continue
                        break
                    except:
                        self.logger.info(f"Attempt {attempt+1}: Waiting for content...")
                        page.wait_for_timeout(10000)
                
                # Extra wait for dynamic content
                page.wait_for_timeout(5000)
                
                # Find posts
                articles = []
                for selector in ['div.feed-shared-update-v2', 'article', 'div.scaffold-update-card']:
                    try:
                        articles = page.query_selector_all(selector)
                        if articles:
                            self.logger.info(f"Found {len(articles)} posts")
                            break
                    except:
                        continue
                
                # Check for keywords
                for article in articles[:15]:
                    try:
                        text = article.inner_text().lower()
                        if any(kw in text for kw in self.keywords):
                            title_elem = article.query_selector('h3, .feed-shared-actor__name')
                            title = title_elem.inner_text() if title_elem else "LinkedIn Post"
                            
                            opportunities.append({
                                'title': title,
                                'preview': text[:200],
                                'timestamp': datetime.now().isoformat(),
                                'matched_keywords': [kw for kw in self.keywords if kw in text]
                            })
                            self.logger.info(f"MATCH: {title[:50]}...")
                    except Exception as e:
                        self.logger.debug(f"Article error: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f"LinkedIn error: {e}")
            import traceback
            self.logger.error(traceback.format_exc())

        self.logger.info(f"Found {len(opportunities)} opportunities")
        return opportunities

    def create_action_file(self, opportunity_data) -> Path:
        """Create action file for LinkedIn opportunity"""
        content = f"""---
type: linkedin_opportunity
title: {opportunity_data['title']}
received: {opportunity_data['timestamp']}
priority: medium
status: pending
matched_keywords: {', '.join(opportunity_data['matched_keywords'])}
---

# LinkedIn Opportunity

## Source
{opportunity_data['title']}

## Preview
{opportunity_data['preview']}

## Actions
- [ ] Review opportunity
- [ ] Take action
"""
        
        title_clean = "".join(c for c in opportunity_data['title'] if c.isalnum() or c in ' -_').rstrip()[:30]
        filepath = self.needs_action / f'LINKEDIN_{title_clean}_{int(datetime.now().timestamp())}.md'
        filepath.write_text(content)
        
        self.logger.info(f"Created: {filepath.name}")
        return filepath


def main():
    """Run LinkedIn watcher"""
    import sys
    if len(sys.argv) != 3:
        print("Usage: python linkedin_watcher.py <vault_path> <session_path>")
        return
    
    watcher = LinkedInWatcher(sys.argv[1], sys.argv[2])
    watcher.run()


if __name__ == "__main__":
    main()
