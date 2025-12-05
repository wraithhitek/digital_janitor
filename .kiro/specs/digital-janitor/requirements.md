# Requirements Document

## Introduction

The Digital Janitor is a local automation tool designed to automatically organize files in a user's Downloads folder (or any specified directory) by categorizing them based on file type and moving them into labeled sub-folders. The system monitors the target directory in real-time and organizes files as they appear, eliminating the need for manual file management.

## Glossary

- **Digital Janitor**: The automated file organization system
- **Target Directory**: The directory being monitored for file organization (default: ~/Downloads)
- **Category Folder**: A sub-folder within the Target Directory designated for a specific file type category (e.g., /Images, /Documents)
- **File Extension**: The suffix of a filename that indicates its type (e.g., .pdf, .jpg)
- **Collision**: A situation where a file with the same name already exists in the destination Category Folder
- **Watchdog**: A Python library that monitors filesystem events in real-time
- **CLI**: Command Line Interface through which users interact with the system

## Requirements

### Requirement 1

**User Story:** As a user, I want the system to scan a specific directory for files, so that I can organize my existing downloads without manual sorting.

#### Acceptance Criteria

1. WHEN the Digital Janitor starts, THE Digital Janitor SHALL scan the Target Directory for all files
2. WHEN scanning the Target Directory, THE Digital Janitor SHALL identify each file's File Extension
3. WHEN the Target Directory contains sub-folders, THE Digital Janitor SHALL skip sub-folders and process only files in the root level
4. WHEN the scan completes, THE Digital Janitor SHALL log the total number of files discovered to the CLI

### Requirement 2

**User Story:** As a user, I want files to be automatically categorized by type, so that similar files are grouped together logically.

#### Acceptance Criteria

1. WHEN a file has a File Extension of .jpg, .png, .gif, or .svg, THE Digital Janitor SHALL categorize it as an image file
2. WHEN a file has a File Extension of .pdf, .docx, .txt, .xlsx, or .pptx, THE Digital Janitor SHALL categorize it as a document file
3. WHEN a file has a File Extension of .exe, .dmg, .msi, .pkg, or .iso, THE Digital Janitor SHALL categorize it as an installer file
4. WHEN a file has a File Extension of .zip, .rar, .7z, or .tar, THE Digital Janitor SHALL categorize it as an archive file
5. WHEN a file has a File Extension of .mp4, .mp3, .wav, or .mov, THE Digital Janitor SHALL categorize it as a media file
6. WHEN a file has a File Extension not matching any defined category, THE Digital Janitor SHALL skip the file and log a message to the CLI

### Requirement 3

**User Story:** As a user, I want categorized files to be moved into appropriate sub-folders, so that my directory structure remains organized.

#### Acceptance Criteria

1. WHEN the Digital Janitor categorizes a file as an image, THE Digital Janitor SHALL move the file to the /Images Category Folder within the Target Directory
2. WHEN the Digital Janitor categorizes a file as a document, THE Digital Janitor SHALL move the file to the /Documents Category Folder within the Target Directory
3. WHEN the Digital Janitor categorizes a file as an installer, THE Digital Janitor SHALL move the file to the /Installers Category Folder within the Target Directory
4. WHEN the Digital Janitor categorizes a file as an archive, THE Digital Janitor SHALL move the file to the /Archives Category Folder within the Target Directory
5. WHEN the Digital Janitor categorizes a file as media, THE Digital Janitor SHALL move the file to the /Media Category Folder within the Target Directory
6. WHEN a Category Folder does not exist, THE Digital Janitor SHALL create the Category Folder before moving the file
7. WHEN a file is moved successfully, THE Digital Janitor SHALL log the action to the CLI

### Requirement 4

**User Story:** As a user, I want the system to handle filename collisions safely, so that I never lose existing files due to overwrites.

#### Acceptance Criteria

1. WHEN a file with the same name exists in the destination Category Folder, THE Digital Janitor SHALL detect the Collision before moving the file
2. WHEN a Collision is detected, THE Digital Janitor SHALL rename the file being moved by appending a numeric suffix (e.g., resume.pdf becomes resume_1.pdf)
3. WHEN a renamed file still causes a Collision, THE Digital Janitor SHALL increment the numeric suffix until a unique filename is found
4. WHEN renaming a file, THE Digital Janitor SHALL preserve the original File Extension
5. WHEN a Collision is resolved, THE Digital Janitor SHALL log the renamed filename to the CLI

### Requirement 5

**User Story:** As a user, I want the system to monitor my directory in real-time, so that new files are organized automatically as they appear.

#### Acceptance Criteria

1. WHEN the Digital Janitor starts in automation mode, THE Digital Janitor SHALL use the Watchdog library to monitor the Target Directory for filesystem events
2. WHEN a new file is created in the Target Directory, THE Digital Janitor SHALL detect the creation event within 1 second
3. WHEN a file creation event is detected, THE Digital Janitor SHALL categorize and move the file according to Requirements 2, 3, and 4
4. WHEN monitoring the Target Directory, THE Digital Janitor SHALL continue running until explicitly stopped by the user
5. WHEN a filesystem event occurs for a sub-folder or non-file entity, THE Digital Janitor SHALL ignore the event

### Requirement 6

**User Story:** As a user, I want to configure which directory to organize, so that I can use the tool for folders other than Downloads.

#### Acceptance Criteria

1. WHEN the user starts the Digital Janitor without specifying a directory, THE Digital Janitor SHALL default to the ~/Downloads directory
2. WHEN the user provides a directory path as a command-line argument, THE Digital Janitor SHALL use the specified directory as the Target Directory
3. WHEN the specified Target Directory does not exist, THE Digital Janitor SHALL log an error message and terminate
4. WHEN the Target Directory path is validated, THE Digital Janitor SHALL log the active Target Directory to the CLI

### Requirement 7

**User Story:** As a user, I want clear logging of all actions, so that I can understand what the system is doing and troubleshoot issues.

#### Acceptance Criteria

1. WHEN the Digital Janitor performs any file operation, THE Digital Janitor SHALL log the action with a timestamp to the CLI
2. WHEN the Digital Janitor encounters an error, THE Digital Janitor SHALL log the error message with details to the CLI
3. WHEN the Digital Janitor starts, THE Digital Janitor SHALL log the startup message and configuration to the CLI
4. WHEN the Digital Janitor is monitoring in real-time, THE Digital Janitor SHALL log a message indicating active monitoring status
5. WHEN logging messages, THE Digital Janitor SHALL use clear, human-readable language

### Requirement 8

**User Story:** As a user, I want a simple command-line interface, so that I can easily run the tool without complex setup.

#### Acceptance Criteria

1. WHEN the user executes the Digital Janitor script, THE Digital Janitor SHALL start with a single Python command
2. WHEN the user provides the --watch flag, THE Digital Janitor SHALL enter real-time monitoring mode
3. WHEN the user provides the --path flag with a directory, THE Digital Janitor SHALL use that directory as the Target Directory
4. WHEN the user provides invalid command-line arguments, THE Digital Janitor SHALL display usage instructions and terminate
5. WHEN the user presses Ctrl+C during monitoring, THE Digital Janitor SHALL gracefully shut down and log a termination message
