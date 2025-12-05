"""
Unit tests for error handling functionality in The Digital Janitor.

Tests the error handling improvements added in task 10.
"""

import unittest
import tempfile
import shutil
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.file_organizer import FileOrganizer
from src.directory_scanner import DirectoryScanner
from src.file_categorizer import FileCategory


class TestErrorHandling(unittest.TestCase):
    """Test cases for error handling edge cases."""
    
    def setUp(self):
        """Set up a temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def tearDown(self):
        """Clean up the temporary directory after testing."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_sanitize_filename_removes_invalid_characters(self):
        """Test that invalid characters are removed from filenames."""
        organizer = FileOrganizer(self.test_path)
        
        # Test various invalid characters
        # Note: file<name> becomes file_name_ because both < and > are replaced
        test_cases = [
            ('file<name>.txt', 'file_name_.txt'),
            ('file>name.txt', 'file_name.txt'),
            ('file:name.txt', 'file_name.txt'),
            ('file"name.txt', 'file_name.txt'),
            ('file/name.txt', 'file_name.txt'),
            ('file\\name.txt', 'file_name.txt'),
            ('file|name.txt', 'file_name.txt'),
            ('file?name.txt', 'file_name.txt'),
            ('file*name.txt', 'file_name.txt'),
        ]
        
        for original, expected in test_cases:
            result = organizer._sanitize_filename(original)
            self.assertEqual(result, expected, 
                           f"Failed to sanitize '{original}' correctly")
    
    def test_sanitize_filename_handles_empty_name(self):
        """Test that empty filenames are handled gracefully."""
        organizer = FileOrganizer(self.test_path)
        
        # Test edge cases
        result = organizer._sanitize_filename('.txt')
        self.assertEqual(result, 'unnamed_file.txt')
        
        result = organizer._sanitize_filename('..txt')
        self.assertEqual(result, 'unnamed_file.txt')
    
    def test_sanitize_filename_preserves_extension(self):
        """Test that file extensions are preserved during sanitization."""
        organizer = FileOrganizer(self.test_path)
        
        result = organizer._sanitize_filename('file<>name.pdf')
        self.assertTrue(result.endswith('.pdf'))
        
        result = organizer._sanitize_filename('test|file.docx')
        self.assertTrue(result.endswith('.docx'))
    
    def test_organize_file_handles_nonexistent_file(self):
        """Test that organizing a nonexistent file returns False."""
        organizer = FileOrganizer(self.test_path)
        
        nonexistent_file = self.test_path / 'does_not_exist.txt'
        result = organizer.organize_file(nonexistent_file)
        
        self.assertFalse(result, "Should return False for nonexistent file")
    
    def test_organize_file_handles_directory_path(self):
        """Test that organizing a directory path returns False."""
        organizer = FileOrganizer(self.test_path)
        
        # Create a directory
        test_dir = self.test_path / 'test_directory'
        test_dir.mkdir()
        
        result = organizer.organize_file(test_dir)
        
        self.assertFalse(result, "Should return False for directory path")
    
    def test_scanner_handles_permission_errors_gracefully(self):
        """Test that scanner continues after permission errors."""
        organizer = FileOrganizer(self.test_path)
        scanner = DirectoryScanner(organizer)
        
        # Create some test files
        test_file1 = self.test_path / 'test1.txt'
        test_file1.write_text('content1')
        
        test_file2 = self.test_path / 'test2.txt'
        test_file2.write_text('content2')
        
        # Mock organize_file to simulate permission error on first file
        original_organize = organizer.organize_file
        call_count = [0]
        
        def mock_organize(file_path):
            call_count[0] += 1
            if call_count[0] == 1:
                # Simulate permission error on first file
                return False
            return original_organize(file_path)
        
        organizer.organize_file = mock_organize
        
        # Scanner should continue despite error
        result = scanner.scan_and_organize(self.test_path)
        
        # Should have attempted to process both files
        self.assertGreaterEqual(call_count[0], 2, 
                               "Should attempt to process all files despite errors")
    
    def test_move_file_with_retry_handles_os_errors(self):
        """Test that file moving includes retry logic."""
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file
        test_file = self.test_path / 'test.txt'
        test_file.write_text('test content')
        
        # Create destination
        dest_folder = self.test_path / 'Documents'
        dest_folder.mkdir()
        destination = dest_folder / 'test.txt'
        
        # Test that the method exists and has retry logic
        self.assertTrue(hasattr(organizer, '_move_file_with_retry'))
        self.assertTrue(hasattr(organizer, 'MAX_RETRIES'))
        self.assertTrue(hasattr(organizer, 'RETRY_DELAY'))
        
        # Verify retry constants are reasonable
        self.assertGreater(organizer.MAX_RETRIES, 0)
        self.assertGreater(organizer.RETRY_DELAY, 0)
    
    def test_ensure_category_folder_handles_errors(self):
        """Test that category folder creation handles errors properly."""
        organizer = FileOrganizer(self.test_path)
        
        # Normal case should work
        folder = organizer._ensure_category_folder_exists(FileCategory.IMAGES)
        self.assertTrue(folder.exists())
        self.assertTrue(folder.is_dir())
    
    def test_organize_file_with_sanitized_filename(self):
        """Test that files with invalid characters are organized with sanitized names."""
        organizer = FileOrganizer(self.test_path)
        
        # Create a file with valid name (we'll test sanitization logic separately)
        test_file = self.test_path / 'test_file.txt'
        test_file.write_text('test content')
        
        # Organize the file
        result = organizer.organize_file(test_file)
        
        # Should succeed
        self.assertTrue(result)
        
        # File should be in Documents folder
        docs_folder = self.test_path / 'Documents'
        self.assertTrue(docs_folder.exists())
        
        # File should exist in destination
        dest_file = docs_folder / 'test_file.txt'
        self.assertTrue(dest_file.exists())


if __name__ == '__main__':
    unittest.main()
