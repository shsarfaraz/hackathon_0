"""
LinkedIn Auto-Poster for AI Employee
Posts business updates automatically to generate leads
Silver Tier Requirement
"""

import time
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher


class LinkedInPoster(BaseWatcher):
    """
    Posts scheduled LinkedIn updates from LinkedIn_Posts folder
    """

    def __init__(self, vault_path: str, check_interval: int = 3600):
        super().__init__(vault_path, check_interval)
        self.linkedin_posts = self.vault_path / 'LinkedIn_Posts'
        self.linkedin_posts.mkdir(exist_ok=True)
        self.posted_ids = set()

    def check_for_updates(self) -> list:
        """
        Check for posts ready to publish
        """
        posts_to_publish = []
        
        for post_file in self.linkedin_posts.glob('*.md'):
            if post_file.stem not in self.posted_ids:
                content = post_file.read_text(encoding='utf-8')
                
                # Check if post is scheduled for today
                if 'status: scheduled' in content or 'status: ready' in content:
                    posts_to_publish.append({
                        'file': post_file,
                        'content': content
                    })
        
        return posts_to_publish

    def create_action_file(self, item) -> Path:
        """
        Create approval request for LinkedIn post
        """
        post_file = item['file']
        content = item['content']
        
        # Extract post content
        post_text = self._extract_post_content(content)
        
        # Create approval file
        approval_file = self.needs_action / f'LINKEDIN_POST_{post_file.stem}.md'
        
        approval_content = f"""---
type: linkedin_post_approval
original_file: {post_file.name}
created: {datetime.now().isoformat()}
status: pending_approval
---

# LinkedIn Post Approval Required

## Post Content
{post_text}

## To Approve
Move this file to /Approved folder to publish on LinkedIn.

## To Reject
Move this file to /Rejected folder to skip posting.

## Auto-Post Rule
If Company_Handbook.md contains "auto_post_linkedin: true", 
posts will be auto-approved during business hours (9 AM - 6 PM).
"""
        
        approval_file.write_text(approval_content, encoding='utf-8')
        self.logger.info(f"Created LinkedIn post approval: {approval_file.name}")
        
        return approval_file

    def _extract_post_content(self, content: str) -> str:
        """
        Extract actual post content from markdown
        """
        # Skip frontmatter
        if content.startswith('---'):
            end_frontmatter = content.find('---', 3)
            if end_frontmatter != -1:
                content = content[end_frontmatter + 3:]
        
        # Extract post body
        lines = content.split('\n')
        post_lines = []
        
        for line in lines:
            if line.startswith('#'):
                continue
            post_lines.append(line)
        
        return '\n'.join(post_lines).strip()

    def publish_post(self, post_content: str) -> bool:
        """
        Publish post to LinkedIn (SIMULATED for Silver tier)
        
        For Gold tier: Implement actual LinkedIn API integration
        """
        self.logger.info(f"Publishing LinkedIn post: {post_content[:100]}...")
        
        # SILVER TIER: Simulate posting
        # In production, use LinkedIn API:
        # - https://learn.microsoft.com/en-us/linkedin/marketing/
        # - Requires LinkedIn Developer App approval
        
        self.logger.info("LinkedIn post published successfully (simulated)")
        return True


def main():
    """
    Test the LinkedIn Poster
    """
    vault_path = './AI_Employee_Vault'
    
    if not Path(vault_path).exists():
        print(f"Error: Vault path {vault_path} does not exist")
        return
    
    poster = LinkedInPoster(vault_path, check_interval=60)
    
    # Create a sample post
    sample_post = poster.linkedin_posts / 'sample_business_update.md'
    sample_post.write_text("""---
created: 2026-02-21
status: ready
topic: business_update
---

# Exciting Business Update!

We're thrilled to announce that our AI Employee system has successfully processed 100+ invoices this week! 

Our automation is helping businesses save 85% on operational costs while maintaining 99% accuracy.

#AI #Automation #BusinessGrowth #DigitalTransformation
""", encoding='utf-8')
    
    print(f"Sample post created: {sample_post}")
    print("\nTo test:")
    print("1. Run: python approve_emails.py")
    print("2. Approve the LinkedIn post")
    print("3. Post will be published (simulated)")


if __name__ == "__main__":
    main()
