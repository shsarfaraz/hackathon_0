"""
Base Watcher Module for AI Employee
Provides a template for all watcher implementations
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher implementations
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        
        # Set up logging
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f'watcher_{self.__class__.__name__.lower()}_{time.strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Create Needs_Action directory if it doesn't exist
        self.needs_action.mkdir(exist_ok=True)

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Abstract method to check for new updates/items
        Must be implemented by subclasses
        Returns a list of new items to process
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Abstract method to create an action file in the Needs_Action folder
        Must be implemented by subclasses
        Returns the path to the created file
        """
        pass

    def run(self):
        """
        Main run loop for the watcher
        Continuously checks for updates at the specified interval
        """
        self.logger.info(f'Starting {self.__class__.__name__}')

        while True:
            try:
                items = self.check_for_updates()

                for item in items:
                    try:
                        self.create_action_file(item)
                    except UnicodeEncodeError as ue:
                        # Skip files with unicode issues but continue processing
                        self.logger.warning(f'Unicode error creating file for item, skipping: {str(ue)}')
                        continue

                if items:
                    self.logger.info(f'Processed {len(items)} new items')

                time.sleep(self.check_interval)

            except KeyboardInterrupt:
                self.logger.info(f'Stopping {self.__class__.__name__} due to keyboard interrupt')
                break
            except Exception as e:
                # Handle unicode errors in logging by encoding safely
                try:
                    self.logger.error(f'Error in {self.__class__.__name__}: {str(e)}')
                except UnicodeEncodeError:
                    # Fallback to ASCII-safe error message
                    self.logger.error(f'Error in {self.__class__.__name__}: {type(e).__name__}')
                time.sleep(self.check_interval)  # Wait before retrying