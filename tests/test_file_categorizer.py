"""
Unit tests for file categorization functionality.
"""

import unittest
from pathlib import Path
from src.file_categorizer import FileCategory, FileCategorizer


class TestFileCategorizer(unittest.TestCase):
    """Test cases for FileCategorizer class."""
    
    def test_image_extensions(self):
        """Test that image extensions are correctly categorized."""
        test_cases = [
            ('photo.jpg', FileCategory.IMAGES),
            ('image.png', FileCategory.IMAGES),
            ('animation.gif', FileCategory.IMAGES),
            ('logo.svg', FileCategory.IMAGES),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_document_extensions(self):
        """Test that document extensions are correctly categorized."""
        test_cases = [
            ('report.pdf', FileCategory.DOCUMENTS),
            ('letter.docx', FileCategory.DOCUMENTS),
            ('notes.txt', FileCategory.DOCUMENTS),
            ('spreadsheet.xlsx', FileCategory.DOCUMENTS),
            ('presentation.pptx', FileCategory.DOCUMENTS),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_installer_extensions(self):
        """Test that installer extensions are correctly categorized."""
        test_cases = [
            ('setup.exe', FileCategory.INSTALLERS),
            ('app.dmg', FileCategory.INSTALLERS),
            ('installer.msi', FileCategory.INSTALLERS),
            ('package.pkg', FileCategory.INSTALLERS),
            ('disk.iso', FileCategory.INSTALLERS),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_archive_extensions(self):
        """Test that archive extensions are correctly categorized."""
        test_cases = [
            ('archive.zip', FileCategory.ARCHIVES),
            ('compressed.rar', FileCategory.ARCHIVES),
            ('data.7z', FileCategory.ARCHIVES),
            ('backup.tar', FileCategory.ARCHIVES),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_media_extensions(self):
        """Test that media extensions are correctly categorized."""
        test_cases = [
            ('video.mp4', FileCategory.MEDIA),
            ('song.mp3', FileCategory.MEDIA),
            ('audio.wav', FileCategory.MEDIA),
            ('movie.mov', FileCategory.MEDIA),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_unknown_extension(self):
        """Test that unknown extensions return UNKNOWN category."""
        test_cases = [
            'file.xyz',
            'document.abc',
            'data.unknown',
        ]
        
        for filename in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, FileCategory.UNKNOWN)
    
    def test_case_insensitive_matching(self):
        """Test that extension matching is case-insensitive."""
        test_cases = [
            ('photo.JPG', FileCategory.IMAGES),
            ('photo.Jpg', FileCategory.IMAGES),
            ('photo.jPg', FileCategory.IMAGES),
            ('document.PDF', FileCategory.DOCUMENTS),
            ('document.PdF', FileCategory.DOCUMENTS),
        ]
        
        for filename, expected_category in test_cases:
            with self.subTest(filename=filename):
                path = Path(filename)
                category = FileCategorizer.get_category(path)
                self.assertEqual(category, expected_category)
    
    def test_get_category_folder_name(self):
        """Test that category folder names are correctly returned."""
        test_cases = [
            (FileCategory.IMAGES, "Images"),
            (FileCategory.DOCUMENTS, "Documents"),
            (FileCategory.INSTALLERS, "Installers"),
            (FileCategory.ARCHIVES, "Archives"),
            (FileCategory.MEDIA, "Media"),
            (FileCategory.UNKNOWN, "Unknown"),
        ]
        
        for category, expected_name in test_cases:
            with self.subTest(category=category):
                folder_name = FileCategorizer.get_category_folder_name(category)
                self.assertEqual(folder_name, expected_name)


if __name__ == '__main__':
    unittest.main()
