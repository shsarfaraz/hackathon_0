#!/usr/bin/env python3
"""
Facebook/Instagram Manual Poster
Creates ready-to-post content for Facebook and Instagram
"""

from pathlib import Path
from datetime import datetime
import webbrowser
import urllib.parse


def check_pending_posts():
    """Check for approved Facebook/Instagram posts"""
    pending_dir = Path("./AI_Employee_Vault/Pending_Approval")

    if not pending_dir.exists():
        print("No pending directory found")
        return []

    posts = []

    for file in pending_dir.glob("*.md"):
        content = file.read_text(encoding='utf-8')

        # Check if it's a Facebook/Instagram post
        is_social = any([
            'facebook' in content.lower(),
            'instagram' in content.lower(),
            'type: social' in content.lower(),
            'platform: facebook' in content.lower(),
            'platform: instagram' in content.lower()
        ])
        
        is_approved = 'status: approved' in content.lower()
        
        if is_social and is_approved:
            posts.append({
                'file': file,
                'content': content
            })

    return posts


def extract_post_content(content: str):
    """Extract post content from markdown"""
    message = ""
    platforms = []
    
    # Extract platforms
    if 'platform:' in content.lower():
        if 'facebook' in content.lower():
            platforms.append('facebook')
        if 'instagram' in content.lower():
            platforms.append('instagram')
    else:
        platforms = ['facebook', 'instagram']  # Default to both
    
    # Extract message
    sections = ['## Post Content', '## Message', '## Facebook Content', '## Instagram Content']
    for section in sections:
        if section in content:
            idx = content.find(section) + len(section)
            next_section = content.find('##', idx)
            if next_section == -1:
                next_section = len(content)
            message = content[idx:next_section].strip()
            break
    
    # Remove markdown formatting
    message = message.replace('**', '').replace('#', '').strip()
    
    return message, platforms


def post_to_facebook(message: str, link: str = None):
    """Open Facebook compose page with pre-filled post"""
    # Facebook doesn't have a direct pre-fill URL, so we open the homepage
    # User can paste the content
    print(f"\nOpening Facebook...")
    print(f"Message: {message[:100]}...")
    print("\nInstructions:")
    print("1. Click 'What's on your mind?'")
    print("2. Paste your message")
    if link:
        print(f"3. Add link: {link}")
    print("4. Click 'Post'")
    print()
    
    webbrowser.open("https://www.facebook.com/")


def post_to_instagram(message: str, link: str = None):
    """Open Instagram compose page"""
    # Instagram doesn't support pre-fill via URL
    print(f"\nOpening Instagram...")
    print(f"Message: {message[:100]}...")
    print("\nInstructions:")
    print("1. Click '+' (Create) button")
    print("2. Select photo/video or create post")
    print("3. Paste your caption:")
    print(f"   {message}")
    if link:
        print(f"4. Add link in bio: {link}")
    print("5. Click 'Share'")
    print()
    
    webbrowser.open("https://www.instagram.com/")


def main():
    import sys
    
    print("=" * 60)
    print("FACEBOOK/INSTAGRAM MANUAL POSTER")
    print("=" * 60)
    print()

    # Check for auto-approve flag
    auto_approve = "--yes" in sys.argv or "-y" in sys.argv

    posts = check_pending_posts()

    if not posts:
        print("No approved Facebook/Instagram posts found")
        print()
        print("To create a post:")
        print("  1. Create .md file in AI_Employee_Vault/Pending_Approval/")
        print("  2. Add 'type: social' or 'platform: facebook/instagram'")
        print("  3. Add 'status: approved' in frontmatter")
        print("  4. Add post content under '## Post Content'")
        return

    print(f"Found {len(posts)} approved posts")
    print()

    for i, post in enumerate(posts, 1):
        print(f"[{i}] {post['file'].name}")
        message, platforms = extract_post_content(post['content'])

        # Display preview
        display_message = message.encode('ascii', errors='ignore').decode('ascii')
        print(f"    Message: {display_message[:100]}...")
        print(f"    Platforms: {', '.join(platforms)}")
        print(f"    Length: {len(message)} characters")
        print()

        if auto_approve:
            choice = 'y'
        else:
            choice = input("Open social media to post? (y/n): ").strip().lower()
        
        if choice == 'y':
            if 'facebook' in platforms:
                post_to_facebook(message)
            
            if 'instagram' in platforms:
                post_to_instagram(message)

            # Move to Done
            done_dir = Path("./AI_Employee_Vault/Done")
            done_dir.mkdir(exist_ok=True)

            post['file'].rename(done_dir / f"POSTED_{post['file'].name}")
            print(f"    [OK] Moved to Done")
            print()
        else:
            print(f"    Skipped")
            print()

    print("=" * 60)
    print("Done!")
    print("=" * 60)


if __name__ == "__main__":
    main()
