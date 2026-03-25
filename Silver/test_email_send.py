#!/usr/bin/env python3
"""
Test Email Sending with Actual Credentials
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from mcp_servers.email_mcp import EmailMCPServer

async def test_email():
    """Send a test email"""
    print("=" * 60)
    print("Testing Email Sending")
    print("=" * 60)
    print()
    
    # Initialize MCP server
    print("Initializing Email MCP Server...")
    mcp = EmailMCPServer('./email_config.json')
    await mcp.initialize()
    
    print("[OK] MCP Server initialized")
    print()
    
    # Send test email
    print("Sending test email to shsarfaraz585@gmail.com...")
    
    from mcp_servers.email_mcp import EmailRequest
    
    request = EmailRequest(
        to='shsarfaraz585@gmail.com',
        subject='Test Email from AI Employee',
        body='Yeh test email hai AI Employee system se.\n\nAgar aapko yeh email dikha toh iska matlab:\n[OK] Email credentials sahi hain\n[OK] SMTP server connect ho raha hai\n[OK] Email successfully send hua!\n\n--\nAI Employee System'
    )
    
    result = await mcp.send_email(request)
    
    print()
    print("=" * 60)
    print("RESULT:")
    print("=" * 60)
    print(f"Status: {result.get('status')}")
    print(f"Message ID: {result.get('message_id', 'N/A')}")
    print(f"Simulated: {result.get('simulated', True)}")
    print()
    
    if result.get('status') == 'sent' and not result.get('simulated', True):
        print("[SUCCESS] Email actually sent!")
        print()
        print("Check your inbox at shsarfaraz585@gmail.com")
        print("Subject: Test Email from AI Employee")
    elif result.get('status') == 'simulated':
        print("[WARNING] Email was SIMULATED (not actually sent)")
        print()
        print("Reason: Credentials might not be configured properly")
        print("Check email_config.json file")
    else:
        print(f"[ERROR] Error: {result.get('error', 'Unknown error')}")
    
    print("=" * 60)
    
    return result

if __name__ == '__main__':
    try:
        asyncio.run(test_email())
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print()
        print("Troubleshooting:")
        print("1. Check if email_config.json has correct password")
        print("2. Make sure Gmail App Password is valid (16 characters)")
        print("3. Check internet connection")
        print("4. Make sure 'Less secure app access' is enabled OR use App Password")
