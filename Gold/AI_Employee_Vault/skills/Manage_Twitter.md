# Manage_Twitter Skill

## Purpose
Handle Twitter (X) posting and analytics for the AI Employee system.

## Gold Tier Feature
This skill provides Twitter integration via two methods:
1. **Twitter API** (requires paid credits)
2. **Manual Poster** (FREE - recommended for hackathon)

## Capabilities

### 1. Post Tweet (API Method)
```python
# Request format
{
    "action": "post_tweet",
    "text": "Exciting news about our AI services! #AI #Tech",
    "reply_to": "1234567890",  # optional
    "quote_tweet_id": "0987654321"  # optional
}

# Response
{
    "status": "success",
    "platform": "twitter",
    "tweet_id": "1234567890",
    "text": "Exciting news about our AI services! #AI #Tech",
    "url": "https://twitter.com/i/web/status/1234567890",
    "timestamp": "2026-03-11T10:00:00Z"
}
```

### 2. Post Tweet Thread
```python
# Request format
{
    "action": "post_thread",
    "tweets": [
        "Thread 1/3: Introduction to our AI Employee...",
        "Thread 2/3: Key features include...",
        "Thread 3/3: Try it yourself at..."
    ]
}

# Response
{
    "status": "success",
    "platform": "twitter",
    "thread_count": 3,
    "tweets": [...]
}
```

### 3. Get Twitter Metrics
```python
# Request format
{
    "action": "get_metrics",
    "username": "shsarfaraz585"
}

# Response
{
    "status": "success",
    "platform": "twitter",
    "username": "shsarfaraz585",
    "metrics": {
        "followers_count": 150,
        "following_count": 200,
        "tweet_count": 320,
        "listed_count": 5
    }
}
```

### 4. Get Recent Tweets
```python
# Request format
{
    "action": "get_recent_tweets",
    "username": "shsarfaraz585",
    "max_results": 5
}

# Response
{
    "status": "success",
    "tweet_count": 5,
    "tweets": [...]
}
```

### 5. Manual Post (FREE Method)
```bash
# Run manual poster
py twitter_manual_poster.py

# This opens Twitter compose page with pre-filled tweet
# User clicks "Tweet" button to post
```

## Configuration

### twitter_config.json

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

### Get Twitter Developer Credentials

1. Visit https://developer.twitter.com/
2. Create a project and app
3. Set permissions to "Read and Write"
4. Generate OAuth 1.0a credentials:
   - API Key (Consumer Key)
   - API Key Secret (Consumer Secret)
   - Access Token
   - Access Token Secret

## Usage in Orchestrator

### API Method (Requires Credits)
```python
from mcp_servers.twitter_mcp import TwitterMCPServer, TwitterPostRequest

twitter = TwitterMCPServer()
await twitter.initialize()

# Post single tweet
tweet = TwitterPostRequest(
    text="Exciting AI news! #AI #Tech"
)
result = await twitter.post_tweet(tweet)

# Post thread
thread_result = await twitter.post_thread([
    "Thread 1/3: ...",
    "Thread 2/3: ...",
    "Thread 3/3: ..."
])
```

### Manual Method (FREE - Recommended)
```python
import subprocess
from pathlib import Path

def post_manual_tweet(tweet_text: str):
    """Create approved tweet file for manual posting"""
    pending_dir = Path("./AI_Employee_Vault/Pending_Approval")
    pending_dir.mkdir(exist_ok=True)
    
    content = f'''---
type: twitter_post
status: approved
created: {datetime.now().isoformat()}
---

## Post Content
{tweet_text}

## Instructions
Run: py twitter_manual_poster.py
This will open Twitter compose page with the tweet pre-filled.
'''
    
    filepath = pending_dir / f"TWEET_{int(datetime.now().timestamp())}.md"
    filepath.write_text(content)
```

## Content Guidelines

### Auto-Post Approved Content
- Business updates
- Product announcements
- Educational content
- Industry news sharing
- Event reminders

### Requires Human Approval
- Promotional offers
- Controversial topics
- Political content
- Customer testimonials
- Paid promotions

## Tweet Best Practices

| Element | Recommendation |
|---------|----------------|
| Length | 100-280 characters |
| Hashtags | 2-3 relevant tags |
| Media | Add images/videos for engagement |
| Timing | 8 AM, 12 PM, 6 PM (local time) |
| Frequency | 3-5 tweets/day |

## Approval Workflow

```
┌─────────────────┐
│ AI Generates   │
│ Tweet Draft    │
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
┌────────┐ ┌──────────┐
│Approve │ │ Reject   │
└───┬────┘ └────┬─────┘
    │           │
    ▼           ▼
┌─────────┐ ┌──────────┐
│ Run     │ │ Move to  │
│ Manual  │ │ Rejected │
│ Poster  │ │ Folder   │
└─────────┘ └──────────┘
```

## Error Handling

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `CreditsDepleted` | No API credits | Use manual poster |
| `Unauthorized` | Invalid credentials | Reset tokens |
| `RateLimited` | Too many requests | Wait 15 minutes |
| `DuplicateTweet` | Same tweet posted | Modify content |

## Related Files

- `mcp_servers/twitter_mcp.py` - Twitter MCP Server
- `twitter_manual_poster.py` - Manual posting tool
- `twitter_config.json` - Twitter credentials
- `AI_Employee_Vault/Pending_Approval/` - Approved tweets folder

## Testing

### Test Twitter API Connection
```bash
.venv\Scripts\python.exe -c "from requests_oauthlib import OAuth1; import requests; config = __import__('json').load(open('twitter_config.json')); auth = OAuth1(config['api_key'], config['api_secret'], config['access_token'], config['access_token_secret']); r = requests.get('https://api.twitter.com/2/users/me', auth=auth); print('Status:', r.status_code); print('Response:', r.json())"
```

### Test Manual Poster
```bash
.venv\Scripts\python.exe twitter_manual_poster.py
```

## Twitter Integration Status

| Feature | Status | Notes |
|---------|--------|-------|
| API Authentication | ✅ Working | OAuth 1.0a configured |
| Post Tweet (API) | ⚠️ Requires Credits | Paid feature |
| Post Thread (API) | ⚠️ Requires Credits | Paid feature |
| Get Metrics | ⚠️ Requires Credits | Paid feature |
| Manual Poster | ✅ FREE | Recommended for hackathon |

---

*Generated for Gold Tier Submission - Personal AI Employee Hackathon 2026*
