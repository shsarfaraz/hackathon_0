"""
Comprehensive Audit Logging System for AI Employee
Logs all actions, decisions, and state changes for compliance and debugging
Gold Tier Requirement
"""

import os
import sys
import json
import logging
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import threading


@dataclass
class AuditEvent:
    """Represents an audit log event"""
    timestamp: str
    event_id: str
    event_type: str
    actor: str
    action: str
    target: str
    parameters: Dict[str, Any]
    result: str
    approval_status: str
    approved_by: Optional[str]
    duration_ms: Optional[int]
    error_message: Optional[str]
    metadata: Dict[str, Any]


class AuditLogger:
    """
    Comprehensive audit logging system
    Captures all system actions for compliance, debugging, and analysis
    """

    def __init__(self, vault_path: str, retention_days: int = 90):
        self.vault_path = Path(vault_path)
        self.logger = self.setup_logging()
        self.logs_dir = self.vault_path / "Logs"
        self.audit_dir = self.vault_path / "Audit"
        self.retention_days = retention_days
        
        # Ensure directories exist
        self.logs_dir.mkdir(exist_ok=True)
        self.audit_dir.mkdir(exist_ok=True)
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Event counter for unique IDs
        self.event_counter = 0
        
        # Daily log cache
        self.current_date = None
        self.current_log_file = None
        self.current_audit_file = None
        
        # Statistics
        self.stats = {
            "total_events": 0,
            "events_by_type": {},
            "events_by_actor": {},
            "errors": 0
        }

    def setup_logging(self):
        """Set up logging"""
        log_file = self.logs_dir / f"audit_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        return logging.getLogger(__name__)

    def _get_log_files(self):
        """Get current log files (rotate daily)"""
        today = datetime.now().date()
        
        if self.current_date != today:
            self.current_date = today
            date_str = today.strftime('%Y-%m-%d')
            
            self.current_log_file = self.logs_dir / f"activity_{date_str}.jsonl"
            self.current_audit_file = self.audit_dir / f"audit_{date_str}.json"
            
            # Initialize audit file
            if not self.current_audit_file.exists():
                self._init_audit_file()
        
        return self.current_log_file, self.current_audit_file

    def _init_audit_file(self):
        """Initialize daily audit file with header"""
        audit_data = {
            "date": self.current_date.isoformat(),
            "created_at": datetime.now().isoformat(),
            "events": [],
            "summary": {
                "total_events": 0,
                "by_type": {},
                "by_actor": {},
                "errors": 0
            }
        }
        
        with open(self.current_audit_file, 'w') as f:
            json.dump(audit_data, f, indent=2)

    def _generate_event_id(self) -> str:
        """Generate unique event ID"""
        self.event_counter += 1
        timestamp = datetime.now().isoformat()
        unique_str = f"{timestamp}-{self.event_counter}-{os.getpid()}"
        return hashlib.sha256(unique_str.encode()).hexdigest()[:16]

    def log_event(
        self,
        event_type: str,
        actor: str,
        action: str,
        target: str,
        parameters: Dict[str, Any] = None,
        result: str = "success",
        approval_status: str = "not_required",
        approved_by: str = None,
        duration_ms: int = None,
        error_message: str = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Log an audit event
        Returns event ID
        """
        with self.lock:
            event = AuditEvent(
                timestamp=datetime.now().isoformat(),
                event_id=self._generate_event_id(),
                event_type=event_type,
                actor=actor,
                action=action,
                target=target,
                parameters=parameters or {},
                result=result,
                approval_status=approval_status,
                approved_by=approved_by,
                duration_ms=duration_ms,
                error_message=error_message,
                metadata=metadata or {}
            )
            
            # Write to JSONL log (append-only)
            log_file, audit_file = self._get_log_files()
            
            try:
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(asdict(event)) + '\n')
            except Exception as e:
                self.logger.error(f"Failed to write to log file: {str(e)}")
            
            # Update audit file summary
            try:
                self._update_audit_summary(event)
            except Exception as e:
                self.logger.error(f"Failed to update audit summary: {str(e)}")
            
            # Update statistics
            self._update_stats(event)
            
            # Log to standard logger
            log_level = logging.ERROR if result == "error" else logging.INFO
            self.logger.log(
                log_level,
                f"[{event_type}] {actor} -> {action} on {target}: {result}"
            )
            
            return event.event_id

    def _update_audit_summary(self, event: AuditEvent):
        """Update daily audit file summary"""
        audit_file = self.current_audit_file
        
        if not audit_file.exists():
            return
        
        try:
            with open(audit_file, 'r') as f:
                audit_data = json.load(f)
            
            # Add event to list
            audit_data["events"].append(asdict(event))
            
            # Update summary
            audit_data["summary"]["total_events"] = len(audit_data["events"])
            
            # By type
            event_type = event.event_type
            audit_data["summary"]["by_type"][event_type] = \
                audit_data["summary"]["by_type"].get(event_type, 0) + 1
            
            # By actor
            actor = event.actor
            audit_data["summary"]["by_actor"][actor] = \
                audit_data["summary"]["by_actor"].get(actor, 0) + 1
            
            # Errors
            if event.result == "error":
                audit_data["summary"]["errors"] += 1
            
            # Write back
            with open(audit_file, 'w') as f:
                json.dump(audit_data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to update audit summary: {str(e)}")

    def _update_stats(self, event: AuditEvent):
        """Update in-memory statistics"""
        self.stats["total_events"] += 1
        
        event_type = event.event_type
        self.stats["events_by_type"][event_type] = \
            self.stats["events_by_type"].get(event_type, 0) + 1
        
        actor = event.actor
        self.stats["events_by_actor"][actor] = \
            self.stats["events_by_actor"].get(actor, 0) + 1
        
        if event.result == "error":
            self.stats["errors"] += 1

    def log_email_action(
        self,
        action: str,
        recipient: str,
        subject: str,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: str = None,
        duration_ms: int = None
    ):
        """Log email-related action"""
        return self.log_event(
            event_type="email",
            actor="ai_employee",
            action=action,
            target=recipient,
            parameters={"subject": subject},
            result=result,
            approval_status=approval_status,
            approved_by=approved_by,
            duration_ms=duration_ms
        )

    def log_whatsapp_action(
        self,
        action: str,
        contact: str,
        message_preview: str,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: str = None
    ):
        """Log WhatsApp-related action"""
        return self.log_event(
            event_type="whatsapp",
            actor="ai_employee",
            action=action,
            target=contact,
            parameters={"message_preview": message_preview[:100]},
            result=result,
            approval_status=approval_status,
            approved_by=approved_by
        )

    def log_invoice_action(
        self,
        action: str,
        client: str,
        amount: float,
        invoice_id: str = None,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: str = None
    ):
        """Log invoice-related action"""
        return self.log_event(
            event_type="invoice",
            actor="ai_employee",
            action=action,
            target=client,
            parameters={"amount": amount, "invoice_id": invoice_id},
            result=result,
            approval_status=approval_status,
            approved_by=approved_by
        )

    def log_social_media_action(
        self,
        platform: str,
        action: str,
        content_preview: str,
        post_id: str = None,
        result: str = "success"
    ):
        """Log social media action"""
        return self.log_event(
            event_type="social_media",
            actor="ai_employee",
            action=action,
            target=platform,
            parameters={"content_preview": content_preview[:100], "post_id": post_id},
            result=result,
            approval_status="approved",
            approved_by="auto"
        )

    def log_approval_action(
        self,
        approver: str,
        action_type: str,
        item_id: str,
        decision: str,
        item_details: Dict[str, Any] = None
    ):
        """Log approval/rejection action"""
        return self.log_event(
            event_type="approval",
            actor=approver,
            action=f"approval_{decision}",
            target=item_id,
            parameters={"action_type": action_type, "details": item_details or {}},
            result="success",
            approval_status="completed",
            approved_by=approver
        )

    def log_system_action(
        self,
        action: str,
        component: str,
        details: Dict[str, Any] = None,
        result: str = "success",
        error_message: str = None
    ):
        """Log system-level action"""
        return self.log_event(
            event_type="system",
            actor="system",
            action=action,
            target=component,
            parameters=details or {},
            result=result,
            error_message=error_message
        )

    def get_events(
        self,
        date: datetime = None,
        event_type: str = None,
        actor: str = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Query audit events"""
        if date is None:
            date = datetime.now()
        
        log_file = self.logs_dir / f"activity_{date.strftime('%Y-%m-%d')}.jsonl"
        
        if not log_file.exists():
            return []
        
        events = []
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        event = json.loads(line)
                        
                        # Apply filters
                        if event_type and event.get("event_type") != event_type:
                            continue
                        if actor and event.get("actor") != actor:
                            continue
                        
                        events.append(event)
                        
                        if len(events) >= limit:
                            break
        except Exception as e:
            self.logger.error(f"Failed to read events: {str(e)}")
        
        return events

    def get_daily_summary(self, date: datetime = None) -> Dict[str, Any]:
        """Get daily audit summary"""
        if date is None:
            date = datetime.now()
        
        audit_file = self.audit_dir / f"audit_{date.strftime('%Y-%m-%d')}.json"
        
        if not audit_file.exists():
            return {"error": "No audit data for this date"}
        
        try:
            with open(audit_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            return {"error": str(e)}

    def get_statistics(self) -> Dict[str, Any]:
        """Get audit statistics"""
        return {
            **self.stats,
            "timestamp": datetime.now().isoformat()
        }

    def cleanup_old_logs(self):
        """Remove logs older than retention period"""
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        for log_file in self.logs_dir.glob("activity_*.jsonl"):
            try:
                # Extract date from filename
                date_str = log_file.stem.replace("activity_", "")
                file_date = datetime.strptime(date_str, '%Y-%m-%d')
                
                if file_date < cutoff_date:
                    log_file.unlink()
                    self.logger.info(f"Deleted old log: {log_file}")
            except Exception as e:
                self.logger.error(f"Failed to process {log_file}: {str(e)}")
        
        for audit_file in self.audit_dir.glob("audit_*.json"):
            try:
                date_str = audit_file.stem.replace("audit_", "")
                file_date = datetime.strptime(date_str, '%Y-%m-%d')
                
                if file_date < cutoff_date:
                    audit_file.unlink()
                    self.logger.info(f"Deleted old audit: {audit_file}")
            except Exception as e:
                self.logger.error(f"Failed to process {audit_file}: {str(e)}")

    def export_audit_report(
        self,
        start_date: datetime,
        end_date: datetime,
        output_file: str = None
    ) -> str:
        """Export audit report for date range"""
        if output_file is None:
            output_file = self.audit_dir / f"audit_report_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.json"
        else:
            output_file = Path(output_file)
        
        all_events = []
        
        # Collect events from all days in range
        current_date = start_date
        while current_date <= end_date:
            events = self.get_events(date=current_date, limit=10000)
            all_events.extend(events)
            current_date += timedelta(days=1)
        
        # Generate report
        report = {
            "report_type": "audit_export",
            "generated_at": datetime.now().isoformat(),
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "summary": {
                "total_events": len(all_events),
                "by_type": {},
                "by_actor": {},
                "errors": sum(1 for e in all_events if e.get("result") == "error")
            },
            "events": all_events
        }
        
        # Calculate summary
        for event in all_events:
            event_type = event.get("event_type", "unknown")
            actor = event.get("actor", "unknown")
            
            report["summary"]["by_type"][event_type] = \
                report["summary"]["by_type"].get(event_type, 0) + 1
            report["summary"]["by_actor"][actor] = \
                report["summary"]["by_actor"].get(actor, 0) + 1
        
        # Write report
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info(f"Audit report exported to {output_file}")
        return str(output_file)


# Global instance
_audit_logger = None

def get_audit_logger(vault_path: str = None) -> AuditLogger:
    """Get or create global audit logger instance"""
    global _audit_logger
    
    if _audit_logger is None:
        if vault_path is None:
            vault_path = "./AI_Employee_Vault"
        _audit_logger = AuditLogger(vault_path)
    
    return _audit_logger


# Convenience functions
def log_email(action, recipient, subject, **kwargs):
    logger = get_audit_logger()
    return logger.log_email_action(action, recipient, subject, **kwargs)


def log_invoice(action, client, amount, **kwargs):
    logger = get_audit_logger()
    return logger.log_invoice_action(action, client, amount, **kwargs)


def log_social(platform, action, content, **kwargs):
    logger = get_audit_logger()
    return logger.log_social_media_action(platform, action, content, **kwargs)


def log_approval(approver, action_type, item_id, decision, **kwargs):
    logger = get_audit_logger()
    return logger.log_approval_action(approver, action_type, item_id, decision, **kwargs)


# Main entry point for testing
def main():
    """Test audit logging system"""
    vault_path = Path("./AI_Employee_Vault")
    logger = AuditLogger(str(vault_path))
    
    # Log some test events
    logger.log_email_action("send", "test@example.com", "Test Subject")
    logger.log_invoice_action("create", "Client A", 5000.0)
    logger.log_social_media_action("linkedin", "post", "Test post content")
    logger.log_approval_action("human", "email", "email_123", "approve")
    
    # Get statistics
    stats = logger.get_statistics()
    print(json.dumps(stats, indent=2))
    
    # Get daily summary
    summary = logger.get_daily_summary()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
