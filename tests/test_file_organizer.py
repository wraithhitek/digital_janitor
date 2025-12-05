"""
Unit tests for FileOrganizer class.

Tests the file organization operations including moving files to category folders
and handling collisions.
"""

import unittest
import tempfile
import shutil
from pathlib import Path

from src.file_organizer import FileOrganizer
from src.file_categorizer import FileCategory


class TestFileOrganizer(unittest.TestCase):
    """Unit tests for FileOrganizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for testing
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
        self.organizer = FileOrganizer(self.test_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove the temporary directory and all its contents
        shutil.rmtree(self.test_dir)
    
    def test_organize_file_moves_image_to_images_folder(self):
        """Test that an image file is moved to the Images folder."""
        # Create a test image file
        test_file = self.test_path / "photo.jpg"
        test_file.write_text("fake image content")
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify success
        self.assertTrue(result)
        
        # Verify file was moved to Images folder
        expected_location = self.test_path / "Images" / "photo.jpg"
        self.assertTrue(expected_location.exists())
        self.assertFalse(test_file.exists())
    
    def test_organize_file_moves_document_to_documents_folder(self):
        """Test that a document file is moved to the Documents folder."""
        # Create a test document file
        test_file = self.test_path / "report.pdf"
        test_file.write_text("fake pdf content")
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify success
        self.assertTrue(result)
        
        # Verify file was moved to Documents folder
        expected_location = self.test_path / "Documents" / "report.pdf"
        self.assertTrue(expected_location.exists())
        self.assertFalse(test_file.exists())
    
    def test_organize_file_handles_collision(self):
        """Test that collision resolution works when file already exists."""
        # Create the Documents folder and a file that will cause collision
        docs_folder = self.test_path / "Documents"
        docs_folder.mkdir()
        existing_file = docs_folder / "report.pdf"
        existing_file.write_text("existing content")
        
        # Create a new file with the same name
        test_file = self.test_path / "report.pdf"
        test_file.write_text("new content")
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify success
        self.assertTrue(result)
        
        # Verify original file still exists
        self.assertTrue(existing_file.exists())
        self.assertEqual(existing_file.read_text(), "existing content")
        
        # Verify new file was renamed with _1 suffix
        renamed_file = docs_folder / "report_1.pdf"
        self.assertTrue(renamed_file.exists())
        self.assertEqual(renamed_file.read_text(), "new content")
        
        # Verify source file was removed
        self.assertFalse(test_file.exists())
    
    def test_organize_file_skips_unknown_extensions(self):
        """Test that files with unknown extensions are skipped."""
        # Create a test file with unknown extension
        test_file = self.test_path / "file.xyz"
        test_file.write_text("unknown content")
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify failure (file was skipped)
        self.assertFalse(result)
        
        # Verify file remains in original location
        self.assertTrue(test_file.exists())
    
    def test_organize_file_creates_category_folder_if_not_exists(self):
        """Test that category folders are created when they don't exist."""
        # Create a test file
        test_file = self.test_path / "video.mp4"
        test_file.write_text("fake video content")
        
        # Verify Media folder doesn't exist yet
        media_folder = self.test_path / "Media"
        self.assertFalse(media_folder.exists())
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify success
        self.assertTrue(result)
        
        # Verify Media folder was created
        self.assertTrue(media_folder.exists())
        
        # Verify file was moved
        expected_location = media_folder / "video.mp4"
        self.assertTrue(expected_location.exists())
    
    def test_organize_file_preserves_file_content(self):
        """Test that file content is preserved during organization."""
        # Create a test file with specific content
        test_content = "This is important content that must be preserved!"
        test_file = self.test_path / "important.txt"
        test_file.write_text(test_content)
        
        # Organize the file
        result = self.organizer.organize_file(test_file)
        
        # Verify success
        self.assertTrue(result)
        
        # Verify content is preserved
        organized_file = self.test_path / "Documents" / "important.txt"
        self.assertEqual(organized_file.read_text(), test_content)


if __name__ == '__main__':
    unittest.main()
