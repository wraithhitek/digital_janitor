# Design Document: The Digital Janitor

## Overview

The Digital Janitor is a Python-based file organization automation tool that monitors a target directory (default: ~/Downloads) and automatically categorizes and moves files into appropriate sub-folders based on their file extensions. The system operates in two modes: one-time scan mode for organizing existing files, and real-time watch mode for continuous monitoring using the watchdog library.

The architecture follows a modular design with clear separation between file operations, categorization logic, monitoring, and CLI interface components.

## Architecture

The system is structured into four main layers:

1. **CLI Layer**: Handles command-line argument parsing, user interaction, and logging output
2. **Orchestration Layer**: Coordinates the overall workflow, managing both scan and watch modes
3. **Business Logic Layer**: Contains file categorization rules and collision resolution logic
4. **File Operations Layer**: Handles low-level filesystem operations (moving, renaming, directory creation)

```
┌─────────────────────────────────────┐
│         CLI Interface               │
│  (argparse, logging setup)          │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Orchestrator                   │
│  (scan mode / watch mode)           │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│    File Categorizer                 │
│  (extension → category mapping)     │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│    File Operations                  │
│  (move, rename, mkdir)              │
└─────────────────────────────────────┘
```

## Components and Interfaces

### 1. FileCategory (Enum)

An enumeration defining the supported file categories:
- `IMAGES`: Image files
- `DOCUMENTS`: Document files
- `INSTALLERS`: Installer files
- `ARCHIVES`: Archive files
- `MEDIA`: Media files
- `UNKNOWN`: Uncategorized files

### 2. FileCategorizer (Class)

**Responsibility**: Maps file extensions to categories

**Interface**:
```python
class FileCategorizer:
    CATEGORY_MAP: Dict[FileCategory, List[str]]
    
    @staticmethod
    def get_category(file_path: Path) -> FileCategory
    
    @staticmethod
    def get_category_folder_name(category: FileCategory) -> str
```

**Methods**:
- `get_category(file_path)`: Returns the FileCategory for a given file based on its extension
- `get_category_folder_name(category)`: Returns the folder name string for a category (e.g., "Images")

### 3. FileOrganizer (Class)

**Responsibility**: Handles file movement operations with collision detection and resolution

**Interface**:
```python
class FileOrganizer:
    def __init__(self, target_directory: Path)
    
    def organize_file(self, file_path: Path) -> bool
    
    def _resolve_collision(self, destination: Path) -> Path
    
    def _ensure_category_folder_exists(self, category: FileCategory) -> Path
```

**Methods**:
- `organize_file(file_path)`: Categorizes and moves a single file, returns success status
- `_resolve_collision(destination)`: Generates a unique filename by appending numeric suffixes
- `_ensure_category_folder_exists(category)`: Creates category folder if it doesn't exist

### 4. DirectoryScanner (Class)

**Responsibility**: Scans directory and processes existing files

**Interface**:
```python
class DirectoryScanner:
    def __init__(self, organizer: FileOrganizer)
    
    def scan_and_organize(self, target_directory: Path) -> int
```

**Methods**:
- `scan_and_organize(target_directory)`: Scans directory, organizes all files, returns count of processed files

### 5. FileEventHandler (watchdog.events.FileSystemEventHandler)

**Responsibility**: Handles real-time filesystem events from watchdog

**Interface**:
```python
class FileEventHandler(FileSystemEventHandler):
    def __init__(self, organizer: FileOrganizer)
    
    def on_created(self, event: FileSystemEvent) -> None
```

**Methods**:
- `on_created(event)`: Triggered when a new file is created, organizes the file

### 6. DirectoryWatcher (Class)

**Responsibility**: Manages real-time directory monitoring

**Interface**:
```python
class DirectoryWatcher:
    def __init__(self, organizer: FileOrganizer, target_directory: Path)
    
    def start_watching(self) -> None
    
    def stop_watching(self) -> None
```

**Methods**:
- `start_watching()`: Starts the watchdog observer and blocks until interrupted
- `stop_watching()`: Gracefully stops the observer

### 7. CLI Module

**Responsibility**: Command-line interface and application entry point

**Interface**:
```python
def parse_arguments() -> argparse.Namespace

def setup_logging() -> None

def validate_directory(path: Path) -> bool

def main() -> None
```

**Functions**:
- `parse_arguments()`: Parses command-line arguments (--path, --watch)
- `setup_logging()`: Configures logging to console with timestamps
- `validate_directory(path)`: Validates that the target directory exists
- `main()`: Application entry point, orchestrates scan or watch mode

## Data Models

### Configuration

```python
@dataclass
class Config:
    target_directory: Path
    watch_mode: bool
```

Holds runtime configuration parsed from command-line arguments.

### Category Mapping

```python
CATEGORY_MAP = {
    FileCategory.IMAGES: ['.jpg', '.png', '.gif', '.svg'],
    FileCategory.DOCUMENTS: ['.pdf', '.docx', '.txt', '.xlsx', '.pptx'],
    FileCategory.INSTALLERS: ['.exe', '.dmg', '.msi', '.pkg', '.iso'],
    FileCategory.ARCHIVES: ['.zip', '.rar', '.7z', '.tar'],
    FileCategory.MEDIA: ['.mp4', '.mp3', '.wav', '.mov']
}
```

Static mapping from categories to file extensions (case-insensitive).

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Extension to category mapping is correct and consistent

*For any* file with an extension in the category map (.jpg, .png, .gif, .svg, .pdf, .docx, .txt, .xlsx, .pptx, .exe, .dmg, .msi, .pkg, .iso, .zip, .rar, .7z, .tar, .mp4, .mp3, .wav, .mov), the file should be categorized to the correct FileCategory (IMAGES, DOCUMENTS, INSTALLERS, ARCHIVES, or MEDIA respectively), and repeated categorization should return the same result
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

### Property 2: Extension matching is case-insensitive

*For any* file extension in the category map, files with that extension in any case combination (upper, lower, mixed) should be categorized identically
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

### Property 3: Files are moved to correct category folders

*For any* file with a recognized extension, after organization the file should exist in the correct Category Folder (/Images for images, /Documents for documents, /Installers for installers, /Archives for archives, /Media for media)
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 4: Collision resolution produces unique filenames

*For any* destination path that already exists, the collision resolution algorithm should generate a new path that does not exist in the filesystem by appending numeric suffixes (_1, _2, _3, etc.)
**Validates: Requirements 4.1, 4.2, 4.3**

### Property 5: Collision resolution preserves extensions

*For any* file being renamed due to collision, the File Extension of the renamed file should match the File Extension of the original file
**Validates: Requirements 4.4**

### Property 6: File organization preserves file content

*For any* file that is successfully organized, the content of the file at the destination should be identical to the content at the source (verified via checksum or byte comparison)
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 7: Category folders are created when needed

*For any* file being organized into a category, if the Category Folder does not exist before organization, it should exist after organization
**Validates: Requirements 3.6**

### Property 8: Only root-level files are processed during scan

*For any* directory structure containing both root-level files and files in sub-folders, only the root-level files should be discovered and processed during a scan operation
**Validates: Requirements 1.3**

### Property 9: Unknown extensions are skipped

*For any* file with an extension not in the category map, the file should remain in its original location after an organization attempt
**Validates: Requirements 2.6**

### Property 10: Organized files are removed from source

*For any* file successfully moved to a Category Folder, the file should no longer exist at its original location
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 11: Watch mode organizes newly created files

*For any* file created in the Target Directory while in watch mode, the file should be categorized and moved to the appropriate Category Folder according to its extension
**Validates: Requirements 5.3**

### Property 12: Non-file events are ignored in watch mode

*For any* filesystem event that is not a file creation event (e.g., directory creation, file modification), the event should be ignored and no organization should occur
**Validates: Requirements 5.5**

## Error Handling

### Invalid Directory Path
- **Scenario**: User provides a non-existent directory path
- **Handling**: Log error message, display usage instructions, exit with non-zero status code

### Permission Errors
- **Scenario**: Insufficient permissions to read source file or write to destination
- **Handling**: Log error with file path and permission details, skip file, continue processing other files

### Disk Space Issues
- **Scenario**: Insufficient disk space to move file
- **Handling**: Log error, skip file, continue processing (file remains in original location)

### Watchdog Initialization Failure
- **Scenario**: Unable to start filesystem observer
- **Handling**: Log error with details, exit gracefully with non-zero status code

### Keyboard Interrupt (Ctrl+C)
- **Scenario**: User interrupts the program during watch mode
- **Handling**: Catch KeyboardInterrupt, stop observer gracefully, log shutdown message, exit cleanly

### File Access During Organization
- **Scenario**: File is locked or being written to when organization is attempted
- **Handling**: Log warning, retry after short delay (e.g., 0.5 seconds), skip if still inaccessible

### Invalid Filename Characters
- **Scenario**: Generated collision-resolved filename contains invalid characters
- **Handling**: Sanitize filename, ensure valid characters only, log warning if modifications made

## Testing Strategy

### Unit Testing

The system will use Python's built-in `unittest` framework for unit testing. Key areas for unit tests include:

1. **FileCategorizer Tests**:
   - Test each extension maps to correct category
   - Test case-insensitive extension matching
   - Test unknown extensions return UNKNOWN category
   - Test files without extensions

2. **Collision Resolution Tests**:
   - Test single collision generates _1 suffix
   - Test multiple collisions increment suffix correctly
   - Test extension preservation during renaming
   - Test edge cases (files with multiple dots, no extension)

3. **Directory Validation Tests**:
   - Test valid directory paths
   - Test non-existent paths
   - Test relative vs absolute paths

4. **CLI Argument Parsing Tests**:
   - Test default values
   - Test --path argument
   - Test --watch flag
   - Test invalid argument combinations

### Property-Based Testing

The system will use the `hypothesis` library for property-based testing. This approach will generate random test cases to verify universal properties hold across all inputs.

**Configuration**: Each property-based test will run a minimum of 100 iterations to ensure thorough coverage.

**Test Tagging**: Each property-based test will include a comment explicitly referencing the correctness property from this design document using the format: `**Feature: digital-janitor, Property {number}: {property_text}**`

Key property-based tests:

1. **Property 1 Test**: Generate random files with known extensions, verify consistent categorization
2. **Property 2 Test**: Generate random case variations of extensions, verify identical categorization
3. **Property 3 Test**: Generate random filenames, create collisions, verify uniqueness of resolved names
4. **Property 4 Test**: Generate random filenames with various extensions, verify extension preservation after collision resolution
5. **Property 5 Test**: Generate random file content, organize files, verify content integrity (using checksums)
6. **Property 6 Test**: Generate random categories, verify folder creation when organizing files
7. **Property 7 Test**: Generate directory structures with nested files, verify only root-level files processed
8. **Property 8 Test**: Generate random unknown extensions, verify files remain in place
9. **Property 9 Test**: Generate random files, organize them, verify source location is empty

### Integration Testing

Integration tests will verify end-to-end workflows:

1. **Scan Mode Integration**: Create temporary directory with mixed files, run scan, verify all files organized correctly
2. **Watch Mode Integration**: Start watcher, create files dynamically, verify real-time organization
3. **Collision Handling Integration**: Pre-populate category folders, add files with same names, verify collision resolution

### Test Utilities

Create helper functions for testing:
- `create_temp_file(path, content)`: Creates a temporary test file
- `create_test_directory_structure()`: Sets up a complete test environment
- `verify_file_moved(source, destination)`: Asserts file was moved correctly
- `cleanup_test_files()`: Removes all test artifacts

All tests will use temporary directories to avoid affecting the actual filesystem, and will clean up after execution.
