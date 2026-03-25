"""
A2A (Agent-to-Agent) Messenger for Platinum Tier AI Employee
Phase 2: Direct messaging between Cloud and Local agents

Replaces some file handoffs with direct A2A messages while keeping vault as audit record
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
import json
import uuid


class A2AMessage:
    """Represents an Agent-to-Agent message"""
    
    def __init__(self, message_type: str, sender: str, receiver: str, 
                 content: Dict[str, Any], priority: str = 'normal'):
        self.id = str(uuid.uuid4())
        self.message_type = message_type
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.priority = priority
        self.timestamp = datetime.now().isoformat()
        self.read = False
        self.acknowledged = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            'id': self.id,
            'message_type': self.message_type,
            'sender': self.sender,
            'receiver': self.receiver,
            'content': self.content,
            'priority': self.priority,
            'timestamp': self.timestamp,
            'read': self.read,
            'acknowledged': self.acknowledged
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        """Create message from dictionary"""
        msg = cls(
            message_type=data['message_type'],
            sender=data['sender'],
            receiver=data['receiver'],
            content=data['content'],
            priority=data.get('priority', 'normal')
        )
        msg.id = data['id']
        msg.timestamp = data['timestamp']
        msg.read = data.get('read', False)
        msg.acknowledged = data.get('acknowledged', False)
        return msg
    
    def to_json(self) -> str:
        """Convert message to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'A2AMessage':
        """Create message from JSON string"""
        return cls.from_dict(json.loads(json_str))


class A2AMessenger:
    """
    Agent-to-Agent Messenger for Platinum Tier
    Enables direct communication between Cloud and Local agents
    """
    
    # Message types
    MSG_TASK_ASSIGNED = 'task_assigned'
    MSG_TASK_COMPLETED = 'task_completed'
    MSG_APPROVAL_NEEDED = 'approval_needed'
    MSG_APPROVAL_GRANTED = 'approval_granted'
    MSG_APPROVAL_REJECTED = 'approval_rejected'
    MSG_URGENT = 'urgent'
    MSG_STATUS_UPDATE = 'status_update'
    MSG_SYNC_REQUEST = 'sync_request'
    MSG_SYNC_RESPONSE = 'sync_response'
    
    # Priority levels
    PRIORITY_LOW = 'low'
    PRIORITY_NORMAL = 'normal'
    PRIORITY_HIGH = 'high'
    PRIORITY_URGENT = 'urgent'
    
    def __init__(self, vault_path: str, agent_type: str):
        """
        Initialize A2A Messenger
        
        Args:
            vault_path: Path to AI Employee Vault
            agent_type: Either 'cloud' or 'local'
        """
        self.vault_path = Path(vault_path)
        self.agent_type = agent_type.lower()
        
        if self.agent_type not in ['cloud', 'local']:
            raise ValueError("agent_type must be 'cloud' or 'local'")
        
        # Define directories
        self.signals_dir = self.vault_path / 'Signals'
        self.my_inbox = self.signals_dir / f'{self.agent_type}_inbox'
        self.other_inbox = self.signals_dir / ('local_inbox' if self.agent_type == 'cloud' else 'cloud_inbox')
        
        # Set up logging
        self.logger = self.setup_logging()
        
        # Ensure directories exist
        self.ensure_directories()
        
        # Message handlers
        self.message_handlers = {}
        
        self.logger.info(f"A2AMessenger initialized for {self.agent_type} agent")
    
    def setup_logging(self) -> logging.Logger:
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f'a2a_messenger_{self.agent_type}_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(f'A2AMessenger.{self.agent_type}')
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        dirs_to_create = [
            self.signals_dir,
            self.my_inbox,
            self.other_inbox
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True, parents=True)
    
    def send_message(self, message: A2AMessage) -> bool:
        """
        Send a message to the other agent
        
        Args:
            message: A2AMessage to send
            
        Returns:
            True if sent successfully
        """
        try:
            # Save message to other agent's inbox
            message_file = self.other_inbox / f"{message.id}.json"
            
            with open(message_file, 'w', encoding='utf-8') as f:
                f.write(message.to_json())
            
            self.logger.info(f"Message sent: {message.id} ({message.message_type})")
            
            # Also create audit record in vault
            self._create_audit_record(message)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send message: {str(e)}")
            return False
    
    def receive_messages(self) -> List[A2AMessage]:
        """
        Receive all pending messages
        
        Returns:
            List of A2AMessage objects
        """
        messages = []
        
        if not self.my_inbox.exists():
            return messages
        
        for message_file in self.my_inbox.glob('*.json'):
            try:
                with open(message_file, 'r', encoding='utf-8') as f:
                    message_data = json.load(f)
                
                message = A2AMessage.from_dict(message_data)
                messages.append(message)
                
                # Mark as read
                message.read = True
                self._update_message_file(message_file, message)
                
                self.logger.info(f"Message received: {message.id} ({message.message_type})")
                
            except Exception as e:
                self.logger.error(f"Failed to read message {message_file.name}: {str(e)}")
        
        return messages
    
    def acknowledge_message(self, message_id: str) -> bool:
        """
        Acknowledge a message
        
        Args:
            message_id: ID of message to acknowledge
            
        Returns:
            True if acknowledged successfully
        """
        message_file = self.my_inbox / f"{message_id}.json"
        
        if not message_file.exists():
            self.logger.warning(f"Message {message_id} not found")
            return False
        
        try:
            with open(message_file, 'r', encoding='utf-8') as f:
                message_data = json.load(f)
            
            message = A2AMessage.from_dict(message_data)
            message.acknowledged = True
            
            self._update_message_file(message_file, message)
            
            self.logger.info(f"Message acknowledged: {message_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to acknowledge message: {str(e)}")
            return False
    
    def create_and_send(self, message_type: str, content: Dict[str, Any], 
                       priority: str = 'normal') -> bool:
        """
        Create and send a message
        
        Args:
            message_type: Type of message
            content: Message content
            priority: Message priority
            
        Returns:
            True if sent successfully
        """
        receiver = 'local' if self.agent_type == 'cloud' else 'cloud'
        
        message = A2AMessage(
            message_type=message_type,
            sender=self.agent_type,
            receiver=receiver,
            content=content,
            priority=priority
        )
        
        return self.send_message(message)
    
    def send_task_assigned(self, task_file: str, description: str) -> bool:
        """Send task assigned notification"""
        return self.create_and_send(
            self.MSG_TASK_ASSIGNED,
            {
                'task_file': task_file,
                'description': description,
                'assigned_at': datetime.now().isoformat()
            },
            self.PRIORITY_NORMAL
        )
    
    def send_task_completed(self, task_file: str, result: Dict[str, Any]) -> bool:
        """Send task completed notification"""
        return self.create_and_send(
            self.MSG_TASK_COMPLETED,
            {
                'task_file': task_file,
                'result': result,
                'completed_at': datetime.now().isoformat()
            },
            self.PRIORITY_NORMAL
        )
    
    def send_approval_needed(self, approval_file: str, action_type: str, 
                            details: Dict[str, Any]) -> bool:
        """Send approval needed notification"""
        return self.create_and_send(
            self.MSG_APPROVAL_NEEDED,
            {
                'approval_file': approval_file,
                'action_type': action_type,
                'details': details,
                'requested_at': datetime.now().isoformat()
            },
            self.PRIORITY_HIGH
        )
    
    def send_approval_response(self, approval_file: str, approved: bool, 
                              reason: str = '') -> bool:
        """Send approval response"""
        message_type = self.MSG_APPROVAL_GRANTED if approved else self.MSG_APPROVAL_REJECTED
        
        return self.create_and_send(
            message_type,
            {
                'approval_file': approval_file,
                'approved': approved,
                'reason': reason,
                'responded_at': datetime.now().isoformat()
            },
            self.PRIORITY_HIGH
        )
    
    def send_urgent(self, subject: str, message: str) -> bool:
        """Send urgent message"""
        return self.create_and_send(
            self.MSG_URGENT,
            {
                'subject': subject,
                'message': message,
                'sent_at': datetime.now().isoformat()
            },
            self.PRIORITY_URGENT
        )
    
    def send_status_update(self, status: Dict[str, Any]) -> bool:
        """Send status update"""
        return self.create_and_send(
            self.MSG_STATUS_UPDATE,
            {
                'status': status,
                'timestamp': datetime.now().isoformat()
            },
            self.PRIORITY_LOW
        )
    
    def request_sync(self) -> bool:
        """Request vault sync"""
        return self.create_and_send(
            self.MSG_SYNC_REQUEST,
            {
                'requested_by': self.agent_type,
                'requested_at': datetime.now().isoformat()
            },
            self.PRIORITY_NORMAL
        )
    
    def respond_sync(self, sync_status: Dict[str, Any]) -> bool:
        """Respond to sync request"""
        return self.create_and_send(
            self.MSG_SYNC_RESPONSE,
            {
                'sync_status': sync_status,
                'responded_by': self.agent_type,
                'responded_at': datetime.now().isoformat()
            },
            self.PRIORITY_NORMAL
        )
    
    def _create_audit_record(self, message: A2AMessage):
        """Create audit record for message"""
        audit_dir = self.vault_path / 'Audit' / 'A2A_Messages'
        audit_dir.mkdir(exist_ok=True, parents=True)
        
        timestamp = datetime.now().strftime('%Y%m%d')
        audit_file = audit_dir / f"a2a_audit_{timestamp}.jsonl"
        
        try:
            with open(audit_file, 'a', encoding='utf-8') as f:
                f.write(message.to_json() + '\n')
        except Exception as e:
            self.logger.error(f"Failed to create audit record: {str(e)}")
    
    def _update_message_file(self, message_file: Path, message: A2AMessage):
        """Update message file"""
        try:
            with open(message_file, 'w', encoding='utf-8') as f:
                f.write(message.to_json())
        except Exception as e:
            self.logger.error(f"Failed to update message file: {str(e)}")
    
    def register_handler(self, message_type: str, handler):
        """
        Register a message handler
        
        Args:
            message_type: Type of message to handle
            handler: Function to call when message received
        """
        self.message_handlers[message_type] = handler
        self.logger.info(f"Registered handler for {message_type}")
    
    def process_messages(self):
        """
        Process all pending messages with registered handlers
        """
        messages = self.receive_messages()
        
        for message in messages:
            handler = self.message_handlers.get(message.message_type)
            
            if handler:
                try:
                    handler(message)
                    self.acknowledge_message(message.id)
                except Exception as e:
                    self.logger.error(f"Handler error for {message.id}: {str(e)}")
            else:
                self.logger.debug(f"No handler for message type: {message.message_type}")
    
    def get_pending_message_count(self) -> int:
        """Get count of pending messages"""
        if not self.my_inbox.exists():
            return 0
        
        return len(list(self.my_inbox.glob('*.json')))
    
    def get_message_stats(self) -> Dict[str, Any]:
        """Get message statistics"""
        stats = {
            'agent_type': self.agent_type,
            'pending_messages': self.get_pending_message_count(),
            'timestamp': datetime.now().isoformat()
        }
        
        # Count by type
        type_counts = {}
        if self.my_inbox.exists():
            for message_file in self.my_inbox.glob('*.json'):
                try:
                    with open(message_file, 'r', encoding='utf-8') as f:
                        message_data = json.load(f)
                    
                    msg_type = message_data.get('message_type', 'unknown')
                    type_counts[msg_type] = type_counts.get(msg_type, 0) + 1
                    
                except:
                    pass
        
        stats['messages_by_type'] = type_counts
        
        return stats
    
    def run(self):
        """
        Main run loop for A2A Messenger
        """
        self.logger.info("Starting A2A Messenger run loop")
        
        check_interval = 30  # Check every 30 seconds
        
        while True:
            try:
                # Process messages
                self.process_messages()
                
                # Log stats
                stats = self.get_message_stats()
                self.logger.info(f"A2A Stats: {json.dumps(stats, indent=2)}")
                
                # Wait before next cycle
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                self.logger.info("A2A Messenger stopping (keyboard interrupt)")
                break
            except Exception as e:
                self.logger.error(f"A2A Messenger error: {str(e)}")
                time.sleep(check_interval)


# Example message handlers
def handle_approval_needed(message: A2AMessage):
    """Handle approval needed notification"""
    print(f"Approval needed: {message.content.get('approval_file')}")
    print(f"Action type: {message.content.get('action_type')}")


def handle_task_completed(message: A2AMessage):
    """Handle task completed notification"""
    print(f"Task completed: {message.content.get('task_file')}")
    print(f"Result: {message.content.get('result')}")


# Main entry point
def main():
    """Start A2A Messenger"""
    vault_path = Path('./AI_Employee_Vault')
    
    # Determine agent type from environment
    agent_type = os.getenv('AGENT_TYPE', 'cloud')
    
    messenger = A2AMessenger(str(vault_path), agent_type)
    
    # Register example handlers
    messenger.register_handler(A2AMessenger.MSG_APPROVAL_NEEDED, handle_approval_needed)
    messenger.register_handler(A2AMessenger.MSG_TASK_COMPLETED, handle_task_completed)
    
    messenger.run()


if __name__ == '__main__':
    main()
