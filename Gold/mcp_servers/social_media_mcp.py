"""
Facebook/Instagram MCP Server for AI Employee
Provides social media posting and analytics capabilities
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


class SocialMediaConfig(BaseModel):
    """Social media API configuration"""
    facebook_app_id: str = Field(..., description="Facebook App ID")
    facebook_app_secret: str = Field(..., description="Facebook App Secret")
    facebook_page_access_token: str = Field(..., description="Facebook Page Access Token")
    instagram_business_account_id: str = Field(..., description="Instagram Business Account ID")
    timeout: int = Field(default=30, description="Request timeout in seconds")


class SocialPostRequest(BaseModel):
    """Social media post request"""
    message: str
    link: Optional[str] = None
    photo_url: Optional[str] = None
    scheduled_time: Optional[str] = None
    platforms: List[str] = Field(default=["facebook", "instagram"], description="Target platforms")


class SocialMediaMCPServer:
    """
    MCP Server that provides Facebook/Instagram integration
    Supports: Posts, Stories, Analytics, Comments
    """

    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else Path("./social_media_config.json")
        self.logger = self._setup_logging()
        self.config = None
        self.facebook_api_version = "v19.0"
        self.instagram_api_version = "v19.0"

    def _setup_logging(self):
        """Set up logging for the MCP server"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)

    async def initialize(self, config_path: str = None):
        """Initialize the MCP server"""
        self.logger.info("Initializing Facebook/Instagram MCP Server")
        
        if config_path:
            self.config_path = Path(config_path)
        
        await self._load_config()

    async def _load_config(self):
        """Load social media configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                config_data = json.load(f)
                self.config = SocialMediaConfig(**config_data)
                self.logger.info("Loaded social media config")
        else:
            # Create default config template
            default_config = {
                "facebook_app_id": "YOUR_APP_ID",
                "facebook_app_secret": "YOUR_APP_SECRET",
                "facebook_page_access_token": "YOUR_PAGE_ACCESS_TOKEN",
                "instagram_business_account_id": "YOUR_IG_ACCOUNT_ID",
                "timeout": 30
            }
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            self.logger.warning(f"Created default social media config at {self.config_path}")
            self.config = SocialMediaConfig(**default_config)

    async def post_to_facebook(self, request: SocialPostRequest) -> Dict[str, Any]:
        """Post to Facebook Page"""
        try:
            self.logger.info("Posting to Facebook")
            
            # Facebook Graph API endpoint
            url = f"https://graph.facebook.com/{self.facebook_api_version}/me/feed"
            
            params = {
                "message": request.message,
                "access_token": self.config.facebook_page_access_token,
            }
            
            if request.link:
                params["link"] = request.link
            
            if request.photo_url:
                params["picture"] = request.photo_url
            
            response = requests.post(url, data=params, timeout=self.config.timeout)
            result = response.json()
            
            if "id" in result:
                self.logger.info(f"Facebook post created: {result['id']}")
                return {
                    "status": "success",
                    "platform": "facebook",
                    "post_id": result["id"],
                    "message": request.message,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                self.logger.error(f"Facebook post failed: {result}")
                return {
                    "status": "error",
                    "platform": "facebook",
                    "error": result.get("error", {}).get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Facebook posting error: {str(e)}")
            return {
                "status": "error",
                "platform": "facebook",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def post_to_instagram(self, request: SocialPostRequest) -> Dict[str, Any]:
        """Post to Instagram Business Account"""
        try:
            self.logger.info("Posting to Instagram")
            
            if not request.photo_url:
                return {
                    "status": "error",
                    "platform": "instagram",
                    "error": "Instagram posts require a photo_url",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Step 1: Create media container
            container_url = f"https://graph.facebook.com/{self.instagram_api_version}/{self.config.instagram_business_account_id}/media"
            
            container_params = {
                "image_url": request.photo_url,
                "caption": request.message,
                "access_token": self.config.facebook_page_access_token,
            }
            
            container_response = requests.post(container_url, data=container_params, timeout=self.config.timeout)
            container_result = container_response.json()
            
            if "id" not in container_result:
                self.logger.error(f"Instagram container creation failed: {container_result}")
                return {
                    "status": "error",
                    "platform": "instagram",
                    "error": container_result.get("error", {}).get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
            
            creation_id = container_result["id"]
            
            # Step 2: Publish the media
            publish_url = f"https://graph.facebook.com/{self.instagram_api_version}/{self.config.instagram_business_account_id}/media_publish"
            
            publish_params = {
                "creation_id": creation_id,
                "access_token": self.config.facebook_page_access_token,
            }
            
            publish_response = requests.post(publish_url, data=publish_params, timeout=self.config.timeout)
            publish_result = publish_response.json()
            
            if "id" in publish_result:
                self.logger.info(f"Instagram post created: {publish_result['id']}")
                return {
                    "status": "success",
                    "platform": "instagram",
                    "post_id": publish_result["id"],
                    "message": request.message,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                self.logger.error(f"Instagram post failed: {publish_result}")
                return {
                    "status": "error",
                    "platform": "instagram",
                    "error": publish_result.get("error", {}).get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Instagram posting error: {str(e)}")
            return {
                "status": "error",
                "platform": "instagram",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def post_to_social(self, request: SocialPostRequest) -> Dict[str, Any]:
        """Post to multiple social media platforms"""
        results = {
            "facebook": None,
            "instagram": None,
            "summary": {}
        }
        
        if "facebook" in request.platforms:
            results["facebook"] = await self.post_to_facebook(request)
        
        if "instagram" in request.platforms:
            results["instagram"] = await self.post_to_instagram(request)
        
        # Generate summary
        successful = sum(1 for r in [results["facebook"], results["instagram"]] if r and r.get("status") == "success")
        failed = sum(1 for r in [results["facebook"], results["instagram"]] if r and r.get("status") == "error")
        
        results["summary"] = {
            "total_platforms": len(request.platforms),
            "successful": successful,
            "failed": failed,
            "message": request.message[:100] + "..." if len(request.message) > 100 else request.message,
            "timestamp": datetime.now().isoformat()
        }
        
        return results

    async def get_facebook_insights(self, days: int = 7) -> Dict[str, Any]:
        """Get Facebook Page insights/analytics"""
        try:
            self.logger.info(f"Getting Facebook insights for last {days} days")
            
            url = f"https://graph.facebook.com/{self.facebook_api_version}/me/insights"
            
            params = {
                "metric": "page_impressions,page_engaged_users,page_post_engagements,page_likes",
                "period": "day",
                "since": (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d"),
                "until": datetime.now().strftime("%Y-%m-%d"),
                "access_token": self.config.facebook_page_access_token,
            }
            
            response = requests.get(url, params=params, timeout=self.config.timeout)
            result = response.json()
            
            if "data" in result:
                insights_data = {}
                for metric in result["data"]:
                    insights_data[metric["name"]] = {
                        "values": metric.get("values", []),
                        "summary": sum(v.get("value", 0) for v in metric.get("values", []))
                    }
                
                return {
                    "status": "success",
                    "platform": "facebook",
                    "period_days": days,
                    "insights": insights_data,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "platform": "facebook",
                    "error": result.get("error", {}).get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Facebook insights error: {str(e)}")
            return {
                "status": "error",
                "platform": "facebook",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def get_instagram_insights(self, days: int = 7) -> Dict[str, Any]:
        """Get Instagram Business Account insights/analytics"""
        try:
            self.logger.info(f"Getting Instagram insights for last {days} days")
            
            url = f"https://graph.facebook.com/{self.instagram_api_version}/{self.config.instagram_business_account_id}/insights"
            
            params = {
                "metric": "impressions,reach,engagement,follower_count",
                "period": "day",
                "access_token": self.config.facebook_page_access_token,
            }
            
            response = requests.get(url, params=params, timeout=self.config.timeout)
            result = response.json()
            
            if "data" in result:
                insights_data = {}
                for metric in result["data"]:
                    insights_data[metric["name"]] = {
                        "values": metric.get("values", []),
                        "summary": sum(v.get("value", 0) for v in metric.get("values", [])) if metric.get("values") else metric.get("values", [{}])[-1].get("value", 0)
                    }
                
                return {
                    "status": "success",
                    "platform": "instagram",
                    "period_days": days,
                    "insights": insights_data,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "platform": "instagram",
                    "error": result.get("error", {}).get("message", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Instagram insights error: {str(e)}")
            return {
                "status": "error",
                "platform": "instagram",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def get_social_summary(self, days: int = 7) -> Dict[str, Any]:
        """Get combined social media summary"""
        fb_insights = await self.get_facebook_insights(days)
        ig_insights = await self.get_instagram_insights(days)
        
        return {
            "facebook": fb_insights,
            "instagram": ig_insights,
            "summary": {
                "period_days": days,
                "generated_at": datetime.now().isoformat()
            }
        }

    @property
    def facebook_api_version(self):
        return self._facebook_api_version
    
    @facebook_api_version.setter
    def facebook_api_version(self, value):
        self._facebook_api_version = value
    
    @property
    def instagram_api_version(self):
        return self._instagram_api_version
    
    @instagram_api_version.setter
    def instagram_api_version(self, value):
        self._instagram_api_version = value


# MCP Server entry point
async def main():
    """Main entry point for Social Media MCP Server"""
    server = OdooMCPServer()
    await server.initialize()
    
    # Example usage
    post_request = SocialPostRequest(
        message="Exciting news! Our new AI Employee system is now live. #AI #Automation",
        platforms=["facebook"]
    )
    
    result = await server.post_to_social(post_request)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
