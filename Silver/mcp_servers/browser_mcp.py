"""
Browser MCP Server for AI Employee
Provides web automation capabilities via Model Context Protocol
"""

import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from pydantic import BaseModel, Field


class BrowserAction(BaseModel):
    url: str
    action: str  # navigate, click, fill, extract
    selector: str = None
    value: str = None
    wait_time: int = 5


class BrowserMCPServer:
    """
    MCP Server that provides browser automation capabilities
    """
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.playwright_available = self._check_playwright_availability()
        
    def _check_playwright_availability(self):
        """Check if Playwright is available and working"""
        try:
            import playwright
            return True
        except ImportError:
            self.logger.warning("Playwright not available - browser automation disabled")
            return False
    
    def _setup_logging(self):
        """Set up logging for the MCP server"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    async def initialize(self):
        """Initialize the MCP server"""
        self.logger.info("Initializing Browser MCP Server")
        
        if not self.playwright_available:
            self.logger.warning("Playwright not available - browser automation will be simulated")
            return
        
        try:
            from playwright.async_api import async_playwright
            self.playwright_instance = await async_playwright().start()
            self.browser = await self.playwright_instance.chromium.launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox'])
            self.context = await self.browser.new_context()
            self.logger.info("Browser MCP Server initialized successfully")
        except Exception as e:
            self.logger.warning(f"Browser MCP initialization failed: {str(e)}. Will use simulated mode.")
            self.playwright_available = False
    
    async def close(self):
        """Close the browser and cleanup"""
        if hasattr(self, 'context') and self.context:
            try:
                await self.context.close()
            except:
                pass
        if hasattr(self, 'browser') and self.browser:
            try:
                await self.browser.close()
            except:
                pass
        if hasattr(self, 'playwright_instance') and self.playwright_instance:
            try:
                await self.playwright_instance.stop()
            except:
                pass
    
    async def perform_action(self, action: BrowserAction) -> Dict[str, Any]:
        """Perform a browser action"""
        if not self.playwright_available:
            return await self._simulate_browser_action(action)
        
        try:
            page = await self.context.new_page()
            await page.goto(action.url)
            
            result = {}
            
            if action.action == "navigate":
                # Just navigate to the URL
                result = {
                    "status": "success",
                    "action": "navigate",
                    "url": action.url,
                    "timestamp": datetime.now().isoformat()
                }
            elif action.action == "click" and action.selector:
                await page.click(action.selector)
                await page.wait_for_timeout(action.wait_time * 1000)
                result = {
                    "status": "success", 
                    "action": "click",
                    "selector": action.selector,
                    "url": page.url,
                    "timestamp": datetime.now().isoformat()
                }
            elif action.action == "fill" and action.selector and action.value:
                await page.fill(action.selector, action.value)
                await page.wait_for_timeout(1000)  # Wait for input to register
                result = {
                    "status": "success",
                    "action": "fill",
                    "selector": action.selector,
                    "value": action.value,
                    "timestamp": datetime.now().isoformat()
                }
            elif action.action == "extract" and action.selector:
                element = await page.query_selector(action.selector)
                if element:
                    text_content = await element.text_content()
                    result = {
                        "status": "success",
                        "action": "extract",
                        "selector": action.selector,
                        "content": text_content,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    result = {
                        "status": "error",
                        "action": "extract",
                        "error": f"Element not found: {action.selector}",
                        "timestamp": datetime.now().isoformat()
                    }
            else:
                result = {
                    "status": "error",
                    "error": f"Invalid action or missing parameters: {action.action}",
                    "timestamp": datetime.now().isoformat()
                }
            
            await page.close()
            self.logger.info(f"Browser action completed: {result['action']}")
            return result
            
        except Exception as e:
            self.logger.warning(f"Browser action failed, falling back to simulation: {str(e)}")
            return await self._simulate_browser_action(action)
    
    async def _simulate_browser_action(self, action: BrowserAction) -> Dict[str, Any]:
        """Simulate browser action when Playwright is not available"""
        self.logger.info(f"Simulating browser action: {action.action} on {action.url}")
        
        result = {
            "status": "success",
            "action": action.action,
            "url": action.url,
            "timestamp": datetime.now().isoformat(),
            "simulated": True
        }
        
        if action.selector:
            result["selector"] = action.selector
        if action.value:
            result["value"] = action.value
            
        return result
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Return the capabilities of this MCP server"""
        return {
            "name": "browser-mcp",
            "version": "1.0.0",
            "description": "Web automation capabilities for AI Employee (with fallback simulation)",
            "functions": [
                {
                    "name": "perform_action",
                    "description": "Perform a browser action (navigate, click, fill, extract)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "URL to navigate to"},
                            "action": {"type": "string", "enum": ["navigate", "click", "fill", "extract"], "description": "Type of action to perform"},
                            "selector": {"type": "string", "description": "CSS selector for the element"},
                            "value": {"type": "string", "description": "Value to fill (for fill action)"},
                            "wait_time": {"type": "integer", "description": "Wait time in seconds after action"}
                        },
                        "required": ["url", "action"]
                    }
                }
            ]
        }


# Example usage for Claude Code integration
async def main():
    """Main function to run the Browser MCP server"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Test the server capabilities
        server = BrowserMCPServer()
        await server.initialize()
        
        capabilities = await server.get_capabilities()
        print(json.dumps(capabilities, indent=2))
        
        # Test performing an action
        test_action = BrowserAction(
            url="https://www.google.com",
            action="navigate"
        )
        
        result = await server.perform_action(test_action)
        print(json.dumps(result, indent=2))
        
        await server.close()
    else:
        print("Browser MCP Server - Use with Claude Code MCP integration")
        print("To test: python browser_mcp.py --test")


if __name__ == "__main__":
    asyncio.run(main())