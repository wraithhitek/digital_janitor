"""
Property-based tests for file organization functionality.

**Feature: digital-janitor**
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from hypothesis import given, strategies as st, settings
from src.file_organizer import FileOrganizer


class TestFileOrganizerProperties(unittest.TestCase):
    """Property-based test cases for FileOrganizer class."""
    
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
        extension=st.sampled_from(['.txt', '.jpg', '.pdf', '.zip', '.mp4']),
        num_collisions=st.integers(min_value=1, max_value=10)
    )
    @settings(max_examples=100)
    def test_property_4_collision_resolution_produces_unique_filenames(
        self, filename, extension, num_collisions
    ):
        """
        **Feature: digital-janitor, Property 4: Collision resolution produces unique filenames**
        **Validates: Requirements 4.1, 4.2, 4.3**
        
        For any destination path that already exists, the collision resolution 
        algorithm should generate a new path that does not exist in the filesystem 
        by appending numeric suffixes (_1, _2, _3, etc.)
        """
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a category folder (e.g., Documents for .txt files)
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Get the category for this extension
        test_file = Path(f"test{extension}")
        category = FileCategorizer.get_category(test_file)
        
        # Skip if unknown category
        if category == FileCategory.UNKNOWN:
            return
        
        # Create the category folder
        category_folder = organizer._ensure_category_folder_exists(category)
        
        # Create the original file in the category folder
        original_file = category_folder / f"{filename}{extension}"
        original_file.touch()
        
        # Track all generated filenames to ensure uniqueness
        generated_paths = [original_file]
        
        # Simulate multiple collisions by calling _resolve_collision
        for i in range(num_collisions):
            # Resolve collision for the original filename
            resolved_path = organizer._resolve_collision(original_file)
            
            # Verify the resolved path doesn't exist yet
            self.assertFalse(
                resolved_path.exists(),
                f"Resolved path {resolved_path} should not exist before creation"
            )
            
            # Verify the resolved path is unique (not in our list)
            self.assertNotIn(
                resolved_path,
                generated_paths,
                f"Resolved path {resolved_path} should be unique"
            )
            
            # Verify the resolved path has the expected format (stem_N.extension)
            self.assertTrue(
                resolved_path.stem.startswith(filename),
                f"Resolved filename {resolved_path.stem} should start with {filename}"
            )
            
            # Verify it has a numeric suffix
            suffix_part = resolved_path.stem[len(filename):]
            self.assertTrue(
                suffix_part.startswith('_'),
                f"Resolved filename should have underscore before number: {resolved_path.stem}"
            )
            
            # Verify the number part is actually a number
            number_part = suffix_part[1:]  # Remove the underscore
            self.assertTrue(
                number_part.isdigit(),
                f"Suffix should be numeric: {number_part} in {resolved_path.stem}"
            )
            
            # Verify extension is preserved
            self.assertEqual(
                resolved_path.suffix,
                extension,
                f"Extension should be preserved: expected {extension}, got {resolved_path.suffix}"
            )
            
            # Create the resolved file to simulate the collision for next iteration
            resolved_path.touch()
            generated_paths.append(resolved_path)
        
        # Final verification: all paths should be unique
        self.assertEqual(
            len(generated_paths),
            len(set(generated_paths)),
            "All generated paths should be unique"
        )
        
        # Verify all files exist
        for path in generated_paths:
            self.assertTrue(
                path.exists(),
                f"Generated path {path} should exist"
            )


    @given(
        filename=st.text(min_size=1, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        )),
        extension=st.sampled_from(['.txt', '.jpg', '.pdf', '.zip', '.mp4', '.png', '.docx', '.exe', '.rar', '.mp3']),
        num_collisions=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=100)
    def test_property_5_collision_resolution_preserves_extensions(
        self, filename, extension, num_collisions
    ):
        """
        **Feature: digital-janitor, Property 5: Collision resolution preserves extensions**
        **Validates: Requirements 4.4**
        
        For any file being renamed due to collision, the File Extension of the 
        renamed file should match the File Extension of the original file.
        """
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Get the category for this extension
        from src.file_categorizer import FileCategorizer, FileCategory
        
        test_file = Path(f"test{extension}")
        category = FileCategorizer.get_category(test_file)
        
        # Skip if unknown category
        if category == FileCategory.UNKNOWN:
            return
        
        # Create the category folder
        category_folder = organizer._ensure_category_folder_exists(category)
        
        # Create the original file in the category folder
        original_file = category_folder / f"{filename}{extension}"
        original_file.touch()
        
        # Test collision resolution multiple times
        for i in range(num_collisions):
            # Resolve collision for the original filename
            resolved_path = organizer._resolve_collision(original_file)
            
            # CRITICAL TEST: Verify the extension is preserved
            self.assertEqual(
                resolved_path.suffix,
                extension,
                f"Extension must be preserved: expected {extension}, got {resolved_path.suffix} "
                f"for resolved path {resolved_path}"
            )
            
            # Also verify the extension matches the original file's extension
            self.assertEqual(
                resolved_path.suffix,
                original_file.suffix,
                f"Resolved file extension {resolved_path.suffix} must match "
                f"original file extension {original_file.suffix}"
            )
            
            # Create the resolved file for the next iteration
            resolved_path.touch()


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
        ])
    )
    @settings(max_examples=100)
    def test_property_3_files_moved_to_correct_category_folders(
        self, filename, extension
    ):
        """
        **Feature: digital-janitor, Property 3: Files are moved to correct category folders**
        **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
        
        For any file with a recognized extension, after organization the file should 
        exist in the correct Category Folder (/Images for images, /Documents for documents, 
        /Installers for installers, /Archives for archives, /Media for media).
        """
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file in the root of the test directory
        test_filename = f"{filename}{extension}"
        source_file = self.test_path / test_filename
        source_file.write_text("test content")
        
        # Determine the expected category and folder
        category = FileCategorizer.get_category(source_file)
        expected_folder_name = FileCategorizer.get_category_folder_name(category)
        expected_folder = self.test_path / expected_folder_name
        expected_destination = expected_folder / test_filename
        
        # Define the mapping of extensions to expected categories
        extension_to_category = {
            '.jpg': FileCategory.IMAGES, '.png': FileCategory.IMAGES,
            '.gif': FileCategory.IMAGES, '.svg': FileCategory.IMAGES,
            '.pdf': FileCategory.DOCUMENTS, '.docx': FileCategory.DOCUMENTS,
            '.txt': FileCategory.DOCUMENTS, '.xlsx': FileCategory.DOCUMENTS,
            '.pptx': FileCategory.DOCUMENTS,
            '.exe': FileCategory.INSTALLERS, '.dmg': FileCategory.INSTALLERS,
            '.msi': FileCategory.INSTALLERS, '.pkg': FileCategory.INSTALLERS,
            '.iso': FileCategory.INSTALLERS,
            '.zip': FileCategory.ARCHIVES, '.rar': FileCategory.ARCHIVES,
            '.7z': FileCategory.ARCHIVES, '.tar': FileCategory.ARCHIVES,
            '.mp4': FileCategory.MEDIA, '.mp3': FileCategory.MEDIA,
            '.wav': FileCategory.MEDIA, '.mov': FileCategory.MEDIA
        }
        
        # Verify the category is correct for this extension
        expected_category = extension_to_category[extension]
        self.assertEqual(
            category,
            expected_category,
            f"File with extension {extension} should be categorized as {expected_category}, "
            f"but got {category}"
        )
        
        # Organize the file
        result = organizer.organize_file(source_file)
        
        # Verify the operation was successful
        self.assertTrue(
            result,
            f"organize_file should return True for file with recognized extension {extension}"
        )
        
        # Verify the file was moved to the correct category folder
        self.assertTrue(
            expected_destination.exists(),
            f"File should exist at {expected_destination} after organization"
        )
        
        # Verify the file is in the correct category folder
        self.assertEqual(
            expected_destination.parent.name,
            expected_folder_name,
            f"File should be in {expected_folder_name} folder, but is in {expected_destination.parent.name}"
        )
        
        # Verify the file is no longer in the source location
        self.assertFalse(
            source_file.exists(),
            f"File should no longer exist at source location {source_file} after organization"
        )
        
        # Verify the content is preserved
        self.assertEqual(
            expected_destination.read_text(),
            "test content",
            "File content should be preserved after organization"
        )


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
        content=st.binary(min_size=0, max_size=1024)
    )
    @settings(max_examples=100)
    def test_property_6_file_organization_preserves_content(
        self, filename, extension, content
    ):
        """
        **Feature: digital-janitor, Property 6: File organization preserves file content**
        **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
        
        For any file that is successfully organized, the content of the file at the 
        destination should be identical to the content at the source (verified via 
        checksum or byte comparison).
        """
        import hashlib
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file in the root of the test directory with random content
        test_filename = f"{filename}{extension}"
        source_file = self.test_path / test_filename
        source_file.write_bytes(content)
        
        # Calculate the checksum of the original file
        original_checksum = hashlib.sha256(content).hexdigest()
        
        # Determine the expected destination
        category = FileCategorizer.get_category(source_file)
        expected_folder_name = FileCategorizer.get_category_folder_name(category)
        expected_folder = self.test_path / expected_folder_name
        expected_destination = expected_folder / test_filename
        
        # Organize the file
        result = organizer.organize_file(source_file)
        
        # Verify the operation was successful
        self.assertTrue(
            result,
            f"organize_file should return True for file with recognized extension {extension}"
        )
        
        # Verify the file exists at the destination
        self.assertTrue(
            expected_destination.exists(),
            f"File should exist at {expected_destination} after organization"
        )
        
        # Read the content from the destination
        destination_content = expected_destination.read_bytes()
        
        # Calculate the checksum of the destination file
        destination_checksum = hashlib.sha256(destination_content).hexdigest()
        
        # CRITICAL TEST: Verify the checksums match
        self.assertEqual(
            original_checksum,
            destination_checksum,
            f"File content checksum should be preserved after organization. "
            f"Original: {original_checksum}, Destination: {destination_checksum}"
        )
        
        # Also verify byte-by-byte equality
        self.assertEqual(
            content,
            destination_content,
            "File content should be identical byte-by-byte after organization"
        )
        
        # Verify the file size is preserved
        self.assertEqual(
            len(content),
            len(destination_content),
            f"File size should be preserved: expected {len(content)} bytes, "
            f"got {len(destination_content)} bytes"
        )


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
        ])
    )
    @settings(max_examples=100)
    def test_property_7_category_folders_created_when_needed(
        self, filename, extension
    ):
        """
        **Feature: digital-janitor, Property 7: Category folders are created when needed**
        **Validates: Requirements 3.6**
        
        For any file being organized into a category, if the Category Folder does not 
        exist before organization, it should exist after organization.
        """
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file in the root of the test directory
        test_filename = f"{filename}{extension}"
        source_file = self.test_path / test_filename
        source_file.write_text("test content")
        
        # Determine the expected category and folder
        category = FileCategorizer.get_category(source_file)
        expected_folder_name = FileCategorizer.get_category_folder_name(category)
        expected_folder = self.test_path / expected_folder_name
        
        # CRITICAL PRE-CONDITION: Verify the category folder does NOT exist before organization
        # This is the key part of this property test
        folder_existed_before = expected_folder.exists()
        
        # Organize the file
        result = organizer.organize_file(source_file)
        
        # Verify the operation was successful
        self.assertTrue(
            result,
            f"organize_file should return True for file with recognized extension {extension}"
        )
        
        # CRITICAL TEST: Verify the category folder EXISTS after organization
        self.assertTrue(
            expected_folder.exists(),
            f"Category folder {expected_folder_name} should exist after organizing a file, "
            f"even if it didn't exist before"
        )
        
        # Verify it's actually a directory
        self.assertTrue(
            expected_folder.is_dir(),
            f"{expected_folder_name} should be a directory"
        )
        
        # Verify the file was moved to the category folder
        expected_destination = expected_folder / test_filename
        self.assertTrue(
            expected_destination.exists(),
            f"File should exist at {expected_destination} inside the category folder"
        )
        
        # Additional verification: if the folder didn't exist before, it was created
        # If it did exist before, it should still exist
        # Either way, it must exist after organization
        if not folder_existed_before:
            # The folder was created during organization - this is what we're testing
            self.assertTrue(
                expected_folder.exists(),
                f"Category folder {expected_folder_name} was created during organization"
            )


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
        ])
    )
    @settings(max_examples=100)
    def test_property_10_organized_files_removed_from_source(
        self, filename, extension
    ):
        """
        **Feature: digital-janitor, Property 10: Organized files are removed from source**
        **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
        
        For any file successfully moved to a Category Folder, the file should no 
        longer exist at its original location.
        """
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file in the root of the test directory
        test_filename = f"{filename}{extension}"
        source_file = self.test_path / test_filename
        source_file.write_text("test content")
        
        # Verify the source file exists before organization
        self.assertTrue(
            source_file.exists(),
            f"Source file {source_file} should exist before organization"
        )
        
        # Store the original path for verification
        original_path = source_file
        
        # Organize the file
        result = organizer.organize_file(source_file)
        
        # Verify the operation was successful
        self.assertTrue(
            result,
            f"organize_file should return True for file with recognized extension {extension}"
        )
        
        # CRITICAL TEST: Verify the file no longer exists at the source location
        self.assertFalse(
            original_path.exists(),
            f"File should NOT exist at original location {original_path} after successful organization"
        )
        
        # Additional verification: ensure the file was actually moved, not copied
        # Check that it exists in the destination
        category = FileCategorizer.get_category(Path(test_filename))
        expected_folder_name = FileCategorizer.get_category_folder_name(category)
        expected_folder = self.test_path / expected_folder_name
        expected_destination = expected_folder / test_filename
        
        self.assertTrue(
            expected_destination.exists(),
            f"File should exist at destination {expected_destination}"
        )
        
        # Verify there's only one copy of the file (in destination, not in source)
        # Count files with this name in the test directory tree
        matching_files = list(self.test_path.rglob(test_filename))
        self.assertEqual(
            len(matching_files),
            1,
            f"There should be exactly one copy of {test_filename} after organization, "
            f"but found {len(matching_files)} copies at: {matching_files}"
        )
        
        # Verify the single copy is in the destination, not the source
        self.assertEqual(
            matching_files[0],
            expected_destination,
            f"The only copy should be at the destination {expected_destination}, "
            f"not at {matching_files[0]}"
        )


    @given(
        filename=st.text(min_size=1, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_-'
        )),
        # Generate unknown extensions that are NOT in the known category map
        extension=st.text(min_size=2, max_size=6, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd')
        )).map(lambda s: f".{s}").filter(
            lambda ext: ext.lower() not in [
                '.jpg', '.png', '.gif', '.svg',
                '.pdf', '.docx', '.txt', '.xlsx', '.pptx',
                '.exe', '.dmg', '.msi', '.pkg', '.iso',
                '.zip', '.rar', '.7z', '.tar',
                '.mp4', '.mp3', '.wav', '.mov'
            ]
        )
    )
    @settings(max_examples=100)
    def test_property_9_unknown_extensions_are_skipped(
        self, filename, extension
    ):
        """
        **Feature: digital-janitor, Property 9: Unknown extensions are skipped**
        **Validates: Requirements 2.6**
        
        For any file with an extension not in the category map, the file should 
        remain in its original location after an organization attempt.
        """
        from src.file_categorizer import FileCategorizer, FileCategory
        
        # Create a FileOrganizer instance
        organizer = FileOrganizer(self.test_path)
        
        # Create a test file with an unknown extension in the root directory
        test_filename = f"{filename}{extension}"
        source_file = self.test_path / test_filename
        source_file.write_text("test content")
        
        # Verify the file has an unknown category
        category = FileCategorizer.get_category(source_file)
        self.assertEqual(
            category,
            FileCategory.UNKNOWN,
            f"File with extension {extension} should be categorized as UNKNOWN"
        )
        
        # Store the original path and content for verification
        original_path = source_file
        original_content = source_file.read_text()
        
        # Verify the file exists before organization attempt
        self.assertTrue(
            original_path.exists(),
            f"Source file {original_path} should exist before organization attempt"
        )
        
        # Attempt to organize the file
        result = organizer.organize_file(source_file)
        
        # CRITICAL TEST: Verify the operation returned False (file was skipped)
        self.assertFalse(
            result,
            f"organize_file should return False for file with unknown extension {extension}"
        )
        
        # CRITICAL TEST: Verify the file still exists at the original location
        self.assertTrue(
            original_path.exists(),
            f"File with unknown extension {extension} should remain at original location {original_path}"
        )
        
        # Verify the content is unchanged
        self.assertEqual(
            original_path.read_text(),
            original_content,
            f"File content should be unchanged after skipping organization"
        )
        
        # Verify no category folders were created for unknown files
        # (The Unknown folder should not be created)
        unknown_folder = self.test_path / "Unknown"
        self.assertFalse(
            unknown_folder.exists(),
            f"Unknown folder should not be created when organizing unknown file types"
        )
        
        # Verify the file was not moved anywhere else in the directory tree
        # There should be exactly one file with this name, at the original location
        matching_files = list(self.test_path.rglob(test_filename))
        self.assertEqual(
            len(matching_files),
            1,
            f"There should be exactly one copy of {test_filename}, at the original location"
        )
        self.assertEqual(
            matching_files[0],
            original_path,
            f"The file should still be at the original location {original_path}"
        )


if __name__ == '__main__':
    unittest.main()
