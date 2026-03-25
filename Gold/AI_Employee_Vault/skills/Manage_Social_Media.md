# Manage_Social_Media Skill

## Purpose
Manage social media posting and analytics across Facebook, Instagram, and Twitter (X).

## Gold Tier Feature
This skill integrates with Facebook/Instagram Graph API and Twitter API v2 for comprehensive social media management.

## Capabilities

### 1. Post to Social Media
```python
# Request format
{
    "action": "post",
    "message": "Exciting news about our AI services!",
    "platforms": ["facebook", "instagram", "twitter"],
    "link": "https://example.com",
    "photo_url": "https://example.com/image.jpg"
}

# Response
{
    "status": "success",
    "facebook": {"post_id": "123_456", "status": "success"},
    "instagram": {"post_id": "789", "status": "success"},
    "twitter": {"tweet_id": "1234567890", "status": "success"},
    "summary": {
        "successful": 3,
        "failed": 0
    }
}
```

### 2. Post Thread (Twitter)
```python
# Request format
{
    "action": "post_thread",
    "platform": "twitter",
    "tweets": [
        "Thread tweet 1...",
        "Thread tweet 2...",
        "Thread tweet 3..."
    ]
}

# Response
{
    "status": "success",
    "thread_count": 3,
    "tweets": [...]
}
```

### 3. Get Social Media Insights
```python
# Request format
{
    "action": "get_insights",
    "platforms": ["facebook", "instagram"],
    "days": 7
}

# Response
{
    "facebook": {
        "status": "success",
        "insights": {
            "page_impressions": {"summary": 5000},
            "page_engaged_users": {"summary": 1200}
        }
    },
    "instagram": {
        "status": "success",
        "insights": {
            "impressions": {"summary": 3000},
            "reach": {"summary": 2500}
        }
    }
}
```

### 4. Get Twitter Summary
```python
# Request format
{
    "action": "get_twitter_summary",
    "username": "your_handle"
}

# Response
{
    "metrics": {
        "followers_count": 1500,
        "following_count": 500,
        "tweet_count": 320
    },
    "recent_tweets": [...]
}
```

## Configuration

### Facebook/Instagram Configuration

Create `social_media_config.json`:

```json
{
    "facebook_app_id": "YOUR_APP_ID",
    "facebook_app_secret": "YOUR_APP_SECRET",
    "facebook_page_access_token": "YOUR_PAGE_ACCESS_TOKEN",
    "instagram_business_account_id": "YOUR_IG_ACCOUNT_ID",
    "timeout": 30
}
```

### Twitter Configuration

Create `twitter_config.json`:

```json
{
    "api_key": "YOUR_API_KEY",
    "api_secret": "YOUR_API_SECRET",
    "bearer_token": "YOUR_BEARER_TOKEN",
    "access_token": "YOUR_ACCESS_TOKEN",
    "access_token_secret": "YOUR_ACCESS_TOKEN_SECRET",
    "timeout": 30
}
```

## Usage in Orchestrator

```python
from mcp_servers.social_media_mcp import SocialMediaMCPServer
from mcp_servers.twitter_mcp import TwitterMCPServer

# Facebook/Instagram
social = SocialMediaMCPServer()
await social.initialize()

post_request = SocialPostRequest(
    message="Check out our new AI features!",
    platforms=["facebook", "instagram"],
    photo_url="https://example.com/image.jpg"
)
result = await social.post_to_social(post_request)

# Twitter
twitter = TwitterMCPServer()
await twitter.initialize()

tweet_request = TwitterPostRequest(
    text="Exciting AI news! #AI #Tech"
)
result = await twitter.post_tweet(tweet_request)
```

## Content Guidelines

### Auto-Post Approved Content
- Business updates
- Product announcements
- Educational content
- Industry news sharing

### Requires Approval
- Promotional offers > 20% discount
- Controversial topics
- Political content
- Customer testimonials (privacy)

## Posting Schedule

| Platform | Frequency | Best Time |
|----------|-----------|-----------|
| Facebook | 1-2/day | 9 AM, 6 PM |
| Instagram | 1/day | 11 AM |
| Twitter | 3-5/day | 8 AM, 12 PM, 6 PM |
| LinkedIn | 1/day | 8 AM |

## Approval Requirements

| Action | Auto-Approve | Requires Approval |
|--------|-------------|-------------------|
| Standard business post | ✅ | |
| Promotional post | | ✅ |
| Reply to comments | | ✅ |
| Paid promotion | | ✅ |

## Related Files

- `mcp_servers/social_media_mcp.py` - Facebook/Instagram MCP Server
- `mcp_servers/twitter_mcp.py` - Twitter MCP Server
- `facebook_instagram_manual_poster.py` - Manual posting tool for Facebook/Instagram
- `twitter_manual_poster.py` - Manual posting tool for Twitter
- `skills/Manage_Social_Media.md` - This file
- `AI_Employee_Vault/Pending_Approval/` - Pending posts folder

## Manual Posting (FREE - No API Keys Required)

### Facebook/Instagram Manual Poster

```bash
# Interactive mode
py facebook_instagram_manual_poster.py

# Auto-approve mode (opens browser directly)
py facebook_instagram_manual_poster.py --yes
```

### Twitter Manual Poster

```bash
# Interactive mode
py twitter_manual_poster.py

# Auto-approve mode
py twitter_manual_poster.py --yes
```

## Web Dashboard Integration

### Create Posts from Dashboard

1. Open http://localhost:5000
2. Click "📱 Create Facebook/Instagram Post" or "🐦 Create Twitter Post"
3. Fill in the form:
   - Content/Message
   - Platforms (Facebook, Instagram, or both)
   - Hashtags (optional)
   - Link (optional)
   - Priority
4. Click "Create Post"
5. Review in Pending Approval
6. Click "Approve" to open social media and post

### Manual Poster Workflow

```
┌─────────────────┐
│ AI Generates   │
│ Social Post    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Pending_Approval│
│ Folder          │
└────────┬────────┘
         │
    ┌────┴────┐
    │  Human  │
    │ Review  │
    └────┬────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────┐
│Approve  │ │ Reject   │
└───┬─────┘ └──────────┘
    │
    ▼
┌─────────────────┐
│ Browser Opens   │
│ Facebook/       │
│ Instagram       │
└─────────────────┘
```
- `mcp_servers/twitter_mcp.py` - Twitter MCP Server
- `skills/Manage_Social_Media.md` - This file
- `AI_Employee_Vault/LinkedIn_Posts/` - Scheduled posts folder
