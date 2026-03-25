#!/usr/bin/env python3
"""
Social Media Auto-Poster for Gold Tier
Posts to Facebook, Instagram, and Twitter automatically
"""

import json
from pathlib import Path
from datetime import datetime
import requests
import random


class SocialMediaPoster:
    def __init__(self, vault_path: str = "./AI_Employee_Vault"):
        self.vault_path = Path(vault_path)
        self.pending_dir = self.vault_path / "Pending_Approval"
        self.approved_dir = self.vault_path / "Approved"
        self.logs_dir = self.vault_path / "Logs"
        
        # Config
        self.config_file = Path("social_media_config.json")
        self.config = self._load_config()
        
        # Setup logging
        self.logs_dir.mkdir(exist_ok=True)
        self.logger = self._setup_logger()
        
    def _load_config(self):
        """Load social media config"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _setup_logger(self):
        """Setup logging"""
        import logging
        log_file = self.logs_dir / f"social_media_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def check_pending_posts(self):
        """Check for approved social media posts"""
        posts = []
        
        if not self.pending_dir.exists():
            return posts
        
        for file in self.pending_dir.glob("*.md"):
            content = file.read_text(encoding='utf-8')
            
            # Check if it's a social media post
            if 'type: social_media_post' in content.lower() or 'type: linkedin_post' in content.lower():
                if 'status: approved' in content.lower():
                    posts.append({
                        'file': file,
                        'content': content
                    })
        
        self.logger.info(f"Found {len(posts)} approved posts")
        return posts
    
    def extract_post_data(self, content: str):
        """Extract post data from markdown"""
        post_data = {
            'message': '',
            'platforms': [],
            'link': None,
            'photo_url': None
        }
        
        # Extract message
        if '## Post Content' in content:
            idx = content.find('## Post Content') + len('## Post Content')
            post_data['message'] = content[idx:idx+1000].strip()
        elif '## Message' in content:
            idx = content.find('## Message') + len('## Message')
            post_data['message'] = content[idx:idx+1000].strip()
        
        # Extract platforms
        if 'facebook' in content.lower():
            post_data['platforms'].append('facebook')
        if 'instagram' in content.lower():
            post_data['platforms'].append('instagram')
        if 'twitter' in content.lower() or 'tweet' in content.lower():
            post_data['platforms'].append('twitter')
        if 'linkedin' in content.lower():
            post_data['platforms'].append('linkedin')
        
        # Extract link
        if 'http' in content:
            import re
            links = re.findall(r'https?://\S+', content)
            if links:
                post_data['link'] = links[0]
        
        return post_data
    
    def post_to_facebook(self, message: str, link: str = None):
        """Post to Facebook"""
        self.logger.info(f"Posting to Facebook: {message[:50]}...")
        
        # Check if we have API keys
        if self.config.get('facebook_page_access_token') == 'YOUR_PAGE_ACCESS_TOKEN':
            self.logger.info("Facebook API not configured - Manual post required")
            return {
                'status': 'manual_required',
                'platform': 'facebook',
                'message': message,
                'link': link
            }
        
        # Actual Facebook API call would go here
        # For now, return manual required
        return {
            'status': 'manual_required',
            'platform': 'facebook',
            'message': message,
            'link': link
        }
    
    def post_to_twitter(self, message: str):
        """Post to Twitter"""
        self.logger.info(f"Posting to Twitter: {message[:50]}...")
        
        # Check if we have API keys
        twitter_config = Path("twitter_config.json")
        if twitter_config.exists():
            with open(twitter_config, 'r') as f:
                config = json.load(f)
                if config.get('bearer_token') == 'YOUR_BEARER_TOKEN':
                    self.logger.info("Twitter API not configured - Manual post required")
                    return {
                        'status': 'manual_required',
                        'platform': 'twitter',
                        'message': message
                    }
        
        return {
            'status': 'manual_required',
            'platform': 'twitter',
            'message': message
        }
    
    def post_to_linkedin(self, message: str):
        """Post to LinkedIn"""
        self.logger.info(f"Posting to LinkedIn: {message[:50]}...")
        
        # LinkedIn requires API setup
        self.logger.info("LinkedIn API not configured - Manual post required")
        return {
            'status': 'manual_required',
            'platform': 'linkedin',
            'message': message
        }
    
    def process_post(self, post: dict):
        """Process a single post"""
        file = post['file']
        content = post['content']
        
        self.logger.info(f"Processing: {file.name}")
        
        # Extract post data
        post_data = self.extract_post_data(content)
        
        self.logger.info(f"Message: {post_data['message'][:100]}...")
        self.logger.info(f"Platforms: {post_data['platforms']}")
        
        results = {}
        
        # Post to each platform
        for platform in post_data['platforms']:
            if platform == 'facebook':
                results['facebook'] = self.post_to_facebook(
                    post_data['message'],
                    post_data.get('link')
                )
            elif platform == 'twitter':
                results['twitter'] = self.post_to_twitter(post_data['message'])
            elif platform == 'linkedin':
                results['linkedin'] = self.post_to_linkedin(post_data['message'])
        
        # Move file to Done
        done_dir = self.vault_path / "Done"
        done_dir.mkdir(exist_ok=True)
        
        # Add results to file
        results_content = content + "\n\n## Auto-Post Results\n"
        for platform, result in results.items():
            results_content += f"- **{platform}:** {result['status']}\n"
            if result['status'] == 'manual_required':
                results_content += f"  - Message: {result['message'][:100]}...\n"
        
        done_file = done_dir / f"SOCIAL_{file.stem}.md"
        done_file.write_text(results_content, encoding='utf-8')
        
        # Delete original
        file.unlink()
        
        self.logger.info(f"Post processed: {file.name} → {done_file.name}")
        
        return results
    
    def run(self):
        """Main loop"""
        self.logger.info("Starting Social Media Auto-Poster")
        
        posts = self.check_pending_posts()
        
        if not posts:
            self.logger.info("No pending posts")
            return
        
        for post in posts:
            try:
                results = self.process_post(post)
                
                # Print summary
                print(f"\n{'='*60}")
                print(f"POST PROCESSED: {post['file'].name}")
                print(f"{'='*60}")
                
                for platform, result in results.items():
                    status_icon = "⚠️" if result['status'] == 'manual_required' else "✅"
                    print(f"{status_icon} {platform}: {result['status']}")
                    
                    if result['status'] == 'manual_required':
                        print(f"   Please post manually:")
                        print(f"   Message: {result['message'][:100]}...")
                        if platform == 'facebook':
                            print(f"   URL: https://facebook.com")
                        elif platform == 'twitter':
                            print(f"   URL: https://twitter.com")
                        elif platform == 'linkedin':
                            print(f"   URL: https://linkedin.com")
                
                print(f"{'='*60}\n")
                
            except Exception as e:
                self.logger.error(f"Error processing post: {str(e)}")


def main():
    """Main entry point"""
    poster = SocialMediaPoster()
    poster.run()


if __name__ == "__main__":
    main()
