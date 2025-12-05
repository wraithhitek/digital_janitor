#!/usr/bin/env python3
"""
The Digital Janitor - Automated File Organization Tool

A local automation tool that automatically organizes files in a target directory
(default: ~/Downloads) by categorizing them based on file type and moving them
into labeled sub-folders.
"""

import argparse
import logging
import sys
from pathlib import Path


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments for the Digital Janitor.
    
    Returns:
        argparse.Namespace: Parsed arguments containing path and watch flag
    """
    parser = argparse.ArgumentParser(
        description='The Digital Janitor - Automated File Organization Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Organize ~/Downloads once
  %(prog)s --watch                  # Monitor ~/Downloads continuously
  %(prog)s --path /path/to/folder   # Organize specific directory
  %(prog)s --path /path --watch     # Monitor specific directory
        """
    )
    
    # Default path is ~/Downloads (will be expanded)
    default_path = Path.home() / 'Downloads'
    
    parser.add_argument(
        '--path',
        type=Path,
        default=default_path,
        help=f'Directory to organize (default: {default_path})'
    )
    
    parser.add_argument(
        '--watch',
        action='store_true',
        help='Enable real-time monitoring mode (continuously watch for new files)'
    )
    
    return parser.parse_args()


def validate_directory(path: Path) -> bool:
    """
    Validate that the specified directory path exists.
    
    Args:
        path: Path object to validate
        
    Returns:
        bool: True if directory exists and is valid, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    if not path.exists():
        logger.error(f"Error: Directory does not exist: {path}")
        return False
    
    if not path.is_dir():
        logger.error(f"Error: Path is not a directory: {path}")
        return False
    
    return True


def setup_logging() -> None:
    """
    Configure the logging system with console handler and timestamp format.
    
    Sets up logging to output to console with timestamps and appropriate
    formatting for clear, human-readable messages.
    """
    # Configure logging format with timestamp
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configure root logger
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[logging.StreamHandler(sys.stdout)]
    )


def main():
    """Main entry point for the Digital Janitor application."""
    # Set up logging first
    setup_logging()
    
    logger = logging.getLogger(__name__)
    logger.info("Digital Janitor - File Organization Tool")
    
    try:
        # Parse command-line arguments
        args = parse_arguments()
        
        # Validate the target directory
        if not validate_directory(args.path):
            logger.error("Please provide a valid directory path.")
            sys.exit(1)
        
        # Log the active configuration
        logger.info(f"Target directory: {args.path}")
        if args.watch:
            logger.info("Mode: Real-time monitoring (watch mode)")
        else:
            logger.info("Mode: One-time scan")
        
        # Initialize FileOrganizer with target directory
        from src.file_organizer import FileOrganizer
        organizer = FileOrganizer(args.path)
        
        # Branch logic based on mode
        if args.watch:
            # Watch mode: start real-time monitoring
            from src.directory_watcher import DirectoryWatcher
            watcher = DirectoryWatcher(organizer, args.path)
            
            try:
                watcher.start_watching()
            except KeyboardInterrupt:
                # Graceful shutdown on Ctrl+C
                logger.info("Shutting down Digital Janitor...")
                watcher.stop_watching()
            except PermissionError:
                logger.error("Failed to start watch mode due to permission issues")
                sys.exit(1)
            except OSError as e:
                logger.error(f"Failed to start watch mode: {e}")
                sys.exit(1)
        else:
            # Scan mode: one-time directory scan
            from src.directory_scanner import DirectoryScanner
            scanner = DirectoryScanner(organizer)
            
            try:
                scanner.scan_and_organize(args.path)
                logger.info("Digital Janitor scan complete")
            except Exception as e:
                logger.error(f"Error during scan: {type(e).__name__}: {e}")
                sys.exit(1)
    
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {type(e).__name__}: {e}")
        logger.error("Digital Janitor terminated due to error")
        sys.exit(1)


if __name__ == "__main__":
    main()
