"""
Unit tests for test utilities module.

This file tests the test utility functions themselves to ensure they work correctly.
"""

import unittest
from pathlib import Path

from tests.test_utils import (
    create_temp_file,
    create_test_directory_structure,
    create_collision_scenario,
    create_nested_directory_structure,
    verify_file_moved,
    verify_file_content_preserved,
    get_file_checksum,
    cleanup_test_files,
    temporary_test_directory,
    count_files_in_directory,
    get_files_by_extension,
    TestFixtures,
)


class TestTestUtils(unittest.TestCase):
    """Test cases for test utility functions."""
    
    def test_create_temp_file(self):
        """Test that create_temp_file creates a file with content."""
        with temporary_test_directory() as test_dir:
            file_path = create_temp_file(test_dir / "test.txt", "hello world")
            
            self.assertTrue(file_path.exists())
            self.assertEqual(file_path.read_text(), "hello world")
    
    def test_create_test_directory_structure_with_defaults(self):
        """Test creating directory structure with default files."""
        with temporary_test_directory() as test_dir:
            result_dir = create_test_directory_structure(test_dir)
            
            self.assertEqual(result_dir, test_dir)
            # Should create 7 default files
            self.assertEqual(count_files_in_directory(test_dir), 7)
    
    def test_create_test_directory_structure_with_custom_files(self):
        """Test creating directory structure with custom files."""
        with temporary_test_directory() as test_dir:
            custom_files = {
                "file1.txt": "content1",
                "file2.pdf": "content2",
            }
            result_dir = create_test_directory_structure(test_dir, files=custom_files)
            
            self.assertTrue((result_dir / "file1.txt").exists())
            self.assertTrue((result_dir / "file2.pdf").exists())
            self.assertEqual((result_dir / "file1.txt").read_text(), "content1")
    
    def test_create_test_directory_structure_with_subdirs(self):
        """Test creating directory structure with subdirectories."""
        with temporary_test_directory() as test_dir:
            result_dir = create_test_directory_structure(
                test_dir,
                files={"test.txt": "content"},
                subdirs=["sub1", "sub2"]
            )
            
            self.assertTrue((result_dir / "sub1").exists())
            self.assertTrue((result_dir / "sub2").exists())
            self.assertTrue((result_dir / "sub1").is_dir())
    
    def test_create_nested_directory_structure(self):
        """Test creating nested directory structure."""
        with temporary_test_directory() as test_dir:
            result_dir = create_nested_directory_structure(test_dir, depth=2)
            
            # Check root level files
            self.assertTrue((result_dir / "root_image.jpg").exists())
            self.assertTrue((result_dir / "root_doc.pdf").exists())
            
            # Check nested files
            self.assertTrue((result_dir / "level1" / "nested_1.jpg").exists())
            self.assertTrue((result_dir / "level1" / "level2" / "nested_2.jpg").exists())
    
    def test_verify_file_moved(self):
        """Test verify_file_moved function."""
        with temporary_test_directory() as test_dir:
            source = test_dir / "source.txt"
            dest = test_dir / "dest.txt"
            
            create_temp_file(source, "content")
            
            # Before move, verification should fail
            self.assertFalse(verify_file_moved(source, dest))
            
            # After move, verification should succeed
            source.rename(dest)
            self.assertTrue(verify_file_moved(source, dest))
    
    def test_get_file_checksum(self):
        """Test file checksum calculation."""
        with temporary_test_directory() as test_dir:
            file1 = create_temp_file(test_dir / "file1.txt", "same content")
            file2 = create_temp_file(test_dir / "file2.txt", "same content")
            file3 = create_temp_file(test_dir / "file3.txt", "different content")
            
            checksum1 = get_file_checksum(file1)
            checksum2 = get_file_checksum(file2)
            checksum3 = get_file_checksum(file3)
            
            # Same content should have same checksum
            self.assertEqual(checksum1, checksum2)
            # Different content should have different checksum
            self.assertNotEqual(checksum1, checksum3)
    
    def test_verify_file_content_preserved(self):
        """Test verify_file_content_preserved function."""
        with temporary_test_directory() as test_dir:
            original = create_temp_file(test_dir / "original.txt", "test content")
            checksum_before = get_file_checksum(original)
            
            # Move file
            moved = test_dir / "moved.txt"
            original.rename(moved)
            
            checksum_after = get_file_checksum(moved)
            
            # Checksums should match
            self.assertEqual(checksum_before, checksum_after)
    
    def test_count_files_in_directory(self):
        """Test counting files in directory."""
        with temporary_test_directory() as test_dir:
            create_temp_file(test_dir / "file1.txt", "content")
            create_temp_file(test_dir / "file2.txt", "content")
            (test_dir / "subdir").mkdir()
            create_temp_file(test_dir / "subdir" / "file3.txt", "content")
            
            # Non-recursive should count only root files
            self.assertEqual(count_files_in_directory(test_dir, recursive=False), 2)
            
            # Recursive should count all files
            self.assertEqual(count_files_in_directory(test_dir, recursive=True), 3)
    
    def test_get_files_by_extension(self):
        """Test getting files by extension."""
        with temporary_test_directory() as test_dir:
            create_temp_file(test_dir / "file1.txt", "content")
            create_temp_file(test_dir / "file2.txt", "content")
            create_temp_file(test_dir / "file3.pdf", "content")
            
            txt_files = get_files_by_extension(test_dir, ".txt")
            self.assertEqual(len(txt_files), 2)
            
            pdf_files = get_files_by_extension(test_dir, "pdf")  # Without dot
            self.assertEqual(len(pdf_files), 1)
    
    def test_temporary_test_directory_context_manager(self):
        """Test that temporary_test_directory cleans up after itself."""
        test_dir_path = None
        
        with temporary_test_directory() as test_dir:
            test_dir_path = test_dir
            self.assertTrue(test_dir.exists())
            create_temp_file(test_dir / "test.txt", "content")
        
        # After context, directory should be cleaned up
        self.assertFalse(test_dir_path.exists())
    
    def test_cleanup_test_files(self):
        """Test cleanup_test_files function."""
        with temporary_test_directory() as test_dir:
            test_file = create_temp_file(test_dir / "test.txt", "content")
            self.assertTrue(test_file.exists())
            
            cleanup_test_files(test_file)
            self.assertFalse(test_file.exists())
    
    def test_fixtures_mixed_file_types(self):
        """Test TestFixtures.mixed_file_types()."""
        files = TestFixtures.mixed_file_types()
        
        self.assertIsInstance(files, dict)
        self.assertIn("photo1.jpg", files)
        self.assertIn("document1.pdf", files)
        self.assertIn("video.mp4", files)
        self.assertGreater(len(files), 5)
    
    def test_fixtures_collision_files(self):
        """Test TestFixtures.collision_files()."""
        files = TestFixtures.collision_files()
        
        self.assertIsInstance(files, dict)
        self.assertIn("report.pdf", files)
        self.assertIn("report_1.pdf", files)
    
    def test_fixtures_case_variations(self):
        """Test TestFixtures.case_variations()."""
        files = TestFixtures.case_variations()
        
        self.assertIsInstance(files, dict)
        # Should have files with different case extensions
        extensions = [Path(f).suffix for f in files.keys()]
        self.assertTrue(any(ext.isupper() for ext in extensions))
        self.assertTrue(any(ext.islower() for ext in extensions))
    
    def test_fixtures_edge_cases(self):
        """Test TestFixtures.edge_cases()."""
        files = TestFixtures.edge_cases()
        
        self.assertIsInstance(files, dict)
        self.assertIn("no_extension", files)
        self.assertIn("multiple.dots.in.name.txt", files)


if __name__ == '__main__':
    unittest.main()
