"""
Integration tests for main application orchestration.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from digital_janitor import main, parse_arguments, validate_directory


class TestMainOrchestration(unittest.TestCase):
    """Test the main application orchestration logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for testing
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove the temporary directory
        if Path(self.test_dir).exists():
            shutil.rmtree(self.test_dir)
    
    def test_parse_arguments_default(self):
        """Test argument parsing with default values."""
        with patch('sys.argv', ['digital_janitor.py']):
            args = parse_arguments()
            self.assertEqual(args.path, Path.home() / 'Downloads')
            self.assertFalse(args.watch)
    
    def test_parse_arguments_with_path(self):
        """Test argument parsing with custom path."""
        test_path = '/custom/path'
        with patch('sys.argv', ['digital_janitor.py', '--path', test_path]):
            args = parse_arguments()
            self.assertEqual(args.path, Path(test_path))
            self.assertFalse(args.watch)
    
    def test_parse_arguments_with_watch(self):
        """Test argument parsing with watch flag."""
        with patch('sys.argv', ['digital_janitor.py', '--watch']):
            args = parse_arguments()
            self.assertTrue(args.watch)
    
    def test_validate_directory_valid(self):
        """Test directory validation with valid directory."""
        self.assertTrue(validate_directory(self.test_path))
    
    def test_validate_directory_nonexistent(self):
        """Test directory validation with non-existent directory."""
        nonexistent = Path('/nonexistent/directory/path')
        self.assertFalse(validate_directory(nonexistent))
    
    def test_validate_directory_file_not_dir(self):
        """Test directory validation with file instead of directory."""
        # Create a file
        test_file = self.test_path / 'test.txt'
        test_file.write_text('test')
        
        self.assertFalse(validate_directory(test_file))
    
    def test_main_scan_mode(self):
        """Test main function in scan mode."""
        # Create test files
        (self.test_path / 'test.jpg').write_text('image')
        (self.test_path / 'test.pdf').write_text('document')
        
        with patch('sys.argv', ['digital_janitor.py', '--path', str(self.test_path)]):
            main()
        
        # Verify files were organized
        self.assertTrue((self.test_path / 'Images' / 'test.jpg').exists())
        self.assertTrue((self.test_path / 'Documents' / 'test.pdf').exists())
        self.assertFalse((self.test_path / 'test.jpg').exists())
        self.assertFalse((self.test_path / 'test.pdf').exists())
    
    def test_main_invalid_directory(self):
        """Test main function with invalid directory."""
        with patch('sys.argv', ['digital_janitor.py', '--path', '/nonexistent']):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 1)


if __name__ == '__main__':
    unittest.main()
