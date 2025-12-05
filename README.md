# Digital Janitor 🧹

An automated file organization tool that keeps your Downloads folder (or any directory) clean and organized by automatically categorizing and moving files into labeled sub-folders.

## Overview

Digital Janitor monitors your target directory and automatically organizes files based on their type. It can run as a one-time scan or continuously watch for new files in real-time. Say goodbye to cluttered Downloads folders!

## Features

- **Automatic File Categorization**: Intelligently sorts files into categories:
  - 📸 Images (`.jpg`, `.png`, `.gif`, `.svg`)
  - 📄 Documents (`.pdf`, `.docx`, `.txt`, `.xlsx`, `.pptx`)
  - 💿 Installers (`.exe`, `.dmg`, `.msi`, `.pkg`, `.iso`)
  - 📦 Archives (`.zip`, `.rar`, `.7z`, `.tar`)
  - 🎵 Media (`.mp4`, `.mp3`, `.wav`, `.mov`)

- **Real-Time Monitoring**: Watch mode continuously monitors for new files and organizes them instantly
- **Smart Collision Handling**: Automatically renames files to prevent overwrites (e.g., `resume.pdf` → `resume_1.pdf`)
- **Flexible Configuration**: Organize any directory, not just Downloads
- **Comprehensive Logging**: Clear, timestamped logs of all operations
- **Safe Operations**: Validates paths, handles errors gracefully, and preserves your files

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd digital-janitor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Commands

**One-time scan of Downloads folder:**
```bash
python digital_janitor.py
```

**Monitor Downloads folder continuously:**
```bash
python digital_janitor.py --watch
```

**Organize a specific directory:**
```bash
python digital_janitor.py --path /path/to/folder
```

**Monitor a specific directory:**
```bash
python digital_janitor.py --path /path/to/folder --watch
```

### Command-Line Options

- `--path PATH`: Specify the directory to organize (default: `~/Downloads`)
- `--watch`: Enable real-time monitoring mode

### Stopping the Tool

When running in watch mode, press `Ctrl+C` to gracefully shut down the Digital Janitor.

## How It Works

1. **Scanning**: The tool scans the target directory for files (skips sub-folders)
2. **Categorization**: Each file is categorized based on its extension
3. **Organization**: Files are moved to appropriate category folders:
   - `Images/`
   - `Documents/`
   - `Installers/`
   - `Archives/`
   - `Media/`
4. **Collision Resolution**: If a file with the same name exists, a numeric suffix is added
5. **Logging**: All actions are logged with timestamps for transparency

## Project Structure

```
digital-janitor/
├── digital_janitor.py          # Main entry point
├── src/
│   ├── directory_scanner.py    # One-time directory scanning
│   ├── directory_watcher.py    # Real-time file monitoring
│   ├── file_categorizer.py     # File type categorization logic
│   └── file_organizer.py       # File moving and collision handling
├── tests/                      # Comprehensive test suite
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Requirements

- Python 3.7+
- watchdog (for real-time monitoring)

## Testing

The project includes comprehensive unit tests and property-based tests:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov=digital_janitor

# Run specific test file
pytest tests/test_file_organizer.py
```

## Examples

### Example 1: Clean up Downloads once
```bash
python digital_janitor.py
```
Output:
```
2024-12-05 10:30:15 - INFO - Digital Janitor - File Organization Tool
2024-12-05 10:30:15 - INFO - Target directory: /Users/username/Downloads
2024-12-05 10:30:15 - INFO - Mode: One-time scan
2024-12-05 10:30:15 - INFO - Created category folder: Images/
2024-12-05 10:30:15 - INFO - Moved 'vacation.jpg' to Images/
2024-12-05 10:30:15 - INFO - Moved 'report.pdf' to Documents/
2024-12-05 10:30:15 - INFO - Scanned 15 files, organized 12 files
```

### Example 2: Continuous monitoring
```bash
python digital_janitor.py --watch
```
The tool will run continuously, organizing new files as they appear.

## Error Handling

Digital Janitor handles various error conditions gracefully:
- **Missing directories**: Validates paths before starting
- **Permission errors**: Logs clear error messages
- **File locks**: Retries operations for transient errors
- **Invalid filenames**: Sanitizes filenames to ensure compatibility
- **Disk space**: Detects and reports insufficient space issues

## Contributing

Contributions are welcome! Please ensure all tests pass before submitting a pull request.

## License

[Add your license here]

## Acknowledgments

Built with:
- [watchdog](https://github.com/gorakhargosh/watchdog) - Python library for monitoring filesystem events
- [pytest](https://pytest.org/) - Testing framework
- [hypothesis](https://hypothesis.readthedocs.io/) - Property-based testing library
