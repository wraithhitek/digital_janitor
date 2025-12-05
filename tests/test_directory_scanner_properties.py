"""
Property-based tests for directory scanning functionality.

**Feature: digital-janitor**
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from hypothesis import given, strategies as st, settings
from src.directory_scanner import DirectoryScanner
from src.file_organizer import FileOrganizer


class TestDirectoryScannerProperties(unittest.TestCase):
    """Property-based test cases for DirectoryScanner class."""
    
    def setUp(self):
        """Set up a temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def tearDown(self):
        """Clean up the temporary directory after testing."""
        try:
            shutil.rmtree(self.test_dir, ignore_errors=False)
        except Exception:
            pass  # Ignore cleanup errors
    
    @given(
        # Generate a list of root-level filenames (ASCII only to avoid encoding issues)
        # Simplified: use integers for filenames to avoid uniqueness issues
        root_file_count=st.integers(min_value=0, max_value=10),
        root_extensions=st.lists(
            st.sampled_from([
                '.jpg', '.png', '.gif', '.svg',  # IMAGES
                '.pdf', '.docx', '.txt', '.xlsx', '.pptx',  # DOCUMENTS
                '.exe', '.dmg', '.msi', '.pkg', '.iso',  # INSTALLERS
                '.zip', '.rar', '.7z', '.tar',  # ARCHIVES
                '.mp4', '.mp3', '.wav', '.mov'  # MEDIA
            ]),
            min_size=0,
            max_size=10
        ),
        # Generate subdirectories with files (simplified)
        subdir_count=st.integers(min_value=0, max_value=3),
        subdir_file_count=st.integers(min_value=0, max_value=3)
    )
    @settings(max_examples=100)
    def test_property_8_only_root_level_files_processed(
        self, root_file_count, root_extensions, subdir_count, subdir_file_count
    ):
        """
        **Feature: digital-janitor, Property 8: Only root-level files are processed during scan**
        **Validates: Requirements 1.3**
        
        For any directory structure containing both root-level files and files in 
        sub-folders, only the root-level files should be discovered and processed 
        during a scan operation.
        """
        # Create a fresh temporary directory for this test example
        test_dir = tempfile.mkdtemp()
        test_path = Path(test_dir)
        
        try:
            # Track category folder names to distinguish them from user subdirectories
            category_folder_names = {'Images', 'Documents', 'Installers', 'Archives', 'Media'}
        
            # Create root-level files using simple numeric names
            root_file_paths = []
            actual_root_count = min(root_file_count, len(root_extensions)) if root_extensions else 0
            for i in range(actual_root_count):
                extension = root_extensions[i] if i < len(root_extensions) else '.txt'
                filename = f"root_file_{i}"
                file_path = test_path / f"{filename}{extension}"
                file_path.write_text(f"root content {i}")
                root_file_paths.append(file_path)
            
            # Create subdirectories with files
            subdir_file_paths = []
            actual_subdirs = []  # Track subdirectories we actually created
            for i in range(subdir_count):
                subdir_name = f"subdir_{i}"
                # Skip if this would conflict with a category folder
                if subdir_name in category_folder_names:
                    continue
                    
                subdir_path = test_path / subdir_name
                subdir_path.mkdir(exist_ok=True)
                actual_subdirs.append(subdir_name)
                
                # Create files in this subdirectory
                for j in range(subdir_file_count):
                    filename = f"subdir_file_{j}"
                    extension = '.txt'
                    file_path = subdir_path / f"{filename}{extension}"
                    file_path.write_text(f"subdir content {j}")
                    subdir_file_paths.append(file_path)
            
            # Create organizer and scanner
            organizer = FileOrganizer(test_path)
            scanner = DirectoryScanner(organizer)
            
            # Count expected root-level files (only those with recognized extensions)
            expected_count = len(root_file_paths)
            
            # Scan and organize
            processed_count = scanner.scan_and_organize(test_path)
            
            # CRITICAL TEST: Verify only root-level files were processed
            self.assertEqual(
                processed_count,
                expected_count,
                f"Should process exactly {expected_count} root-level files, "
                f"but processed {processed_count}"
            )
            
            # Verify all root-level files were moved to category folders
            # (they should no longer be in the root)
            for file_path in root_file_paths:
                self.assertFalse(
                    file_path.exists(),
                    f"Root-level file {file_path} should have been moved from root directory"
                )
            
            # CRITICAL TEST: Verify all subdirectory files remain in their subdirectories
            # (they should NOT have been processed)
            for file_path in subdir_file_paths:
                self.assertTrue(
                    file_path.exists(),
                    f"Subdirectory file {file_path} should remain in its subdirectory, "
                    f"not be processed during scan"
                )
                
                # Verify the content is unchanged (file wasn't touched)
                content = file_path.read_text()
                self.assertTrue(
                    content.startswith("subdir content"),
                    f"Subdirectory file {file_path} content should be unchanged"
                )
            
            # Additional verification: count files in the original subdirectories only
            remaining_subdir_files = 0
            for subdir_name in actual_subdirs:
                subdir_path = test_path / subdir_name
                if subdir_path.exists() and subdir_path.is_dir():
                    remaining_subdir_files += sum(1 for f in subdir_path.iterdir() if f.is_file())
            
            self.assertEqual(
                remaining_subdir_files,
                len(subdir_file_paths),
                f"All {len(subdir_file_paths)} subdirectory files should remain untouched, "
                f"but found {remaining_subdir_files}"
            )
            
            # Verify that category folders were created only for root-level files
            # and contain the expected files
            from src.file_categorizer import FileCategorizer
            
            for file_path in root_file_paths:
                filename = file_path.stem
                extension = file_path.suffix
                # Determine where this file should have been moved
                category = FileCategorizer.get_category(file_path)
                folder_name = FileCategorizer.get_category_folder_name(category)
                
                # The file should exist in the category folder
                # (unless there was a collision, in which case it has a suffix)
                # For this test, we just verify it's not in the root anymore
                # and that it's somewhere in the category folder
                category_folder = test_path / folder_name
                if category_folder.exists():
                    files_in_category = list(category_folder.glob(f"{filename}*{extension}"))
                    self.assertGreater(
                        len(files_in_category),
                        0,
                        f"File {filename}{extension} should be in category folder {folder_name}"
                    )
        finally:
            # Clean up the temporary directory
            shutil.rmtree(test_dir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
