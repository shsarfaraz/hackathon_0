"""
Vault Sync Manager for Platinum Tier AI Employee
Handles Git/Syncthing synchronization between Cloud and Local

Phase 1: Git-based sync
Phase 2: A2A messaging upgrade
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import json


class VaultSyncManager:
    """
    Manages vault synchronization between Cloud and Local agents
    """
    
    def __init__(self, vault_path: str, sync_method: str = 'git', agent_type: str = 'cloud'):
        """
        Initialize Vault Sync Manager
        
        Args:
            vault_path: Path to AI Employee Vault
            sync_method: Either 'git' or 'syncthing'
            agent_type: Either 'cloud' or 'local'
        """
        self.vault_path = Path(vault_path)
        self.sync_method = sync_method.lower()
        self.agent_type = agent_type.lower()
        
        if self.sync_method not in ['git', 'syncthing']:
            raise ValueError("sync_method must be 'git' or 'syncthing'")
        
        if self.agent_type not in ['cloud', 'local']:
            raise ValueError("agent_type must be 'cloud' or 'local'")
        
        # Set up logging
        self.logger = self.setup_logging()
        
        # Git configuration
        self.git_remote = os.getenv('GIT_REMOTE', 'origin')
        self.git_branch = os.getenv('GIT_BRANCH', 'main')
        
        self.logger.info(f"VaultSyncManager initialized ({sync_method}, {agent_type})")
    
    def setup_logging(self) -> logging.Logger:
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f'vault_sync_{self.agent_type}_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(f'VaultSync.{self.agent_type}')
    
    def sync_push(self) -> bool:
        """
        Push changes to remote
        
        Returns:
            True if successful, False otherwise
        """
        if self.sync_method == 'git':
            return self.git_push()
        elif self.sync_method == 'syncthing':
            # Syncthing auto-syncs, just trigger refresh
            return self.syncthing_refresh()
        
        return False
    
    def sync_pull(self) -> bool:
        """
        Pull changes from remote
        
        Returns:
            True if successful, False otherwise
        """
        if self.sync_method == 'git':
            return self.git_pull()
        elif self.sync_method == 'syncthing':
            # Syncthing auto-syncs, just check status
            return self.syncthing_status()
        
        return False
    
    def git_push(self) -> bool:
        """
        Git push to remote
        
        Returns:
            True if successful
        """
        try:
            self.logger.info("Git push starting...")
            
            # Change to vault directory
            os.chdir(self.vault_path)
            
            # Check if git repo exists
            if not (self.vault_path / '.git').exists():
                self.logger.warning("Not a git repository, initializing...")
                self.git_init()
            
            # Add all changes
            result = subprocess.run(
                ['git', 'add', '.'],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"Git add failed: {result.stderr}")
                return False
            
            # Check if there are changes to commit
            status_result = subprocess.run(
                ['git', 'status', '--porcelain'],
                capture_output=True,
                text=True
            )
            
            if not status_result.stdout.strip():
                self.logger.info("No changes to commit")
                return True
            
            # Commit changes
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            commit_message = f"{self.agent_type.title()} Agent: Auto-sync {timestamp}"
            
            result = subprocess.run(
                ['git', 'commit', '-m', commit_message],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"Git commit failed: {result.stderr}")
                return False
            
            # Push to remote
            result = subprocess.run(
                ['git', 'push', self.git_remote, self.git_branch],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"Git push failed: {result.stderr}")
                # Might need to pull first
                self.logger.info("Attempting to pull before push...")
                self.git_pull()
                
                # Try push again
                result = subprocess.run(
                    ['git', 'push', self.git_remote, self.git_branch],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    self.logger.error(f"Git push failed after pull: {result.stderr}")
                    return False
            
            self.logger.info(f"Git push successful: {result.stdout}")
            return True
            
        except Exception as e:
            self.logger.error(f"Git push error: {str(e)}")
            return False
    
    def git_pull(self) -> bool:
        """
        Git pull from remote
        
        Returns:
            True if successful
        """
        try:
            self.logger.info("Git pull starting...")
            
            # Change to vault directory
            os.chdir(self.vault_path)
            
            # Check if git repo exists
            if not (self.vault_path / '.git').exists():
                self.logger.warning("Not a git repository, cannot pull")
                return False
            
            # Pull from remote
            result = subprocess.run(
                ['git', 'pull', self.git_remote, self.git_branch],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"Git pull failed: {result.stderr}")
                return False
            
            self.logger.info(f"Git pull successful: {result.stdout}")
            return True
            
        except Exception as e:
            self.logger.error(f"Git pull error: {str(e)}")
            return False
    
    def git_init(self):
        """Initialize git repository"""
        try:
            os.chdir(self.vault_path)
            
            subprocess.run(['git', 'init'], check=True)
            subprocess.run(['git', 'config', 'user.name', f'{self.agent_type.title()} Agent'], check=True)
            subprocess.run(['git', 'config', 'user.email', f'{self.agent_type}@ai-employee.local'], check=True)
            
            self.logger.info("Git repository initialized")
            
        except Exception as e:
            self.logger.error(f"Git init error: {str(e)}")
    
    def syncthing_refresh(self) -> bool:
        """
        Trigger Syncthing refresh
        
        Returns:
            True (Syncthing auto-syncs)
        """
        self.logger.info("Syncthing refresh (auto-sync enabled)")
        return True
    
    def syncthing_status(self) -> bool:
        """
        Check Syncthing sync status
        
        Returns:
            True if synced
        """
        self.logger.info("Syncthing status check (auto-sync enabled)")
        return True
    
    def get_sync_status(self) -> Dict[str, Any]:
        """
        Get sync status
        
        Returns:
            Sync status dictionary
        """
        status = {
            'method': self.sync_method,
            'agent_type': self.agent_type,
            'vault_path': str(self.vault_path),
            'timestamp': datetime.now().isoformat()
        }
        
        if self.sync_method == 'git':
            status['git_status'] = self.get_git_status()
        elif self.sync_method == 'syncthing':
            status['syncthing_status'] = 'auto-sync'
        
        return status
    
    def get_git_status(self) -> Dict[str, Any]:
        """Get git status"""
        try:
            os.chdir(self.vault_path)
            
            # Get current branch
            branch_result = subprocess.run(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                capture_output=True,
                text=True
            )
            
            # Get last commit
            commit_result = subprocess.run(
                ['git', 'log', '-1', '--format=%H %s'],
                capture_output=True,
                text=True
            )
            
            # Get remote
            remote_result = subprocess.run(
                ['git', 'remote', 'get-url', self.git_remote],
                capture_output=True,
                text=True
            )
            
            return {
                'branch': branch_result.stdout.strip() if branch_result.returncode == 0 else 'unknown',
                'last_commit': commit_result.stdout.strip() if commit_result.returncode == 0 else 'unknown',
                'remote': remote_result.stdout.strip() if remote_result.returncode == 0 else 'unknown',
                'is_git_repo': (self.vault_path / '.git').exists()
            }
            
        except Exception as e:
            self.logger.error(f"Git status error: {str(e)}")
            return {'error': str(e)}
    
    def setup_git_ignore(self):
        """
        Setup .gitignore for vault
        Prevents secrets from being committed
        """
        gitignore_content = """# Secrets - NEVER commit these
.env
*_credentials.json
*_token.json
*_config.json
*.key
*.pem

# Session files - NEVER commit these
whatsapp_session/
linkedin_session/
browser_session/

# Banking - NEVER commit these
banking_*/
payment_*/

# Logs (keep recent, ignore old)
Logs/*.log
Logs/*.log.*

# OS files
.DS_Store
Thumbs.db
desktop.ini

# Editor files
.vscode/
.idea/
*.swp
*.swo
*~

# Temporary files
*.tmp
*.bak
"""
        
        gitignore_path = self.vault_path / '.gitignore'
        
        try:
            with open(gitignore_path, 'w') as f:
                f.write(gitignore_content)
            
            self.logger.info(f".gitignore created at {gitignore_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to create .gitignore: {str(e)}")
    
    def run(self):
        """
        Main sync loop
        """
        self.logger.info(f"Starting {self.sync_method} sync loop ({self.agent_type})")
        
        # Setup gitignore on first run
        if self.sync_method == 'git':
            self.setup_git_ignore()
        
        sync_interval = 300  # 5 minutes
        
        while True:
            try:
                # Push changes
                self.sync_push()
                
                # Pull changes
                self.sync_pull()
                
                # Log status
                status = self.get_sync_status()
                self.logger.info(f"Sync status: {json.dumps(status, indent=2)}")
                
                # Wait before next cycle
                time.sleep(sync_interval)
                
            except KeyboardInterrupt:
                self.logger.info("Sync manager stopping (keyboard interrupt)")
                break
            except Exception as e:
                self.logger.error(f"Sync loop error: {str(e)}")
                time.sleep(sync_interval)


# Import time for run loop
import time


# Main entry point
def main():
    """Start Vault Sync Manager"""
    vault_path = Path('./AI_Employee_Vault')
    
    # Determine agent type from environment
    agent_type = os.getenv('AGENT_TYPE', 'cloud')
    sync_method = os.getenv('SYNC_METHOD', 'git')
    
    manager = VaultSyncManager(str(vault_path), sync_method, agent_type)
    manager.run()


if __name__ == '__main__':
    main()
