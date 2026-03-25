"""
Twitter (X) MCP Server for AI Employee
Provides Twitter posting and analytics capabilities
Gold Tier Requirement
"""

import asyncio
import json
import logging
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from requests_oauthlib import OAuth1


class TwitterConfig(BaseModel):
    """Twitter API configuration"""
    api_key: str = Field(..., description="Twitter API Key")
    api_secret: str = Field(..., description="Twitter API Secret")
    bearer_token: str = Field(..., description="Twitter Bearer Token")
    access_token: str = Field(..., description="Twitter Access Token")
    access_token_secret: str = Field(..., description="Twitter Access Token Secret")
    timeout: int = Field(default=30, description="Request timeout in seconds")


class TwitterPostRequest(BaseModel):
    """Twitter post request"""
    text: str
    media_urls: Optional[List[str]] = None
    reply_to: Optional[str] = None
    quote_tweet_id: Optional[str] = None


class TwitterMCPServer:
    """
    MCP Server that provides Twitter/X integration
    Supports: Tweets, Threads, Analytics, Replies
    """

    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else Path("./twitter_config.json")
        self.logger = self._setup_logging()
        self.config = None
        self.api_base_url = "https://api.twitter.com/2"
        self.upload_url = "https://upload.twitter.com/1.1"

    def _setup_logging(self):
        """Set up logging for the MCP server"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)

    async def initialize(self, config_path: str = None):
        """Initialize the MCP server"""
        self.logger.info("Initializing Twitter MCP Server")
        
        if config_path:
            self.config_path = Path(config_path)
        
        await self._load_config()

    async def _load_config(self):
        """Load Twitter configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                config_data = json.load(f)
                self.config = TwitterConfig(**config_data)
                self.logger.info("Loaded Twitter config")
        else:
            # Create default config template
            default_config = {
                "api_key": "YOUR_API_KEY",
                "api_secret": "YOUR_API_SECRET",
                "bearer_token": "YOUR_BEARER_TOKEN",
                "access_token": "YOUR_ACCESS_TOKEN",
                "access_token_secret": "YOUR_ACCESS_TOKEN_SECRET",
                "timeout": 30
            }
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            self.logger.warning(f"Created default Twitter config at {self.config_path}")
            self.config = TwitterConfig(**default_config)

    def _get_oauth(self):
        """Get OAuth 1.0a authentication object"""
        return OAuth1(
            self.config.api_key,
            client_secret=self.config.api_secret,
            resource_owner_key=self.config.access_token,
            resource_owner_secret=self.config.access_token_secret,
            signature_type='auth_header'
        )

    async def post_tweet(self, request: TwitterPostRequest) -> Dict[str, Any]:
        """Post a tweet to Twitter using OAuth 1.0a"""
        try:
            self.logger.info("Posting tweet to Twitter")

            url = f"{self.api_base_url}/tweets"

            # Prepare tweet payload
            tweet_payload = {"text": request.text}

            if request.reply_to:
                tweet_payload["reply"] = {"in_reply_to_tweet_id": request.reply_to}

            if request.quote_tweet_id:
                tweet_payload["quote_tweet_id"] = request.quote_tweet_id

            # Use OAuth 1.0a authentication
            auth = self._get_oauth()

            response = requests.post(url, json=tweet_payload, auth=auth, timeout=self.config.timeout)
            result = response.json()

            if "data" in result and "id" in result["data"]:
                tweet_id = result["data"]["id"]
                self.logger.info(f"Tweet posted: {tweet_id}")
                return {
                    "status": "success",
                    "platform": "twitter",
                    "tweet_id": tweet_id,
                    "text": request.text[:100] + "..." if len(request.text) > 100 else request.text,
                    "url": f"https://twitter.com/i/web/status/{tweet_id}",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                self.logger.error(f"Tweet failed: {result}")
                return {
                    "status": "error",
                    "platform": "twitter",
                    "error": result.get("errors", [{}])[0].get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            self.logger.error(f"Twitter posting error: {str(e)}")
            return {
                "status": "error",
                "platform": "twitter",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def post_thread(self, tweets: List[str]) -> Dict[str, Any]:
        """Post a thread of tweets"""
        try:
            self.logger.info(f"Posting thread with {len(tweets)} tweets")
            
            results = []
            previous_tweet_id = None
            
            for i, tweet_text in enumerate(tweets):
                request = TwitterPostRequest(
                    text=tweet_text,
                    reply_to=previous_tweet_id if i > 0 else None
                )
                
                result = await self.post_tweet(request)
                results.append(result)
                
                if result.get("status") == "success":
                    previous_tweet_id = result.get("tweet_id")
                else:
                    break
            
            return {
                "status": "success" if all(r.get("status") == "success" for r in results) else "partial",
                "platform": "twitter",
                "thread_count": len(results),
                "tweets": results,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Twitter thread error: {str(e)}")
            return {
                "status": "error",
                "platform": "twitter",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def get_user_metrics(self, username: str) -> Dict[str, Any]:
        """Get Twitter user metrics/analytics"""
        try:
            self.logger.info(f"Getting Twitter metrics for @{username}")
            
            # Get user ID
            url = f"{self.api_base_url}/users/by/username/{username}"
            headers = {'Authorization': f'Bearer {self.config.bearer_token}'}
            
            response = requests.get(url, headers=headers, timeout=self.config.timeout)
            user_result = response.json()
            
            if "data" not in user_result:
                return {
                    "status": "error",
                    "platform": "twitter",
                    "error": user_result.get("errors", [{}])[0].get("message", "User not found"),
                    "timestamp": datetime.now().isoformat()
                }
            
            user_id = user_result["data"]["id"]
            
            # Get user public metrics
            metrics_url = f"{self.api_base_url}/users/{user_id}"
            params = {"user.fields": "public_metrics,description,created_at"}
            
            response = requests.get(metrics_url, headers=headers, params=params, timeout=self.config.timeout)
            metrics_result = response.json()
            
            if "data" in metrics_result:
                user_data = metrics_result["data"]
                metrics = user_data.get("public_metrics", {})
                
                return {
                    "status": "success",
                    "platform": "twitter",
                    "username": username,
                    "metrics": {
                        "followers_count": metrics.get("followers_count", 0),
                        "following_count": metrics.get("following_count", 0),
                        "tweet_count": metrics.get("tweet_count", 0),
                        "listed_count": metrics.get("listed_count", 0)
                    },
                    "description": user_data.get("description", ""),
                    "created_at": user_data.get("created_at", ""),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "platform": "twitter",
                    "error": metrics_result.get("errors", [{}])[0].get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Twitter metrics error: {str(e)}")
            return {
                "status": "error",
                "platform": "twitter",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def get_recent_tweets(self, username: str, max_results: int = 5) -> Dict[str, Any]:
        """Get recent tweets from a user"""
        try:
            self.logger.info(f"Getting recent tweets from @{username}")
            
            # Get user ID
            url = f"{self.api_base_url}/users/by/username/{username}"
            headers = {'Authorization': f'Bearer {self.config.bearer_token}'}
            
            response = requests.get(url, headers=headers, timeout=self.config.timeout)
            user_result = response.json()
            
            if "data" not in user_result:
                return {
                    "status": "error",
                    "platform": "twitter",
                    "error": "User not found",
                    "timestamp": datetime.now().isoformat()
                }
            
            user_id = user_result["data"]["id"]
            
            # Get user tweets
            tweets_url = f"{self.api_base_url}/users/{user_id}/tweets"
            params = {
                "max_results": min(max_results, 100),
                "tweet.fields": "created_at,public_metrics,context_annotations"
            }
            
            response = requests.get(tweets_url, headers=headers, params=params, timeout=self.config.timeout)
            tweets_result = response.json()
            
            if "data" in tweets_result:
                tweets = []
                for tweet in tweets_result["data"]:
                    tweets.append({
                        "id": tweet["id"],
                        "text": tweet["text"][:100] + "..." if len(tweet["text"]) > 100 else tweet["text"],
                        "created_at": tweet["created_at"],
                        "metrics": tweet.get("public_metrics", {})
                    })
                
                return {
                    "status": "success",
                    "platform": "twitter",
                    "username": username,
                    "tweet_count": len(tweets),
                    "tweets": tweets,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "platform": "twitter",
                    "error": tweets_result.get("errors", [{}])[0].get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Twitter tweets error: {str(e)}")
            return {
                "status": "error",
                "platform": "twitter",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def get_twitter_summary(self, username: str) -> Dict[str, Any]:
        """Get combined Twitter summary"""
        metrics = await self.get_user_metrics(username)
        recent_tweets = await self.get_recent_tweets(username, max_results=5)
        
        return {
            "metrics": metrics,
            "recent_tweets": recent_tweets,
            "summary": {
                "username": username,
                "generated_at": datetime.now().isoformat()
            }
        }


# MCP Server entry point
async def main():
    """Main entry point for Twitter MCP Server"""
    server = TwitterMCPServer()
    await server.initialize()
    
    # Example usage
    tweet_request = TwitterPostRequest(
        text="Exciting news! Our AI Employee system is now live. #AI #Automation #Tech"
    )
    
    result = await server.post_tweet(tweet_request)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
