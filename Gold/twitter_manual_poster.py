#!/usr/bin/env python3
"""
Twitter Manual Poster
Creates ready-to-post tweets from approved posts
"""

from pathlib import Path
from datetime import datetime
import webbrowser


def check_pending_tweets():
    """Check for approved Twitter posts"""
    pending_dir = Path("./AI_Employee_Vault/Pending_Approval")
    
    if not pending_dir.exists():
        print("No pending directory found")
        return []
    
    posts = []
    
    for file in pending_dir.glob("*.md"):
        content = file.read_text(encoding='utf-8')
        
        # Check if it's a Twitter post
        if 'twitter' in content.lower() or 'tweet' in content.lower():
            if 'status: approved' in content.lower():
                posts.append({
                    'file': file,
                    'content': content
                })
    
    return posts


def extract_tweet(content: str):
    """Extract tweet text from markdown"""
    tweet = ""
    
    if '## Post Content' in content:
        idx = content.find('## Post Content') + len('## Post Content')
        tweet = content[idx:idx+280].strip()
    elif '## Message' in content:
        idx = content.find('## Message') + len('## Message')
        tweet = content[idx:idx+280].strip()
    elif '## Tweet' in content:
        idx = content.find('## Tweet') + len('## Tweet')
        tweet = content[idx:idx+280].strip()
    
    # Remove markdown
    tweet = tweet.replace('**', '').replace('#', '')
    
    # Ensure under 280 chars
    if len(tweet) > 280:
        tweet = tweet[:277] + "..."
    
    return tweet


def post_to_twitter(tweet: str):
    """Open Twitter compose page with pre-filled tweet"""
    import urllib.parse

    encoded = urllib.parse.quote(tweet)
    url = f"https://twitter.com/intent/tweet?text={encoded}"

    print(f"Opening Twitter compose...")
    # Remove emojis for console display
    display_tweet = tweet.encode('ascii', errors='ignore').decode('ascii')
    print(f"Tweet: {display_tweet[:100]}...")
    print()

    webbrowser.open(url)


def main():
    import sys
    
    print("=" * 60)
    print("TWITTER MANUAL POSTER")
    print("=" * 60)
    print()

    # Check for auto-approve flag
    auto_approve = "--yes" in sys.argv or "-y" in sys.argv

    posts = check_pending_tweets()

    if not posts:
        print("No approved Twitter posts found")
        print()
        print("To create a post:")
        print("  1. Create .md file in AI_Employee_Vault/Pending_Approval/")
        print("  2. Add 'type: twitter_post' in frontmatter")
        print("  3. Add 'status: approved' in frontmatter")
        print("  4. Add tweet content under '## Post Content'")
        return

    print(f"Found {len(posts)} approved posts")
    print()

    for i, post in enumerate(posts, 1):
        print(f"[{i}] {post['file'].name}")
        tweet = extract_tweet(post['content'])

        # Remove emojis for console display (Windows encoding issue)
        display_tweet = tweet.encode('ascii', errors='ignore').decode('ascii')
        print(f"    Tweet: {display_tweet[:100]}...")
        print(f"    Length: {len(tweet)}/280")
        print()

        if auto_approve:
            choice = 'y'
        else:
            choice = input("Post this tweet? (y/n): ").strip().lower()
        
        if choice == 'y':
            post_to_twitter(tweet)

            # Move to Done
            done_dir = Path("./AI_Employee_Vault/Done")
            done_dir.mkdir(exist_ok=True)

            post['file'].rename(done_dir / f"TWEETED_{post['file'].name}")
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
