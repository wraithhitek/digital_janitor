"""
Property-based tests for file categorization functionality.

**Feature: digital-janitor**
"""

import unittest
from pathlib import Path
from hypothesis import given, strategies as st
from src.file_categorizer import FileCategory, FileCategorizer


class TestFileCategorizerProperties(unittest.TestCase):
    """Property-based test cases for FileCategorizer class."""
    
    # Define all known extensions and their categories
    KNOWN_EXTENSIONS = {
        '.jpg': FileCategory.IMAGES,
        '.png': FileCategory.IMAGES,
        '.gif': FileCategory.IMAGES,
        '.svg': FileCategory.IMAGES,
        '.pdf': FileCategory.DOCUMENTS,
        '.docx': FileCategory.DOCUMENTS,
        '.txt': FileCategory.DOCUMENTS,
        '.xlsx': FileCategory.DOCUMENTS,
        '.pptx': FileCategory.DOCUMENTS,
        '.exe': FileCategory.INSTALLERS,
        '.dmg': FileCategory.INSTALLERS,
        '.msi': FileCategory.INSTALLERS,
        '.pkg': FileCategory.INSTALLERS,
        '.iso': FileCategory.INSTALLERS,
        '.zip': FileCategory.ARCHIVES,
        '.rar': FileCategory.ARCHIVES,
        '.7z': FileCategory.ARCHIVES,
        '.tar': FileCategory.ARCHIVES,
        '.mp4': FileCategory.MEDIA,
        '.mp3': FileCategory.MEDIA,
        '.wav': FileCategory.MEDIA,
        '.mov': FileCategory.MEDIA,
    }
    
    @given(
        extension=st.sampled_from(list(KNOWN_EXTENSIONS.keys())),
        filename=st.text(min_size=1, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        ))
    )
    def test_property_1_extension_to_category_mapping(self, extension, filename):
        """
        **Feature: digital-janitor, Property 1: Extension to category mapping is correct and consistent**
        **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**
        
        For any file with an extension in the category map, the file should be 
        categorized to the correct FileCategory, and repeated categorization 
        should return the same result.
        """
        # Create a file path with the given filename and extension
        file_path = Path(f"{filename}{extension}")
        
        # Get the expected category from our mapping
        expected_category = self.KNOWN_EXTENSIONS[extension]
        
        # Test that categorization returns the correct category
        actual_category = FileCategorizer.get_category(file_path)
        self.assertEqual(actual_category, expected_category,
                        f"File {file_path} should be categorized as {expected_category}, "
                        f"but got {actual_category}")
        
        # Test consistency: calling get_category multiple times should return the same result
        second_call = FileCategorizer.get_category(file_path)
        self.assertEqual(actual_category, second_call,
                        f"Repeated categorization of {file_path} should be consistent")
    
    @given(
        extension=st.sampled_from(list(KNOWN_EXTENSIONS.keys())),
        filename=st.text(min_size=1, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        ))
    )
    def test_property_2_case_insensitive_extension_matching(self, extension, filename):
        """
        **Feature: digital-janitor, Property 2: Extension matching is case-insensitive**
        **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**
        
        For any file extension in the category map, files with that extension 
        in any case combination (upper, lower, mixed) should be categorized identically.
        """
        # Get the expected category for the lowercase extension
        expected_category = self.KNOWN_EXTENSIONS[extension]
        
        # Test lowercase version
        lowercase_path = Path(f"{filename}{extension.lower()}")
        lowercase_category = FileCategorizer.get_category(lowercase_path)
        self.assertEqual(lowercase_category, expected_category,
                        f"Lowercase extension {extension.lower()} should map to {expected_category}")
        
        # Test uppercase version
        uppercase_path = Path(f"{filename}{extension.upper()}")
        uppercase_category = FileCategorizer.get_category(uppercase_path)
        self.assertEqual(uppercase_category, expected_category,
                        f"Uppercase extension {extension.upper()} should map to {expected_category}")
        
        # Test that both cases produce the same result
        self.assertEqual(lowercase_category, uppercase_category,
                        f"Extension {extension} should be categorized the same regardless of case")
        
        # Test a mixed case version if the extension has letters
        if len(extension) > 2:  # Need at least 2 chars after the dot
            # Create a mixed case version: alternate upper and lower
            mixed_case = ''.join(
                c.upper() if i % 2 == 0 else c.lower() 
                for i, c in enumerate(extension)
            )
            mixed_path = Path(f"{filename}{mixed_case}")
            mixed_category = FileCategorizer.get_category(mixed_path)
            self.assertEqual(mixed_category, expected_category,
                            f"Mixed case extension {mixed_case} should map to {expected_category}")


if __name__ == '__main__':
    unittest.main()
