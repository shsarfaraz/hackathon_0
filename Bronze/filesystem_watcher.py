"""
File System Watcher for AI Employee
Monitors a drop folder and moves new files to the Needs_Action folder
"""

import time
import logging
from pathlib import Path
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class DropFolderHandler(FileSystemEventHandler):
    """Handles file system events in the monitored folder."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        
        # Create directories if they don't exist
        self.needs_action.mkdir(exist_ok=True)
        self.inbox.mkdir(exist_ok=True)
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.vault_path / 'watcher.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return
            
        source = Path(event.src_path)
        if source.suffix.lower() in ['.txt', '.pdf', '.docx', '.xlsx', '.jpg', '.png']:
            self.logger.info(f"New file detected: {source.name}")
            
            # Move to Inbox first
            dest = self.inbox / source.name
            shutil.move(source, dest)
            
            # Create metadata file in Needs_Action
            self.create_metadata(dest)
            
            self.logger.info(f"File {source.name} moved to Inbox and metadata created")

    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return
            
        source = Path(event.src_path)
        if source.suffix.lower() in ['.txt', '.pdf', '.docx', '.xlsx', '.jpg', '.png']:
            self.logger.info(f"Modified file detected: {source.name}")

    def create_metadata(self, source: Path):
        """Create a metadata file in Needs_Action folder."""
        # Create a markdown file with metadata in Needs_Action
        meta_filename = f"FILE_{source.stem}_needs_action.md"
        meta_path = self.needs_action / meta_filename
        
        meta_content = f"""---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size}
created: {time.strftime('%Y-%m-%dT%H:%M:%S')}
status: pending
priority: medium
---

# New File Received

A new file has been dropped for processing:

**Original Name:** {source.name}
**Size:** {source.stat().st_size} bytes
**Location:** {source.parent}
**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}

## Actions Required
- [ ] Review file content
- [ ] Determine appropriate action
- [ ] Process according to Company Handbook guidelines
- [ ] Move to Done when completed

## File Details
The file has been placed in the Inbox folder for your AI Employee to process.
"""
        
        meta_path.write_text(meta_content)
        self.logger.info(f"Metadata file created: {meta_filename}")


def main():
    """Main function to start the file system watcher."""
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python filesystem_watcher.py <drop_folder_path>")
        print("Example: python filesystem_watcher.py ./AI_Employee_Vault")
        return
    
    drop_folder = Path(sys.argv[1])
    vault_path = drop_folder  # The vault path is the same as the drop folder
    
    if not drop_folder.exists():
        print(f"Error: Drop folder {drop_folder} does not exist")
        return
    
    event_handler = DropFolderHandler(vault_path=str(vault_path))
    observer = Observer()
    observer.schedule(event_handler, str(drop_folder), recursive=False)
    
    print(f"Starting file system watcher for: {drop_folder}")
    print("Press Ctrl+C to stop the watcher")
    
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping file system watcher...")
    
    observer.join()
    print("File system watcher stopped.")


if __name__ == "__main__":
    main()