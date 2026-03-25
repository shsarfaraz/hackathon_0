"""
Claim Manager for Platinum Tier AI Employee
Implements claim-by-move rule to prevent double-work between Cloud and Local agents

Claim-by-Move Rule:
1. First agent to move an item from /Needs_Action/ to /In_Progress/<agent>/ owns it
2. Other agents must ignore items in /In_Progress/<other_agent>/
3. Timeout rule: If item stays in /In_Progress/<agent>/ for >24 hours, other agent can reclaim
"""

import os
import shutil
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import json


class ClaimManager:
    """
    Manages task claiming between Cloud and Local agents
    Prevents double-work through file system-based coordination
    """
    
    AGENT_CLOUD = 'cloud'
    AGENT_LOCAL = 'local'
    
    def __init__(self, vault_path: str, agent_type: str):
        """
        Initialize Claim Manager
        
        Args:
            vault_path: Path to AI Employee Vault
            agent_type: Either 'cloud' or 'local'
        """
        self.vault_path = Path(vault_path)
        self.agent_type = agent_type.lower()
        
        if self.agent_type not in [self.AGENT_CLOUD, self.AGENT_LOCAL]:
            raise ValueError(f"agent_type must be '{self.AGENT_CLOUD}' or '{self.AGENT_LOCAL}'")
        
        # Define directories
        self.needs_action_dir = self.vault_path / 'Needs_Action'
        self.in_progress_dir = self.vault_path / 'In_Progress'
        self.done_dir = self.vault_path / 'Done'
        
        # Agent-specific in-progress directories
        self.cloud_in_progress = self.in_progress_dir / 'Cloud'
        self.local_in_progress = self.in_progress_dir / 'Local'
        self.my_in_progress = self.cloud_in_progress if self.agent_type == self.AGENT_CLOUD else self.local_in_progress
        self.other_in_progress = self.local_in_progress if self.agent_type == self.AGENT_CLOUD else self.cloud_in_progress
        
        # Timeout for claims (24 hours)
        self.claim_timeout_hours = 24
        
        # Set up logging
        self.setup_logging()
        
        # Ensure directories exist
        self.ensure_directories()
        
        self.logger.info(f"ClaimManager initialized for {self.agent_type} agent")
    
    def setup_logging(self):
        """Set up logging"""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f'claim_manager_{self.agent_type}_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(f'ClaimManager.{self.agent_type}')
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        dirs_to_create = [
            self.needs_action_dir,
            self.in_progress_dir,
            self.cloud_in_progress,
            self.local_in_progress,
            self.done_dir
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(exist_ok=True, parents=True)
    
    def claim_task(self, file_path: Path) -> Optional[Path]:
        """
        Claim a task by moving it to agent's In_Progress directory
        
        Args:
            file_path: Path to file in Needs_Action
            
        Returns:
            New path in In_Progress if successful, None if already claimed
        """
        if not file_path.exists():
            self.logger.warning(f"File does not exist: {file_path}")
            return None
        
        # Check if file is in Needs_Action
        try:
            file_path.relative_to(self.needs_action_dir)
        except ValueError:
            self.logger.error(f"File {file_path} is not in Needs_Action directory")
            return None
        
        # Check if already claimed by other agent
        if self.is_claimed_by_other(file_path):
            self.logger.info(f"Task {file_path.name} already claimed by other agent")
            return None
        
        # Move file to agent's In_Progress
        new_path = self.my_in_progress / file_path.name
        
        try:
            shutil.move(str(file_path), str(new_path))
            
            # Create claim metadata
            self._create_claim_metadata(new_path)
            
            self.logger.info(f"Task {file_path.name} claimed by {self.agent_type} agent")
            return new_path
            
        except Exception as e:
            self.logger.error(f"Failed to claim task {file_path.name}: {str(e)}")
            return None
    
    def is_claimed_by_other(self, file_path: Path) -> bool:
        """
        Check if file is claimed by other agent
        
        Args:
            file_path: Path to file to check
            
        Returns:
            True if claimed by other agent, False otherwise
        """
        # Check if file is in other agent's In_Progress
        try:
            file_path.relative_to(self.other_in_progress)
            return True
        except ValueError:
            pass
        
        # Check if file exists in other agent's In_Progress with same name
        other_agent_file = self.other_in_progress / file_path.name
        return other_agent_file.exists()
    
    def _create_claim_metadata(self, file_path: Path):
        """Create metadata file for claimed task"""
        metadata = {
            'claimed_by': self.agent_type,
            'claimed_at': datetime.now().isoformat(),
            'original_path': str(file_path),
            'timeout_hours': self.claim_timeout_hours
        }
        
        metadata_path = file_path.with_suffix('.claim.json')
        
        try:
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to create claim metadata: {str(e)}")
    
    def get_claim_metadata(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Get claim metadata for a file
        
        Args:
            file_path: Path to file
            
        Returns:
            Claim metadata dict or None
        """
        metadata_path = file_path.with_suffix('.claim.json')
        
        if not metadata_path.exists():
            return None
        
        try:
            with open(metadata_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to read claim metadata: {str(e)}")
            return None
    
    def can_reclaim(self, file_path: Path) -> bool:
        """
        Check if a task can be reclaimed (timeout expired)
        
        Args:
            file_path: Path to file in other agent's In_Progress
            
        Returns:
            True if can reclaim, False otherwise
        """
        metadata = self.get_claim_metadata(file_path)
        
        if not metadata:
            # No metadata, assume can reclaim
            return True
        
        claimed_at = datetime.fromisoformat(metadata['claimed_at'])
        timeout = timedelta(hours=metadata.get('timeout_hours', self.claim_timeout_hours))
        
        if datetime.now() - claimed_at > timeout:
            self.logger.info(f"Task {file_path.name} claim timeout expired, can reclaim")
            return True
        
        return False
    
    def reclaim_task(self, file_path: Path) -> Optional[Path]:
        """
        Reclaim a task from other agent (after timeout)
        
        Args:
            file_path: Path to file in other agent's In_Progress
            
        Returns:
            New path in my In_Progress if successful, None otherwise
        """
        if not self.can_reclaim(file_path):
            self.logger.warning(f"Task {file_path.name} cannot be reclaimed yet (timeout not expired)")
            return None
        
        # Move file to my In_Progress
        new_path = self.my_in_progress / file_path.name
        
        try:
            shutil.move(str(file_path), str(new_path))
            
            # Update claim metadata
            self._create_claim_metadata(new_path)
            
            # Delete old metadata
            old_metadata = file_path.with_suffix('.claim.json')
            if old_metadata.exists():
                old_metadata.unlink()
            
            self.logger.info(f"Task {file_path.name} reclaimed by {self.agent_type} agent")
            return new_path
            
        except Exception as e:
            self.logger.error(f"Failed to reclaim task {file_path.name}: {str(e)}")
            return None
    
    def release_task(self, file_path: Path, success: bool = True) -> Optional[Path]:
        """
        Release a claimed task (move to Done or back to Needs_Action)
        
        Args:
            file_path: Path to file in my In_Progress
            success: If True, move to Done; if False, move back to Needs_Action
            
        Returns:
            New path if successful, None otherwise
        """
        if not file_path.exists():
            self.logger.warning(f"File does not exist: {file_path}")
            return None
        
        # Check if file is in my In_Progress
        try:
            file_path.relative_to(self.my_in_progress)
        except ValueError:
            self.logger.error(f"File {file_path} is not in my In_Progress directory")
            return None
        
        # Determine destination
        if success:
            dest_dir = self.done_dir
        else:
            dest_dir = self.needs_action_dir
        
        new_path = dest_dir / file_path.name
        
        try:
            shutil.move(str(file_path), str(new_path))
            
            # Delete claim metadata
            metadata_path = file_path.with_suffix('.claim.json')
            if metadata_path.exists():
                metadata_path.unlink()
            
            self.logger.info(f"Task {file_path.name} released to {'Done' if success else 'Needs_Action'}")
            return new_path
            
        except Exception as e:
            self.logger.error(f"Failed to release task {file_path.name}: {str(e)}")
            return None
    
    def list_available_tasks(self) -> list:
        """
        List all available tasks in Needs_Action (not claimed by other agent)
        
        Returns:
            List of file paths
        """
        available = []
        
        if not self.needs_action_dir.exists():
            return available
        
        for file_path in self.needs_action_dir.glob('*.md'):
            if not self.is_claimed_by_other(file_path):
                available.append(file_path)
        
        return available
    
    def list_my_claims(self) -> list:
        """
        List all tasks currently claimed by this agent
        
        Returns:
            List of file paths
        """
        claims = []
        
        if not self.my_in_progress.exists():
            return claims
        
        for file_path in self.my_in_progress.glob('*.md'):
            claims.append(file_path)
        
        return claims
    
    def get_claim_age(self, file_path: Path) -> Optional[timedelta]:
        """
        Get age of a claim
        
        Args:
            file_path: Path to claimed file
            
        Returns:
            timedelta since claim or None
        """
        metadata = self.get_claim_metadata(file_path)
        
        if not metadata:
            return None
        
        claimed_at = datetime.fromisoformat(metadata['claimed_at'])
        return datetime.now() - claimed_at
    
    def get_status_report(self) -> Dict[str, Any]:
        """
        Get status report of all claims
        
        Returns:
            Dict with claim statistics
        """
        my_claims = self.list_my_claims()
        other_claims = list(self.other_in_progress.glob('*.md')) if self.other_in_progress.exists() else []
        available = self.list_available_tasks()
        
        # Calculate average claim age
        avg_age_hours = 0
        if my_claims:
            total_age = sum(self.get_claim_age(f).total_seconds() for f in my_claims if self.get_claim_age(f))
            avg_age_hours = total_age / len(my_claims) / 3600 if total_age else 0
        
        return {
            'agent_type': self.agent_type,
            'my_claims': len(my_claims),
            'other_claims': len(other_claims),
            'available_tasks': len(available),
            'average_claim_age_hours': round(avg_age_hours, 2),
            'timestamp': datetime.now().isoformat()
        }


# Main entry point for testing
def main():
    """Test Claim Manager"""
    vault_path = Path('./AI_Employee_Vault')
    
    # Test Cloud agent
    cloud_manager = ClaimManager(str(vault_path), ClaimManager.AGENT_CLOUD)
    print(f"Cloud Agent Status: {cloud_manager.get_status_report()}")
    
    # Test Local agent
    local_manager = ClaimManager(str(vault_path), ClaimManager.AGENT_LOCAL)
    print(f"Local Agent Status: {local_manager.get_status_report()}")


if __name__ == '__main__':
    main()
