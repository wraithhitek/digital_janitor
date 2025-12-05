"""
Unit tests for DirectoryScanner class.
"""

import unittest
import tempfile
import shutil
from pathlib import Path

from src.directory_scanner import DirectoryScanner
from src.file_organizer import FileOrganizer


class TestDirectoryScanner(unittest.TestCase):
    """Test cases for DirectoryScanner functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for testing
        self.test_dir = Path(tempfile.mkdtemp())
        
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove the temporary directory and all its contents
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_scan_and_organize_processes_root_level_files(self):
        """Test that scan_and_organize processes only root-level files."""
        # Create test files at root level
        (self.test_dir / "image1.jpg").write_text("image content")
        (self.test_dir / "document1.pdf").write_text("pdf content")
        (self.test_dir / "video1.mp4").write_text("video content")
        
        # Create a subdirectory with files (should be ignored)
        subdir = self.test_dir / "subfolder"
        subdir.mkdir()
        (subdir / "image2.jpg").write_text("nested image")
        
        # Create organizer and scanner
        organizer = FileOrganizer(self.test_dir)
        scanner = DirectoryScanner(organizer)
        
        # Scan and organize
        count = scanner.scan_and_organize(self.test_dir)
        
        # Should process 3 root-level files
        self.assertEqual(count, 3)
        
        # Verify files were moved to correct folders
        self.assertTrue((self.test_dir / "Images" / "image1.jpg").exists())
        self.assertTrue((self.test_dir / "Documents" / "document1.pdf").exists())
        self.assertTrue((self.test_dir / "Media" / "video1.mp4").exists())
        
        # Verify subdirectory file was not processed
        self.assertTrue((subdir / "image2.jpg").exists())
    
    def test_scan_and_organize_skips_unknown_extensions(self):
        """Test that files with unknown extensions are skipped."""
        # Create test files with mixed extensions
        (self.test_dir / "image.jpg").write_text("image")
        (self.test_dir / "unknown.xyz").write_text("unknown")
        (self.test_dir / "document.pdf").write_text("pdf")
        
        # Create organizer and scanner
        organizer = FileOrganizer(self.test_dir)
        scanner = DirectoryScanner(organizer)
        
        # Scan and organize
        count = scanner.scan_and_organize(self.test_dir)
        
        # Should process only 2 files (skip unknown.xyz)
        self.assertEqual(count, 2)
        
        # Verify unknown file remains in root
        self.assertTrue((self.test_dir / "unknown.xyz").exists())
    
    def test_scan_and_organize_returns_zero_for_empty_directory(self):
        """Test that scanning an empty directory returns 0."""
        # Create organizer and scanner
        organizer = FileOrganizer(self.test_dir)
        scanner = DirectoryScanner(organizer)
        
        # Scan empty directory
        count = scanner.scan_and_organize(self.test_dir)
        
        # Should process 0 files
        self.assertEqual(count, 0)
    
    def test_scan_and_organize_handles_directory_with_only_subdirectories(self):
        """Test that a directory with only subdirectories processes 0 files."""
        # Create only subdirectories, no files
        (self.test_dir / "folder1").mkdir()
        (self.test_dir / "folder2").mkdir()
        
        # Create organizer and scanner
        organizer = FileOrganizer(self.test_dir)
        scanner = DirectoryScanner(organizer)
        
        # Scan directory
        count = scanner.scan_and_organize(self.test_dir)
        
        # Should process 0 files
        self.assertEqual(count, 0)


if __name__ == '__main__':
    unittest.main()
