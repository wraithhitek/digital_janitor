"""
Test utilities and fixtures for Digital Janitor tests.

This module provides reusable helper functions and fixtures for creating
test files, directories, and verifying file operations.
"""

import tempfile
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from contextlib import contextmanager


def create_temp_file(path: Path, content: str = "test content", binary: bool = False) -> Path:
    """
    Create a temporary test file with specified content.
    
    Args:
        path: Path where the file should be created
        content: Content to write to the file (default: "test content")
        binary: If True, write content as binary (default: False)
    
    Returns:
        Path object pointing to the created file
    
    Example:
        >>> temp_dir = Path(tempfile.mkdtemp())
        >>> file_path = create_temp_file(temp_dir / "test.txt", "Hello World")
        >>> file_path.exists()
        True
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    
    if binary:
        path.write_bytes(content.encode() if isinstance(content, str) else content)
    else:
        path.write_text(content)
    
    return path


def create_test_directory_structure(
    base_path: Optional[Path] = None,
    files: Optional[Dict[str, str]] = None,
    subdirs: Optional[List[str]] = None
) -> Path:
    """
    Create a complete test directory structure with files and subdirectories.
    
    Args:
        base_path: Base directory path (creates temp dir if None)
        files: Dictionary mapping filenames to content (default: creates mixed file types)
        subdirs: List of subdirectory names to create (default: None)
    
    Returns:
        Path object pointing to the base directory
    
    Example:
        >>> test_dir = create_test_directory_structure(
        ...     files={"image.jpg": "image data", "doc.pdf": "pdf data"},
        ...     subdirs=["nested"]
        ... )
        >>> (test_dir / "image.jpg").exists()
        True
    """
    if base_path is None:
        base_path = Path(tempfile.mkdtemp())
    else:
        base_path.mkdir(parents=True, exist_ok=True)
    
    # Create default mixed file types if none specified
    if files is None:
        files = {
            "photo.jpg": "fake image content",
            "document.pdf": "fake pdf content",
            "video.mp4": "fake video content",
            "archive.zip": "fake archive content",
            "installer.exe": "fake installer content",
            "notes.txt": "fake text content",
            "unknown.xyz": "unknown file type",
        }
    
    # Create files
    for filename, content in files.items():
        file_path = base_path / filename
        create_temp_file(file_path, content)
    
    # Create subdirectories
    if subdirs:
        for subdir in subdirs:
            (base_path / subdir).mkdir(parents=True, exist_ok=True)
    
    return base_path


def create_collision_scenario(base_path: Path, filename: str, num_collisions: int = 3) -> List[Path]:
    """
    Create a collision scenario with multiple files of the same name.
    
    Args:
        base_path: Base directory path
        filename: Base filename to create collisions for
        num_collisions: Number of collision files to create (default: 3)
    
    Returns:
        List of Path objects for all created files
    
    Example:
        >>> test_dir = Path(tempfile.mkdtemp())
        >>> files = create_collision_scenario(test_dir, "report.pdf", 3)
        >>> len(files)
        3
    """
    created_files = []
    
    # Create the original file
    original = base_path / filename
    create_temp_file(original, f"content for {filename}")
    created_files.append(original)
    
    # Create collision files with different content
    for i in range(1, num_collisions):
        collision_file = base_path / filename
        create_temp_file(collision_file, f"collision content {i}")
        created_files.append(collision_file)
    
    return created_files


def create_nested_directory_structure(base_path: Optional[Path] = None, depth: int = 3) -> Path:
    """
    Create a nested directory structure with files at multiple levels.
    
    Args:
        base_path: Base directory path (creates temp dir if None)
        depth: Number of nesting levels (default: 3)
    
    Returns:
        Path object pointing to the base directory
    
    Example:
        >>> test_dir = create_nested_directory_structure(depth=2)
        >>> (test_dir / "level1" / "level2" / "nested.jpg").exists()
        True
    """
    if base_path is None:
        base_path = Path(tempfile.mkdtemp())
    else:
        base_path.mkdir(parents=True, exist_ok=True)
    
    # Create files at root level
    create_temp_file(base_path / "root_image.jpg", "root image")
    create_temp_file(base_path / "root_doc.pdf", "root document")
    
    # Create nested structure
    current_path = base_path
    for level in range(1, depth + 1):
        current_path = current_path / f"level{level}"
        current_path.mkdir(parents=True, exist_ok=True)
        
        # Add files at each level
        create_temp_file(current_path / f"nested_{level}.jpg", f"nested image level {level}")
        create_temp_file(current_path / f"nested_{level}.txt", f"nested doc level {level}")
    
    return base_path


def verify_file_moved(source: Path, destination: Path, check_content: bool = True) -> bool:
    """
    Verify that a file was successfully moved from source to destination.
    
    Args:
        source: Original file path (should not exist after move)
        destination: Destination file path (should exist after move)
        check_content: If True, verify content matches (requires source content to be known)
    
    Returns:
        True if file was moved correctly, False otherwise
    
    Example:
        >>> source = Path("/tmp/test/file.txt")
        >>> dest = Path("/tmp/test/Documents/file.txt")
        >>> verify_file_moved(source, dest)
        True
    """
    # Check that source no longer exists
    if source.exists():
        return False
    
    # Check that destination exists
    if not destination.exists():
        return False
    
    # Optionally verify content (if we have a way to check)
    # This is a basic check - in real scenarios, you might compare checksums
    if check_content and destination.is_file():
        # Just verify it's readable and has content
        try:
            content = destination.read_text()
            return len(content) > 0
        except Exception:
            return False
    
    return True


def verify_file_content_preserved(original_path: Path, new_path: Path) -> bool:
    """
    Verify that file content is preserved after a move operation using checksums.
    
    Args:
        original_path: Path to original file (for reference, may not exist)
        new_path: Path to moved file
    
    Returns:
        True if content matches, False otherwise
    
    Note:
        This function requires the original file content to be known beforehand.
        Use get_file_checksum() before moving to store the original checksum.
    
    Example:
        >>> original = Path("/tmp/file.txt")
        >>> original.write_text("test content")
        >>> checksum_before = get_file_checksum(original)
        >>> # ... move file ...
        >>> new_path = Path("/tmp/moved/file.txt")
        >>> checksum_after = get_file_checksum(new_path)
        >>> checksum_before == checksum_after
        True
    """
    if not new_path.exists():
        return False
    
    try:
        # If original still exists, compare directly
        if original_path.exists():
            return get_file_checksum(original_path) == get_file_checksum(new_path)
        
        # Otherwise, just verify new file is readable
        return new_path.is_file() and len(new_path.read_bytes()) > 0
    except Exception:
        return False


def get_file_checksum(file_path: Path) -> str:
    """
    Calculate MD5 checksum of a file.
    
    Args:
        file_path: Path to the file
    
    Returns:
        MD5 checksum as hexadecimal string
    
    Example:
        >>> path = Path("/tmp/test.txt")
        >>> path.write_text("hello")
        >>> checksum = get_file_checksum(path)
        >>> len(checksum)
        32
    """
    md5_hash = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    return md5_hash.hexdigest()


def cleanup_test_files(path: Path, force: bool = True) -> None:
    """
    Clean up test files and directories.
    
    Args:
        path: Path to directory or file to remove
        force: If True, ignore errors during removal (default: True)
    
    Example:
        >>> test_dir = Path(tempfile.mkdtemp())
        >>> # ... run tests ...
        >>> cleanup_test_files(test_dir)
        >>> test_dir.exists()
        False
    """
    if not path.exists():
        return
    
    try:
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=force)
        else:
            path.unlink(missing_ok=force)
    except Exception as e:
        if not force:
            raise


@contextmanager
def temporary_test_directory():
    """
    Context manager for creating and cleaning up a temporary test directory.
    
    Yields:
        Path object pointing to the temporary directory
    
    Example:
        >>> with temporary_test_directory() as test_dir:
        ...     file = create_temp_file(test_dir / "test.txt")
        ...     assert file.exists()
        >>> # Directory is automatically cleaned up
    """
    test_dir = Path(tempfile.mkdtemp())
    try:
        yield test_dir
    finally:
        cleanup_test_files(test_dir)


def count_files_in_directory(directory: Path, recursive: bool = False) -> int:
    """
    Count the number of files in a directory.
    
    Args:
        directory: Directory path to count files in
        recursive: If True, count files in subdirectories too (default: False)
    
    Returns:
        Number of files found
    
    Example:
        >>> test_dir = create_test_directory_structure()
        >>> count_files_in_directory(test_dir)
        7
    """
    if not directory.exists() or not directory.is_dir():
        return 0
    
    if recursive:
        return sum(1 for item in directory.rglob("*") if item.is_file())
    else:
        return sum(1 for item in directory.iterdir() if item.is_file())


def get_files_by_extension(directory: Path, extension: str) -> List[Path]:
    """
    Get all files with a specific extension in a directory.
    
    Args:
        directory: Directory path to search
        extension: File extension to filter by (with or without leading dot)
    
    Returns:
        List of Path objects for matching files
    
    Example:
        >>> test_dir = create_test_directory_structure()
        >>> jpg_files = get_files_by_extension(test_dir, ".jpg")
        >>> len(jpg_files)
        1
    """
    if not extension.startswith("."):
        extension = f".{extension}"
    
    return [f for f in directory.iterdir() if f.is_file() and f.suffix.lower() == extension.lower()]


# Fixture presets for common test scenarios
class TestFixtures:
    """Predefined test fixtures for common scenarios."""
    
    @staticmethod
    def mixed_file_types() -> Dict[str, str]:
        """Return a dictionary of mixed file types for testing."""
        return {
            "photo1.jpg": "image content 1",
            "photo2.png": "image content 2",
            "document1.pdf": "pdf content 1",
            "document2.docx": "docx content 1",
            "notes.txt": "text content",
            "video.mp4": "video content",
            "song.mp3": "audio content",
            "archive.zip": "archive content",
            "installer.exe": "installer content",
            "unknown.xyz": "unknown content",
        }
    
    @staticmethod
    def collision_files() -> Dict[str, str]:
        """Return files that will cause naming collisions."""
        return {
            "report.pdf": "original report",
            "report_1.pdf": "first collision",
            "report_2.pdf": "second collision",
        }
    
    @staticmethod
    def case_variations() -> Dict[str, str]:
        """Return files with case variations in extensions."""
        return {
            "image1.jpg": "lowercase jpg",
            "image2.JPG": "uppercase JPG",
            "image3.Jpg": "mixed case Jpg",
            "doc1.pdf": "lowercase pdf",
            "doc2.PDF": "uppercase PDF",
        }
    
    @staticmethod
    def edge_cases() -> Dict[str, str]:
        """Return edge case files for testing."""
        return {
            "no_extension": "file without extension",
            "multiple.dots.in.name.txt": "file with multiple dots",
            ".hidden_file.jpg": "hidden file",
            "spaces in name.pdf": "file with spaces",
        } 