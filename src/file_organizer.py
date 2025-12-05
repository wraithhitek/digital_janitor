"""
File organization module for The Digital Janitor.

This module provides functionality to organize files by moving them to
appropriate category folders with collision detection and resolution.
"""

import logging
import shutil
import time
import re
from pathlib import Path
from typing import Optional

from src.file_categorizer import FileCategorizer, FileCategory

logger = logging.getLogger(__name__)


class FileOrganizer:
    """
    Handles file organization operations including moving files to category folders
    and resolving filename collisions.
    """
    
    # Maximum number of retry attempts for file operations
    MAX_RETRIES = 3
    # Delay between retry attempts in seconds
    RETRY_DELAY = 0.5
    
    def __init__(self, target_directory: Path):
        """
        Initialize the FileOrganizer.
        
        Args:
            target_directory: The directory where files will be organized
        """
        self.target_directory = Path(target_directory)
    
    def organize_file(self, file_path: Path) -> bool:
        """
        Categorize and move a file to its appropriate category folder.
        
        Args:
            file_path: Path to the file to organize
            
        Returns:
            True if the file was successfully organized, False otherwise
        """
        # Validate that the file still exists
        if not file_path.exists():
            logger.warning(f"File no longer exists: {file_path.name}")
            return False
        
        # Validate that it's actually a file
        if not file_path.is_file():
            logger.warning(f"Path is not a file: {file_path.name}")
            return False
        
        # Get the category for this file
        category = FileCategorizer.get_category(file_path)
        
        # Skip unknown files
        if category == FileCategory.UNKNOWN:
            logger.warning(f"Skipping file with unknown extension: {file_path.name}")
            return False
        
        # Ensure the category folder exists
        try:
            category_folder = self._ensure_category_folder_exists(category)
        except PermissionError as e:
            logger.error(f"Permission denied creating category folder for '{file_path.name}': {e}")
            return False
        except OSError as e:
            logger.error(f"Error creating category folder for '{file_path.name}': {e}")
            return False
        
        # Sanitize the filename to ensure it's valid
        sanitized_name = self._sanitize_filename(file_path.name)
        if sanitized_name != file_path.name:
            logger.warning(f"Filename sanitized: '{file_path.name}' -> '{sanitized_name}'")
        
        # Determine destination path
        destination = category_folder / sanitized_name
        
        # Resolve any collisions
        if destination.exists():
            destination = self._resolve_collision(destination)
            logger.info(f"Collision detected for '{file_path.name}', renamed to '{destination.name}'")
        
        # Move the file with retry logic
        return self._move_file_with_retry(file_path, destination, category)
    
    def _move_file_with_retry(self, source: Path, destination: Path, category: FileCategory) -> bool:
        """
        Move a file with retry logic for transient errors.
        
        Args:
            source: Source file path
            destination: Destination file path
            category: File category for logging
            
        Returns:
            True if the file was successfully moved, False otherwise
        """
        category_name = FileCategorizer.get_category_folder_name(category)
        
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                shutil.move(str(source), str(destination))
                logger.info(f"Moved '{source.name}' to {category_name}/")
                return True
                
            except PermissionError as e:
                logger.error(f"Permission denied when moving '{source.name}': {e}")
                logger.error(f"  Source: {source}")
                logger.error(f"  Destination: {destination}")
                return False
                
            except OSError as e:
                # Check for specific error conditions
                error_msg = str(e).lower()
                
                # Disk space issues
                if 'no space left' in error_msg or 'disk full' in error_msg:
                    logger.error(f"Insufficient disk space to move '{source.name}'")
                    logger.error(f"  Error details: {e}")
                    return False
                
                # File in use or locked (retry-able)
                if 'being used' in error_msg or 'locked' in error_msg or 'access' in error_msg:
                    if attempt < self.MAX_RETRIES:
                        logger.warning(f"File '{source.name}' may be in use, retrying (attempt {attempt}/{self.MAX_RETRIES})...")
                        time.sleep(self.RETRY_DELAY)
                        continue
                    else:
                        logger.error(f"Failed to move '{source.name}' after {self.MAX_RETRIES} attempts: file may be locked or in use")
                        return False
                
                # Other OS errors
                logger.error(f"OS error moving '{source.name}': {e}")
                logger.error(f"  Source: {source}")
                logger.error(f"  Destination: {destination}")
                return False
                
            except Exception as e:
                logger.error(f"Unexpected error organizing '{source.name}': {type(e).__name__}: {e}")
                logger.error(f"  Source: {source}")
                logger.error(f"  Destination: {destination}")
                return False
        
        # Should not reach here, but just in case
        return False
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize a filename by removing or replacing invalid characters.
        
        Removes characters that are invalid on Windows, macOS, or Linux filesystems.
        Preserves the file extension.
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename safe for all major filesystems
        """
        # Define invalid characters for filesystems
        # Windows: < > : " / \ | ? *
        # Also remove control characters (0-31) and DEL (127)
        invalid_chars = r'[<>:"/\\|?*\x00-\x1f\x7f]'
        
        # First, replace path separators to prevent Path from interpreting them
        # This must be done before using Path to split name and extension
        filename_no_separators = re.sub(r'[/\\]', '_', filename)
        
        # Handle special case where filename starts with dot (hidden file or extension-only)
        # e.g., ".txt" should become "unnamed_file.txt"
        if filename_no_separators.startswith('.') and '.' not in filename_no_separators[1:]:
            # This is either a hidden file with no extension or just an extension
            # Treat everything after the first dot as the extension
            extension = filename_no_separators
            name = ''
        else:
            # Split filename into name and extension normally
            path = Path(filename_no_separators)
            name = path.stem
            extension = path.suffix
        
        # Replace remaining invalid characters with underscore
        sanitized_name = re.sub(invalid_chars, '_', name)
        
        # Sanitize the extension as well (remove invalid chars but keep the dot)
        if extension:
            sanitized_extension = re.sub(invalid_chars, '_', extension)
        else:
            sanitized_extension = extension
        
        # Remove leading/trailing spaces and dots (problematic on Windows)
        sanitized_name = sanitized_name.strip('. ')
        
        # If the name is empty after sanitization, use a default
        if not sanitized_name:
            sanitized_name = 'unnamed_file'
        
        # Reconstruct the filename with extension
        return sanitized_name + sanitized_extension
    
    def _resolve_collision(self, destination: Path) -> Path:
        """
        Generate a unique filename by appending numeric suffixes.
        
        When a file with the same name already exists at the destination,
        this method appends a numeric suffix (_1, _2, _3, etc.) to create
        a unique filename while preserving the file extension.
        
        Args:
            destination: The original destination path that has a collision
            
        Returns:
            A new Path object with a unique filename
        """
        # Extract the stem (filename without extension) and suffix (extension)
        stem = destination.stem
        suffix = destination.suffix
        parent = destination.parent
        
        # Try incrementing numeric suffixes until we find a unique name
        counter = 1
        while True:
            new_name = f"{stem}_{counter}{suffix}"
            new_path = parent / new_name
            
            if not new_path.exists():
                return new_path
            
            counter += 1
    
    def _ensure_category_folder_exists(self, category: FileCategory) -> Path:
        """
        Create a category folder if it doesn't exist.
        
        Args:
            category: The FileCategory for which to ensure folder exists
            
        Returns:
            Path object representing the category folder
            
        Raises:
            PermissionError: If lacking permissions to create the folder
            OSError: If folder creation fails for other reasons
        """
        folder_name = FileCategorizer.get_category_folder_name(category)
        category_folder = self.target_directory / folder_name
        
        # Create the folder if it doesn't exist
        if not category_folder.exists():
            try:
                category_folder.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created category folder: {folder_name}/")
            except PermissionError as e:
                logger.error(f"Permission denied creating folder '{folder_name}': {e}")
                raise
            except OSError as e:
                logger.error(f"Error creating folder '{folder_name}': {e}")
                raise
        
        return category_folder
