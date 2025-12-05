"""
Directory watching module for The Digital Janitor.

This module provides real-time directory monitoring functionality using
the watchdog library to detect and organize files as they are created.
"""

import logging
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent

from src.file_organizer import FileOrganizer

logger = logging.getLogger(__name__)


class FileEventHandler(FileSystemEventHandler):
    """
    Handles filesystem events from watchdog for real-time file organization.
    
    Extends watchdog's FileSystemEventHandler to process file creation events
    and automatically organize new files as they appear in the target directory.
    """
    
    def __init__(self, organizer: FileOrganizer):
        """
        Initialize the FileEventHandler.
        
        Args:
            organizer: FileOrganizer instance to use for organizing files
        """
        super().__init__()
        self.organizer = organizer
    
    def on_created(self, event: FileSystemEvent) -> None:
        """
        Handle file creation events.
        
        Called by watchdog when a new file or directory is created.
        Filters to process only file creation events (not directories)
        and organizes the newly created file.
        
        Args:
            event: FileSystemEvent containing information about the created item
        """
        # Ignore directory creation events
        if event.is_directory:
            return
        
        # Get the path of the created file
        file_path = Path(event.src_path)
        
        logger.info(f"Detected new file: {file_path.name}")
        
        # Small delay to allow file writing to complete
        # This helps avoid race conditions where we try to move a file
        # that's still being written
        time.sleep(0.1)
        
        try:
            # Organize the newly created file
            self.organizer.organize_file(file_path)
        except Exception as e:
            # Catch any unexpected errors to prevent the watcher from crashing
            logger.error(f"Error organizing file '{file_path.name}': {type(e).__name__}: {e}")
            logger.error("Watcher will continue monitoring...")


class DirectoryWatcher:
    """
    Manages real-time directory monitoring using watchdog Observer.
    
    Starts a watchdog observer to monitor a target directory for file
    creation events and automatically organizes new files as they appear.
    """
    
    def __init__(self, organizer: FileOrganizer, target_directory: Path):
        """
        Initialize the DirectoryWatcher.
        
        Args:
            organizer: FileOrganizer instance to use for organizing files
            target_directory: Path to the directory to monitor
        """
        self.organizer = organizer
        self.target_directory = Path(target_directory)
        self.observer = Observer()
        self.event_handler = FileEventHandler(organizer)
    
    def start_watching(self) -> None:
        """
        Start monitoring the target directory and block until interrupted.
        
        Starts the watchdog observer to monitor the target directory for
        file creation events. This method blocks until stop_watching() is
        called or a KeyboardInterrupt is received.
        """
        logger.info(f"Starting watch mode for directory: {self.target_directory}")
        logger.info("Monitoring for new files... (Press Ctrl+C to stop)")
        
        try:
            # Schedule the event handler for the target directory
            self.observer.schedule(
                self.event_handler,
                str(self.target_directory),
                recursive=False  # Only monitor root level, not subdirectories
            )
            
            # Start the observer
            self.observer.start()
            
        except PermissionError as e:
            logger.error(f"Permission denied starting watcher for '{self.target_directory}': {e}")
            logger.error("Cannot monitor directory - insufficient permissions")
            raise
        except OSError as e:
            logger.error(f"Error starting watcher for '{self.target_directory}': {e}")
            logger.error("Failed to initialize directory monitoring")
            raise
        except Exception as e:
            logger.error(f"Unexpected error starting watcher: {type(e).__name__}: {e}")
            raise
        
        try:
            # Keep the observer running until interrupted
            while self.observer.is_alive():
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
            self.stop_watching()
        except Exception as e:
            logger.error(f"Error during monitoring: {type(e).__name__}: {e}")
            self.stop_watching()
            raise
    
    def stop_watching(self) -> None:
        """
        Gracefully stop the directory monitoring.
        
        Stops the watchdog observer and waits for it to finish processing
        any pending events before returning.
        """
        try:
            logger.info("Stopping directory monitoring...")
            self.observer.stop()
            self.observer.join()
            logger.info("Digital Janitor shutdown complete")
        except Exception as e:
            logger.error(f"Error during shutdown: {type(e).__name__}: {e}")
            logger.info("Digital Janitor shutdown complete (with errors)")
