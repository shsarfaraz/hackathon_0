#!/usr/bin/env python3
"""
Email MCP Server
Handles sending emails via Gmail API
"""

import asyncio
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from pathlib import Path
import base64
from email.mime.text import MIMEText
import json


class EmailRequest:
    """Email request data class"""
    def __init__(self, to: str, subject: str, body: str):
        self.to = to
        self.subject = subject
        self.body = body


class EmailMCPServer:
    """
    Email MCP Server for sending emails via Gmail API
    """

    def __init__(self, credentials_path: str = './gmail_credentials.json', 
                 token_path: str = './gmail_token.json'):
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service = None
        self.logger = logging.getLogger(self.__class__.__name__)

    async def initialize(self):
        """Initialize Gmail service"""
        try:
            # Load credentials from token file
            if not self.token_path.exists():
                self.logger.error(f"Token file not found: {self.token_path}")
                return False

            with open(self.token_path, 'r') as f:
                token_data = json.load(f)

            creds = Credentials(
                token=token_data.get('token'),
                refresh_token=token_data.get('refresh_token'),
                token_uri=token_data.get('token_uri', 'https://oauth2.googleapis.com/token'),
                client_id=token_data.get('client_id'),
                client_secret=token_data.get('client_secret'),
                scopes=token_data.get('scopes', [])
            )

            # Build Gmail service
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Gmail service initialized")
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize Gmail service: {str(e)}")
            return False

    async def send_email(self, request: EmailRequest) -> dict:
        """
        Send email via Gmail API
        
        Args:
            request: EmailRequest object with to, subject, body
            
        Returns:
            dict with status and message_id or error
        """
        try:
            if not self.service:
                return {'status': 'error', 'error': 'Email service not initialized'}

            # Create MIME message
            message = MIMEText(request.body)
            message['to'] = request.to
            message['from'] = 'me'  # Gmail will fill in actual sender
            message['subject'] = request.subject

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send message
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            self.logger.info(f"Email sent successfully to {request.to}, Message ID: {sent_message['id']}")
            
            return {
                'status': 'sent',
                'message_id': sent_message['id']
            }

        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            return {
                'status': 'error',
                'error': str(error)
            }
        except Exception as e:
            self.logger.error(f"Failed to send email: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }

    async def close(self):
        """Close the email service"""
        self.service = None
        self.logger.info("Email service closed")
