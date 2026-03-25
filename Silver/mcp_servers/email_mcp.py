"""
Email MCP Server for AI Employee
Provides email sending capabilities via Model Context Protocol
"""

import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from pydantic import BaseModel, Field


class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str
    cc: List[str] = Field(default_factory=list)
    bcc: List[str] = Field(default_factory=list)
    attachments: List[str] = Field(default_factory=list)


class EmailMCPServer:
    """
    MCP Server that provides email sending capabilities
    """
    
    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else Path("./email_config.json")
        self.logger = self._setup_logging()
        
    def _setup_logging(self):
        """Set up logging for the MCP server"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    async def initialize(self):
        """Initialize the MCP server"""
        self.logger.info("Initializing Email MCP Server")
        # Load configuration
        await self._load_config()
        
    async def _load_config(self):
        """Load email configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
        else:
            # Default configuration
            self.config = {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "email_address": "",
                "password": ""
            }
            # Save default config
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
    
    async def send_email(self, request: EmailRequest) -> Dict[str, Any]:
        """Send an email based on the request"""
        try:
            self.logger.info(f"Sending email to: {request.to}")
            self.logger.info(f"Subject: {request.subject}")

            # Load configuration
            await self._load_config()

            # Check if credentials are configured
            if not self.config.get('email_address') or not self.config.get('password'):
                self.logger.warning("Email credentials not configured. Using simulated mode.")
                # Return simulated response
                return {
                    "status": "simulated",
                    "message_id": f"simulated_{int(datetime.now().timestamp())}",
                    "timestamp": datetime.now().isoformat(),
                    "recipient": request.to,
                    "subject": request.subject,
                    "simulated": True,
                    "note": "Configure email_address and password in email_config.json to send real emails"
                }

            # ACTUAL EMAIL SENDING
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.config['email_address']
            msg['To'] = request.to
            msg['Subject'] = request.subject

            # Add body
            msg.attach(MIMEText(request.body, 'plain'))

            # Add CC if provided
            if request.cc:
                for cc_email in request.cc:
                    msg['Cc'] = cc_email

            # Connect to SMTP server and send
            server = smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'])
            server.starttls()  # Secure the connection
            server.login(self.config['email_address'], self.config['password'])
            
            # Get all recipients
            all_recipients = [request.to] + (request.cc if request.cc else []) + (request.bcc if request.bcc else [])
            server.send_message(msg, to_addrs=all_recipients)
            server.quit()

            self.logger.info(f"Email sent successfully to {request.to}")

            result = {
                "status": "sent",
                "message_id": f"email_{int(datetime.now().timestamp())}",
                "timestamp": datetime.now().isoformat(),
                "recipient": request.to,
                "subject": request.subject,
                "simulated": False
            }

            return result

        except smtplib.SMTPAuthenticationError as auth_err:
            self.logger.error(f"SMTP Authentication failed: {str(auth_err)}")
            return {
                "status": "error",
                "error": "SMTP Authentication failed. Check email credentials.",
                "timestamp": datetime.now().isoformat()
            }
        except smtplib.SMTPException as smtp_err:
            self.logger.error(f"SMTP error: {str(smtp_err)}")
            return {
                "status": "error",
                "error": str(smtp_err),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Failed to send email: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Return the capabilities of this MCP server"""
        return {
            "name": "email-mcp",
            "version": "1.0.0",
            "description": "Email sending capabilities for AI Employee",
            "functions": [
                {
                    "name": "send_email",
                    "description": "Send an email to specified recipients",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "to": {"type": "string", "description": "Recipient email address"},
                            "subject": {"type": "string", "description": "Email subject"},
                            "body": {"type": "string", "description": "Email body content"},
                            "cc": {"type": "array", "items": {"type": "string"}, "description": "CC recipients"},
                            "bcc": {"type": "array", "items": {"type": "string"}, "description": "BCC recipients"},
                            "attachments": {"type": "array", "items": {"type": "string"}, "description": "File paths to attach"}
                        },
                        "required": ["to", "subject", "body"]
                    }
                }
            ]
        }


# Example usage for Claude Code integration
async def main():
    """Main function to run the Email MCP server"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Test the server capabilities
        server = EmailMCPServer()
        await server.initialize()
        
        capabilities = await server.get_capabilities()
        print(json.dumps(capabilities, indent=2))
        
        # Test sending an email
        test_request = EmailRequest(
            to="test@example.com",
            subject="Test Email from AI Employee",
            body="This is a test email sent by the AI Employee system."
        )
        
        result = await server.send_email(test_request)
        print(json.dumps(result, indent=2))
    else:
        print("Email MCP Server - Use with Claude Code MCP integration")
        print("To test: python email_mcp.py --test")


if __name__ == "__main__":
    asyncio.run(main())