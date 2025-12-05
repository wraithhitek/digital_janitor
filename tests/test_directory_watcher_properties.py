"""
Property-based tests for directory watching functionality.

**Feature: digital-janitor**
"""

import unittest
import tempfile
import shutil
import time
from pathlib import Path
from threading import Thread
from hypothesis import given, strategies as st, settings

from src.file_organizer import FileOrganizer
from src.directory_watcher import DirectoryWatcher
from src.file_categorizer import FileCategorizer, FileCategory


class TestDirectoryWatcherProperties(unittest.TestCase):
    """Property-based test cases for DirectoryWatcher class."""
    
    def setUp(self):
        """Set up a temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def tearDown(self):
        """Clean up the temporary directory after testing."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    @given(
        filename=st.text(min_size=1, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        )),
        extension=st.sampled_from([
            '.jpg', '.png', '.gif', '.svg',  # IMAGES
            '.pdf', '.docx', '.txt', '.xlsx', '.pptx',  # DOCUMENTS
            '.exe', '.dmg', '.msi', '.pkg', '.iso',  # INSTALLERS
            '.zip', '.rar', '.7z', '.tar',  # ARCHIVES
            '.mp4', '.mp3', '.wav', '.mov'  # MEDIA
        ]),
        # Exclude empty content to avoid Windows filesystem timing issues
        content=st.binary(min_size=1, max_size=512)
    )
    @settings(max_examples=20, deadline=None)
    def test_property_11_watch_mode_organizes_newly_created_files(
        self, filename, extension, content
    ):
        """
        **Feature: digital-janitor, Property 11: Watch mode organizes newly created files**
        **Validates: Requirements 5.3**
        
        For any file created in the Target Directory while in watch mode, the file 
        should be categorized and moved to the appropriate Category Folder according 
        to its extension.
        """
        # Create a FileOrganizer and DirectoryWatcher instance
        organizer = FileOrganizer(self.test_path)
        watcher = DirectoryWatcher(organizer, self.test_path)
        
        # Start watcher in a separate thread
        watcher_thread = Thread(target=watcher.start_watching)
        watcher_thread.daemon = True
        watcher_thread.start()
        
        # Give the watcher time to start
        time.sleep(0.5)
        
        try:
            # Create a test file while the watcher is running
            test_filename = f"{filename}{extension}"
            test_file = self.test_path / test_filename
            
            # Determine the expected destination before creating the file
            category = FileCategorizer.get_category(Path(test_filename))
            expected_folder_name = FileCategorizer.get_category_folder_name(category)
            expected_folder = self.test_path / expected_folder_name
            expected_destination = expected_folder / test_filename
            
            # Write the file and ensure it's closed before the watcher processes it
            with open(test_file, 'wb') as f:
                f.write(content)
                f.flush()
            
            # Give the watcher time to detect and process the file
            # Watchdog typically detects changes within 1 second (per requirements)
            # The watcher may process the file very quickly, so we don't check if
            # the source file still exists - it may already be moved
            time.sleep(2.0)
            
            # CRITICAL TEST: Verify the file was organized to the correct category folder
            self.assertTrue(
                expected_destination.exists(),
                f"File should be organized to {expected_destination} by watch mode"
            )
            
            # Verify the file is in the correct category folder
            self.assertEqual(
                expected_destination.parent.name,
                expected_folder_name,
                f"File should be in {expected_folder_name} folder"
            )
            
            # Verify the file was removed from the source location
            self.assertFalse(
                test_file.exists(),
                f"File should no longer exist at source location {test_file} after watch mode organization"
            )
            
            # Verify the content is preserved
            destination_content = expected_destination.read_bytes()
            self.assertEqual(
                content,
                destination_content,
                "File content should be preserved during watch mode organization"
            )
            
            # Verify the category folder was created
            self.assertTrue(
                expected_folder.exists(),
                f"Category folder {expected_folder_name} should exist after watch mode organization"
            )
            
            # Verify it's a directory
            self.assertTrue(
                expected_folder.is_dir(),
                f"{expected_folder_name} should be a directory"
            )
            
        finally:
            # Always stop the watcher
            watcher.stop_watching()
            watcher_thread.join(timeout=2)
    
    @given(
        dirname=st.text(min_size=1, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        ))
    )
    @settings(max_examples=20, deadline=None)
    def test_property_12_non_file_events_ignored_in_watch_mode(self, dirname):
        """
        **Feature: digital-janitor, Property 12: Non-file events are ignored in watch mode**
        **Validates: Requirements 5.5**
        
        For any filesystem event that is not a file creation event (e.g., directory 
        creation, file modification), the event should be ignored and no organization 
        should occur.
        """
        # Create a FileOrganizer and DirectoryWatcher instance
        organizer = FileOrganizer(self.test_path)
        watcher = DirectoryWatcher(organizer, self.test_path)
        
        # Start watcher in a separate thread
        watcher_thread = Thread(target=watcher.start_watching)
        watcher_thread.daemon = True
        watcher_thread.start()
        
        # Give the watcher time to start
        time.sleep(0.5)
        
        try:
            # Create a subdirectory (non-file event)
            test_subdir = self.test_path / dirname
            test_subdir.mkdir(exist_ok=True)
            
            # Verify the directory was created
            self.assertTrue(
                test_subdir.exists(),
                f"Test directory {test_subdir} should exist after creation"
            )
            
            # Give the watcher time to potentially process the event
            time.sleep(1.5)
            
            # CRITICAL TEST: Verify the directory was NOT moved or organized
            # The directory should still exist in its original location
            self.assertTrue(
                test_subdir.exists(),
                f"Directory {test_subdir} should still exist at original location"
            )
            
            # Verify it's still a directory (not converted to something else)
            self.assertTrue(
                test_subdir.is_dir(),
                f"{test_subdir} should still be a directory"
            )
            
            # Verify no category folders were created for this directory
            # (The only folders that should exist are the test directory itself
            # and any subdirectories we explicitly created)
            category_folders = [
                'Images', 'Documents', 'Installers', 'Archives', 'Media'
            ]
            
            for folder_name in category_folders:
                category_folder = self.test_path / folder_name
                if category_folder.exists():
                    # If a category folder exists, it should be empty
                    # (no organization should have occurred)
                    contents = list(category_folder.iterdir())
                    self.assertEqual(
                        len(contents),
                        0,
                        f"Category folder {folder_name} should be empty - no organization should occur for directory events"
                    )
            
            # Verify the subdirectory is still in the root of test_path
            self.assertEqual(
                test_subdir.parent,
                self.test_path,
                f"Directory should remain in root of target directory"
            )
            
        finally:
            # Always stop the watcher
            watcher.stop_watching()
            watcher_thread.join(timeout=2)


if __name__ == '__main__':
    unittest.main()
