"""
File categorization module for The Digital Janitor.

This module provides functionality to categorize files based on their extensions
and map them to appropriate category folders.
"""

from enum import Enum
from pathlib import Path
from typing import Dict, List


class FileCategory(Enum):
    """Enumeration of supported file categories."""
    IMAGES = "images"
    DOCUMENTS = "documents"
    INSTALLERS = "installers"
    ARCHIVES = "archives"
    MEDIA = "media"
    UNKNOWN = "unknown"


class FileCategorizer:
    """
    Handles file categorization based on file extensions.
    
    Maps file extensions to categories and provides methods to determine
    the appropriate category folder for a given file.
    """
    
    # Mapping from categories to their associated file extensions
    CATEGORY_MAP: Dict[FileCategory, List[str]] = {
        FileCategory.IMAGES: ['.jpg', '.png', '.gif', '.svg'],
        FileCategory.DOCUMENTS: ['.pdf', '.docx', '.txt', '.xlsx', '.pptx'],
        FileCategory.INSTALLERS: ['.exe', '.dmg', '.msi', '.pkg', '.iso'],
        FileCategory.ARCHIVES: ['.zip', '.rar', '.7z', '.tar'],
        FileCategory.MEDIA: ['.mp4', '.mp3', '.wav', '.mov']
    }
    
    @staticmethod
    def get_category(file_path: Path) -> FileCategory:
        """
        Determine the category of a file based on its extension.
        
        Args:
            file_path: Path object representing the file
            
        Returns:
            FileCategory enum value representing the file's category
            
        Note:
            Extension matching is case-insensitive.
        """
        # Get the file extension in lowercase for case-insensitive matching
        extension = file_path.suffix.lower()
        
        # Search through the category map to find matching extension
        for category, extensions in FileCategorizer.CATEGORY_MAP.items():
            if extension in extensions:
                return category
        
        # Return UNKNOWN if no matching category found
        return FileCategory.UNKNOWN
    
    @staticmethod
    def get_category_folder_name(category: FileCategory) -> str:
        """
        Get the folder name for a given category.
        
        Args:
            category: FileCategory enum value
            
        Returns:
            String representing the folder name (e.g., "Images", "Documents")
        """
        # Map categories to their display folder names
        folder_names = {
            FileCategory.IMAGES: "Images",
            FileCategory.DOCUMENTS: "Documents",
            FileCategory.INSTALLERS: "Installers",
            FileCategory.ARCHIVES: "Archives",
            FileCategory.MEDIA: "Media",
            FileCategory.UNKNOWN: "Unknown"
        }
        
        return folder_names.get(category, "Unknown")
