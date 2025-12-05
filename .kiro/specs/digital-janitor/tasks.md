# Implementation Plan: The Digital Janitor

- [x] 1. Set up project structure and dependencies





  - Create main project directory structure (src/, tests/)
  - Create requirements.txt with dependencies: watchdog, hypothesis
  - Create main entry point script (digital_janitor.py or main.py)
  - _Requirements: 8.1_

- [x] 2. Implement file categorization logic





  - Create FileCategory enum with categories: IMAGES, DOCUMENTS, INSTALLERS, ARCHIVES, MEDIA, UNKNOWN
  - Create FileCategorizer class with CATEGORY_MAP dictionary mapping extensions to categories
  - Implement get_category() method to return FileCategory based on file extension (case-insensitive)
  - Implement get_category_folder_name() method to return folder name string for each category
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6_

- [x] 2.1 Write property test for extension to category mapping








  - **Property 1: Extension to category mapping is correct and consistent**
  - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**


- [x] 2.2 Write property test for case-insensitive extension matching







  - **Property 2: Extension matching is case-insensitive**
  - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

- [x] 3. Implement collision resolution logic





  - Create FileOrganizer class with target_directory attribute
  - Implement _resolve_collision() method that appends numeric suffixes (_1, _2, etc.) to generate unique filenames
  - Ensure extension preservation during collision resolution
  - Implement _ensure_category_folder_exists() method to create category folders as needed
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 3.6_

- [x] 3.1 Write property test for collision resolution uniqueness






  - **Property 4: Collision resolution produces unique filenames**
  - **Validates: Requirements 4.1, 4.2, 4.3**

- [x] 3.2 Write property test for extension preservation during collision















  - **Property 5: Collision resolution preserves extensions**
  - **Validates: Requirements 4.4**

- [x] 4. Implement file organization operations





  - Implement organize_file() method in FileOrganizer class
  - Use FileCategorizer to determine file category
  - Move file to appropriate category folder using shutil.move()
  - Handle collisions by calling _resolve_collision()
  - Return success/failure status
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3_

- [x] 4.1 Write property test for correct category folder placement






  - **Property 3: Files are moved to correct category folders**
  - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**


- [x] 4.2 Write property test for file content preservation








  - **Property 6: File organization preserves file content**
  - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

- [x] 4.3 Write property test for category folder creation






  - **Property 7: Category folders are created when needed**
  - **Validates: Requirements 3.6**

- [x] 4.4 Write property test for source file removal






  - **Property 10: Organized files are removed from source**
  - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

- [x] 4.5 Write property test for unknown extension handling






  - **Property 9: Unknown extensions are skipped**
  - **Validates: Requirements 2.6**

- [x] 5. Implement directory scanning functionality





  - Create DirectoryScanner class with FileOrganizer dependency
  - Implement scan_and_organize() method to iterate through files in target directory
  - Use pathlib.Path.iterdir() to list directory contents
  - Filter to process only files (not directories) at root level
  - Call organize_file() for each discovered file
  - Return count of processed files
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [x] 5.1 Write property test for root-level file processing





  - **Property 8: Only root-level files are processed during scan**
  - **Validates: Requirements 1.3**

- [x] 6. Implement real-time directory watching





  - Create FileEventHandler class extending watchdog.events.FileSystemEventHandler
  - Implement on_created() method to handle file creation events
  - Filter events to process only file creation (not directories or other events)
  - Call organize_file() when new file is detected
  - Create DirectoryWatcher class to manage watchdog Observer
  - Implement start_watching() method to start observer and block until interrupted
  - Implement stop_watching() method for graceful shutdown
  - _Requirements: 5.1, 5.3, 5.5_


- [x] 6.1 Write property test for watch mode file organization





  - **Property 11: Watch mode organizes newly created files**
  - **Validates: Requirements 5.3**


- [x] 6.2 Write property test for non-file event filtering




  - **Property 12: Non-file events are ignored in watch mode**
  - **Validates: Requirements 5.5**

- [x] 7. Implement logging system





  - Configure Python logging module with console handler
  - Set up timestamp format for log messages
  - Add logging calls for: startup, directory validation, file operations, collisions, errors, shutdown
  - Use appropriate log levels (INFO for operations, ERROR for failures, WARNING for skipped files)
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 1.4, 3.7, 4.5, 6.4_

- [x] 8. Implement CLI interface and argument parsing




  - Use argparse to define command-line arguments: --path (directory path), --watch (flag for watch mode)
  - Set default path to ~/Downloads (expand user home directory)
  - Implement parse_arguments() function to parse and return arguments
  - Implement validate_directory() function to check if path exists
  - Handle invalid directory with error message and exit
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 8.2, 8.3, 8.4_

- [x] 9. Implement main application orchestration





  - Create main() function as entry point
  - Parse command-line arguments
  - Validate target directory
  - Initialize FileOrganizer with target directory
  - Branch logic: if --watch flag, start DirectoryWatcher; otherwise run DirectoryScanner
  - Handle KeyboardInterrupt (Ctrl+C) for graceful shutdown in watch mode
  - Log startup configuration and shutdown messages
  - _Requirements: 6.1, 6.2, 8.1, 8.5_

- [x] 10. Add error handling for edge cases




  - Add try-except blocks for permission errors during file operations
  - Handle disk space issues gracefully
  - Add retry logic for files being written during organization attempt
  - Sanitize filenames if needed for invalid characters
  - Log all errors with appropriate detail
  - _Requirements: All error handling scenarios from design document_

- [x] 11. Create test utilities and fixtures








  - Create helper functions: create_temp_file(), create_test_directory_structure(), verify_file_moved(), cleanup_test_files()
  - Set up temporary directory management for tests
  - Create fixtures for common test scenarios (mixed file types, collision scenarios, nested directories)
  - _Requirements: Testing infrastructure_

- [x] 12. Checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.
