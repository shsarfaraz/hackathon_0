"""
Health Monitor for Platinum Tier AI Employee
Monitors Cloud VM services and auto-recovers on failure
"""

import os
import sys
import time
import logging
import subprocess
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
import json

try:
    import psutil
except ImportError:
    psutil = None


class HealthMonitor:
    """
    Monitors Cloud VM health and auto-recovers failed services
    """
    
    def __init__(self, vault_path: str, config: Dict[str, Any] = None):
        """
        Initialize Health Monitor
        
        Args:
            vault_path: Path to AI Employee Vault
            config: Monitoring configuration
        """
        self.vault_path = Path(vault_path)
        self.config = config or self.get_default_config()
        
        # Set up logging
        self.logger = self.setup_logging()
        
        # Service definitions
        self.services = self.config.get('services', [])
        
        # Alert configuration
        self.alert_email = self.config.get('alert_email', '')
        self.alert_webhook = self.config.get('alert_webhook', '')
        
        self.logger.info("Health Monitor initialized")
    
    def setup_logging(self) -> logging.Logger:
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'health_monitor_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger('HealthMonitor')
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get default monitoring configuration"""
        return {
            'services': [
                {
                    'name': 'cloud_agent',
                    'type': 'process',
                    'pattern': 'cloud_agent.py',
                    'auto_restart': True
                },
                {
                    'name': 'vault_sync',
                    'type': 'process',
                    'pattern': 'vault_sync.py',
                    'auto_restart': True
                },
                {
                    'name': 'odoo',
                    'type': 'http',
                    'url': 'http://localhost:8069',
                    'auto_restart': True
                },
                {
                    'name': 'git_sync',
                    'type': 'cron',
                    'schedule': '*/5 * * * *',
                    'auto_restart': False
                },
                {
                    'name': 'nginx',
                    'type': 'systemd',
                    'service_name': 'nginx',
                    'auto_restart': True
                }
            ],
            'resources': {
                'cpu_threshold': 90,
                'memory_threshold': 90,
                'disk_threshold': 85
            },
            'alert_email': 'admin@example.com',
            'alert_webhook': ''
        }
    
    def check_all_services(self) -> Dict[str, Any]:
        """
        Check health of all services
        
        Returns:
            Health status dictionary
        """
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'services': {},
            'resources': {},
            'overall_health': True
        }
        
        # Check each service
        for service in self.services:
            service_name = service['name']
            is_healthy = self.check_service(service)
            
            health_status['services'][service_name] = {
                'healthy': is_healthy,
                'last_check': datetime.now().isoformat(),
                'config': service
            }
            
            if not is_healthy:
                health_status['overall_health'] = False
                self.logger.warning(f"Service {service_name} is unhealthy")
        
        # Check system resources
        if psutil:
            health_status['resources'] = self.check_resources()
        
        return health_status
    
    def check_service(self, service: Dict[str, Any]) -> bool:
        """
        Check health of a single service
        
        Args:
            service: Service configuration
            
        Returns:
            True if healthy
        """
        service_type = service.get('type', '')
        
        if service_type == 'process':
            return self.check_process(service)
        elif service_type == 'http':
            return self.check_http(service)
        elif service_type == 'systemd':
            return self.check_systemd(service)
        elif service_type == 'cron':
            return self.check_cron(service)
        
        return True
    
    def check_process(self, service: Dict[str, Any]) -> bool:
        """
        Check if process is running
        
        Args:
            service: Service config with 'pattern' key
            
        Returns:
            True if process is running
        """
        pattern = service.get('pattern', '')
        
        if not psutil:
            # Fallback: use pgrep
            try:
                result = subprocess.run(
                    ['pgrep', '-f', pattern],
                    capture_output=True
                )
                return result.returncode == 0
            except:
                return False
        
        # Use psutil to find process
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = ' '.join(proc.info.get('cmdline', []))
                if pattern in cmdline:
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return False
    
    def check_http(self, service: Dict[str, Any]) -> bool:
        """
        Check if HTTP service is responding
        
        Args:
            service: Service config with 'url' key
            
        Returns:
            True if HTTP service is responding
        """
        url = service.get('url', '')
        
        try:
            response = requests.get(url, timeout=10)
            return response.status_code < 500
        except requests.exceptions.RequestException:
            return False
    
    def check_systemd(self, service: Dict[str, Any]) -> bool:
        """
        Check if systemd service is active
        
        Args:
            service: Service config with 'service_name' key
            
        Returns:
            True if service is active
        """
        service_name = service.get('service_name', '')
        
        try:
            result = subprocess.run(
                ['systemctl', 'is-active', service_name],
                capture_output=True,
                text=True
            )
            return result.stdout.strip() == 'active'
        except Exception:
            return False
    
    def check_cron(self, service: Dict[str, Any]) -> bool:
        """
        Check if cron job is scheduled
        
        Args:
            service: Service config with 'schedule' key
            
        Returns:
            True (assume cron is configured)
        """
        # For now, assume cron is configured
        # Could check crontab for entry
        return True
    
    def check_resources(self) -> Dict[str, Any]:
        """
        Check system resources
        
        Returns:
            Resource usage dictionary
        """
        thresholds = self.config.get('resources', {})
        
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu_percent': cpu_percent,
            'cpu_healthy': cpu_percent < thresholds.get('cpu_threshold', 90),
            'memory_percent': memory.percent,
            'memory_healthy': memory.percent < thresholds.get('memory_threshold', 90),
            'disk_percent': disk.percent,
            'disk_healthy': disk.percent < thresholds.get('disk_threshold', 85)
        }
    
    def restart_service(self, service: Dict[str, Any]) -> bool:
        """
        Restart a failed service
        
        Args:
            service: Service configuration
            
        Returns:
            True if restart successful
        """
        service_name = service.get('name', '')
        service_type = service.get('type', '')
        
        self.logger.info(f"Restarting service: {service_name}")
        
        try:
            if service_type == 'process':
                return self.restart_process(service)
            elif service_type == 'systemd':
                return self.restart_systemd(service)
            elif service_type == 'http':
                # For HTTP services, restart the underlying process
                return self.restart_process(service)
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to restart {service_name}: {str(e)}")
            return False
    
    def restart_process(self, service: Dict[str, Any]) -> bool:
        """Restart a process"""
        pattern = service.get('pattern', '')
        
        # Kill existing process
        subprocess.run(['pkill', '-f', pattern])
        
        time.sleep(2)  # Wait for process to stop
        
        # Start new process (assumes script is in vault path)
        script_path = self.vault_path / pattern
        if script_path.exists():
            subprocess.Popen(
                ['python3', str(script_path)],
                cwd=str(self.vault_path)
            )
            self.logger.info(f"Started {pattern}")
            return True
        
        return False
    
    def restart_systemd(self, service: Dict[str, Any]) -> bool:
        """Restart a systemd service"""
        service_name = service.get('service_name', '')
        
        try:
            result = subprocess.run(
                ['systemctl', 'restart', service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Restarted systemd service: {service_name}")
                return True
            else:
                self.logger.error(f"Failed to restart {service_name}: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to restart {service_name}: {str(e)}")
            return False
    
    def send_alert(self, message: str, severity: str = 'warning'):
        """
        Send alert to configured channels
        
        Args:
            message: Alert message
            severity: 'info', 'warning', 'error', 'critical'
        """
        self.logger.warning(f"ALERT [{severity}]: {message}")
        
        # Send email alert
        if self.alert_email:
            self.send_email_alert(message, severity)
        
        # Send webhook alert
        if self.alert_webhook:
            self.send_webhook_alert(message, severity)
    
    def send_email_alert(self, message: str, severity: str):
        """Send email alert"""
        # Implementation would use email MCP or SMTP
        self.logger.info(f"Email alert would be sent to {self.alert_email}")
    
    def send_webhook_alert(self, message: str, severity: str):
        """Send webhook alert (e.g., to Slack, Discord)"""
        try:
            payload = {
                'text': f"[{severity.upper()}] {message}",
                'timestamp': datetime.now().isoformat()
            }
            
            requests.post(self.alert_webhook, json=payload, timeout=10)
            
        except Exception as e:
            self.logger.error(f"Failed to send webhook alert: {str(e)}")
    
    def auto_recover(self, health_status: Dict[str, Any]):
        """
        Attempt auto-recovery for failed services
        
        Args:
            health_status: Health status dictionary
        """
        for service_name, service_status in health_status.get('services', {}).items():
            if not service_status.get('healthy', True):
                service_config = service_status.get('config', {})
                
                if service_config.get('auto_restart', False):
                    self.logger.info(f"Attempting auto-recovery for {service_name}")
                    
                    success = self.restart_service(service_config)
                    
                    if success:
                        self.send_alert(f"Service {service_name} auto-recovered", 'info')
                    else:
                        self.send_alert(f"Service {service_name} auto-recovery failed", 'error')
    
    def run(self):
        """
        Main monitoring loop
        """
        self.logger.info("Starting Health Monitor run loop")
        
        check_interval = self.config.get('check_interval_seconds', 300)  # 5 minutes
        
        while True:
            try:
                # Check all services
                health_status = self.check_all_services()
                
                # Log health status
                self.logger.info(f"Health Status: {json.dumps(health_status, indent=2)}")
                
                # Auto-recover if needed
                if not health_status.get('overall_health', True):
                    self.auto_recover(health_status)
                
                # Check resources
                resources = health_status.get('resources', {})
                if resources:
                    if not resources.get('cpu_healthy', True):
                        self.send_alert(f"High CPU usage: {resources.get('cpu_percent')}%", 'warning')
                    if not resources.get('memory_healthy', True):
                        self.send_alert(f"High memory usage: {resources.get('memory_percent')}%", 'warning')
                    if not resources.get('disk_healthy', True):
                        self.send_alert(f"High disk usage: {resources.get('disk_percent')}%", 'warning')
                
                # Wait before next check
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                self.logger.info("Health Monitor stopping (keyboard interrupt)")
                break
            except Exception as e:
                self.logger.error(f"Health Monitor error: {str(e)}")
                time.sleep(check_interval)


# Main entry point
def main():
    """Start Health Monitor"""
    vault_path = Path('./AI_Employee_Vault')
    
    # Load config from file if exists
    config_path = Path('health_monitor_config.yaml')
    config = {}
    
    if config_path.exists():
        try:
            import yaml
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
        except Exception as e:
            print(f"Warning: Failed to load config: {str(e)}")
    
    monitor = HealthMonitor(str(vault_path), config)
    monitor.run()


if __name__ == '__main__':
    main()
