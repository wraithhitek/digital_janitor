"""
Directory scanning module for The Digital Janitor.

This module provides functionality to scan a directory and organize
all files found at the root level.
"""

import logging
from pathlib import Path
from src.file_organizer import FileOrganizer

logger = logging.getLogger(__name__)


class DirectoryScanner:
    """
    Scans a directory and organizes files using a FileOrganizer.
    
    Processes only files at the root level of the target directory,
    skipping subdirectories.
    """
    
    def __init__(self, organizer: FileOrganizer):
        """
        Initialize the DirectoryScanner.
        
        Args:
            organizer: FileOrganizer instance to use for organizing files
        """
        self.organizer = organizer
    
    def scan_and_organize(self, target_directory: Path) -> int:
        """
        Scan the target directory and organize all root-level files.
        
        Iterates through all items in the target directory, filters to
        process only files (not directories), and organizes each file
        using the FileOrganizer.
        
        Args:
            target_directory: Path to the directory to scan
            
        Returns:
            Count of files that were successfully processed
        """
        target_path = Path(target_directory)
        processed_count = 0
        total_files = 0
        
        logger.info(f"Scanning directory: {target_path}")
        
        try:
            # Iterate through all items in the directory
            for item in target_path.iterdir():
                try:
                    # Process only files, skip directories
                    if item.is_file():
                        total_files += 1
                        # Attempt to organize the file
                        if self.organizer.organize_file(item):
                            processed_count += 1
                except PermissionError as e:
                    logger.error(f"Permission denied accessing '{item.name}': {e}")
                    total_files += 1  # Count it even if we can't process it
                except OSError as e:
                    logger.error(f"Error accessing '{item.name}': {e}")
                    total_files += 1
                except Exception as e:
                    logger.error(f"Unexpected error processing '{item.name}': {type(e).__name__}: {e}")
                    total_files += 1
        
        except PermissionError as e:
            logger.error(f"Permission denied scanning directory '{target_path}': {e}")
            logger.error("Cannot access directory contents")
            return 0
        except OSError as e:
            logger.error(f"Error scanning directory '{target_path}': {e}")
            return 0
        except Exception as e:
            logger.error(f"Unexpected error during scan: {type(e).__name__}: {e}")
            return 0
        
        logger.info(f"Scan complete: {processed_count} of {total_files} files organized")
        
        return processed_count
