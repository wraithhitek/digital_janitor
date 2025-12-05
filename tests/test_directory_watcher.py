"""
Unit tests for the DirectoryWatcher module.

Tests the real-time directory monitoring functionality including
FileEventHandler and DirectoryWatcher classes.
"""

import unittest
import tempfile
import time
from pathlib import Path
from threading import Thread

from src.file_organizer import FileOrganizer
from src.directory_watcher import DirectoryWatcher, FileEventHandler


class TestDirectoryWatcher(unittest.TestCase):
    """Test cases for DirectoryWatcher and FileEventHandler classes."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_file_event_handler_initialization(self):
        """Test that FileEventHandler can be initialized with an organizer."""
        organizer = FileOrganizer(self.test_path)
        handler = FileEventHandler(organizer)
        
        self.assertIsNotNone(handler)
        self.assertEqual(handler.organizer, organizer)
    
    def test_directory_watcher_initialization(self):
        """Test that DirectoryWatcher can be initialized."""
        organizer = FileOrganizer(self.test_path)
        watcher = DirectoryWatcher(organizer, self.test_path)
        
        self.assertIsNotNone(watcher)
        self.assertEqual(watcher.target_directory, self.test_path)
        self.assertEqual(watcher.organizer, organizer)
    
    def test_directory_watcher_can_start_and_stop(self):
        """Test that DirectoryWatcher can start and stop gracefully."""
        organizer = FileOrganizer(self.test_path)
        watcher = DirectoryWatcher(organizer, self.test_path)
        
        # Start watcher in a separate thread
        watcher_thread = Thread(target=watcher.start_watching)
        watcher_thread.daemon = True
        watcher_thread.start()
        
        # Give it a moment to start
        time.sleep(0.5)
        
        # Stop the watcher
        watcher.stop_watching()
        
        # Wait for thread to finish
        watcher_thread.join(timeout=2)
        
        # Verify the observer is not alive
        self.assertFalse(watcher.observer.is_alive())
    
    def test_watcher_organizes_newly_created_file(self):
        """Test that watcher organizes files created while watching."""
        organizer = FileOrganizer(self.test_path)
        watcher = DirectoryWatcher(organizer, self.test_path)
        
        # Start watcher in a separate thread
        watcher_thread = Thread(target=watcher.start_watching)
        watcher_thread.daemon = True
        watcher_thread.start()
        
        # Give it a moment to start
        time.sleep(0.5)
        
        # Create a test file
        test_file = self.test_path / "test_image.jpg"
        test_file.write_text("test content")
        
        # Give the watcher time to process the file
        time.sleep(1)
        
        # Stop the watcher
        watcher.stop_watching()
        watcher_thread.join(timeout=2)
        
        # Verify the file was organized
        images_folder = self.test_path / "Images"
        organized_file = images_folder / "test_image.jpg"
        
        self.assertTrue(images_folder.exists())
        self.assertTrue(organized_file.exists())
        self.assertFalse(test_file.exists())


if __name__ == '__main__':
    unittest.main()
