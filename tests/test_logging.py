"""
Unit tests for logging functionality in The Digital Janitor.

Tests verify that logging is properly configured and that log messages
are generated for key operations.
"""

import unittest
import logging
import tempfile
from pathlib import Path
from io import StringIO

from src.file_organizer import FileOrganizer
from src.directory_scanner import DirectoryScanner
from src.file_categorizer import FileCategory


class TestLogging(unittest.TestCase):
    """Test cases for logging functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a string stream to capture log output
        self.log_stream = StringIO()
        self.handler = logging.StreamHandler(self.log_stream)
        self.handler.setLevel(logging.INFO)
        
        # Configure logging for test
        formatter = logging.Formatter('%(levelname)s - %(message)s')
        self.handler.setFormatter(formatter)
        
        # Add handler to relevant loggers
        self.organizer_logger = logging.getLogger('src.file_organizer')
        self.organizer_logger.addHandler(self.handler)
        self.organizer_logger.setLevel(logging.INFO)
        
        self.scanner_logger = logging.getLogger('src.directory_scanner')
        self.scanner_logger.addHandler(self.handler)
        self.scanner_logger.setLevel(logging.INFO)
        
        # Create temporary directory for testing
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.organizer_logger.removeHandler(self.handler)
        self.scanner_logger.removeHandler(self.handler)
        self.handler.close()
        
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def get_log_output(self):
        """Get the captured log output."""
        return self.log_stream.getvalue()
    
    def test_logging_for_successful_file_organization(self):
        """Test that successful file organization generates appropriate log messages."""
        # Create a test file
        test_file = self.temp_path / "test.jpg"
        test_file.write_text("test content")
        
        # Organize the file
        organizer = FileOrganizer(self.temp_path)
        organizer.organize_file(test_file)
        
        # Check log output
        log_output = self.get_log_output()
        self.assertIn("Moved 'test.jpg' to Images/", log_output)
    
    def test_logging_for_unknown_extension(self):
        """Test that unknown extensions generate warning log messages."""
        # Create a test file with unknown extension
        test_file = self.temp_path / "test.xyz"
        test_file.write_text("test content")
        
        # Attempt to organize the file
        organizer = FileOrganizer(self.temp_path)
        organizer.organize_file(test_file)
        
        # Check log output
        log_output = self.get_log_output()
        self.assertIn("WARNING", log_output)
        self.assertIn("Skipping file with unknown extension", log_output)
    
    def test_logging_for_collision_resolution(self):
        """Test that collision resolution generates appropriate log messages."""
        # Create category folder with existing file
        images_folder = self.temp_path / "Images"
        images_folder.mkdir()
        existing_file = images_folder / "test.jpg"
        existing_file.write_text("existing content")
        
        # Create a new file with the same name
        test_file = self.temp_path / "test.jpg"
        test_file.write_text("new content")
        
        # Organize the file (should trigger collision)
        organizer = FileOrganizer(self.temp_path)
        organizer.organize_file(test_file)
        
        # Check log output
        log_output = self.get_log_output()
        self.assertIn("Collision detected", log_output)
        self.assertIn("renamed to 'test_1.jpg'", log_output)
    
    def test_logging_for_category_folder_creation(self):
        """Test that category folder creation generates log messages."""
        # Create a test file
        test_file = self.temp_path / "test.pdf"
        test_file.write_text("test content")
        
        # Organize the file (should create Documents folder)
        organizer = FileOrganizer(self.temp_path)
        organizer.organize_file(test_file)
        
        # Check log output
        log_output = self.get_log_output()
        self.assertIn("Created category folder: Documents/", log_output)
    
    def test_logging_for_directory_scan(self):
        """Test that directory scanning generates log messages."""
        # Create test files
        (self.temp_path / "test1.jpg").write_text("content1")
        (self.temp_path / "test2.pdf").write_text("content2")
        
        # Scan and organize
        organizer = FileOrganizer(self.temp_path)
        scanner = DirectoryScanner(organizer)
        scanner.scan_and_organize(self.temp_path)
        
        # Check log output
        log_output = self.get_log_output()
        self.assertIn("Scanning directory:", log_output)
        self.assertIn("Scan complete:", log_output)


if __name__ == '__main__':
    unittest.main()
