"""
Folder Watcher Service.

Responsibility:
- Monitor the target directory for newly created or dropped PDF files.
- Automatically execute the pipeline on the new PDF file immediately.
- Operates in the background without needing a scheduled timer.
"""

import os
import sys
import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Fallback path if not configured or passed as argument
DEFAULT_WATCH_DIR = r"C:\Users\Samarth\Downloads\std room reports\std room reports"

class PDFHandler(FileSystemEventHandler):
    """
    Event handler that triggers the main parser script on new or modified PDF files.
    """
    def __init__(self, script_path: str):
        self.script_path = script_path
        self.last_processed = {}  # Cooldown tracker {file_path: timestamp}

    def process_event(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".pdf"):
            current_time = time.time()
            # Cooldown of 10 seconds to prevent duplicate runs for the same file operation
            last_time = self.last_processed.get(event.src_path, 0)
            if current_time - last_time < 10.0:
                return
            
            self.last_processed[event.src_path] = current_time
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] PDF event detected ({event.event_type}): {os.path.basename(event.src_path)}")
            
            # Wait briefly (1 second) to ensure file write/transfer is fully completed
            time.sleep(1.0)
            
            try:
                # Trigger main.py with the path of the PDF file
                result = subprocess.run(
                    [sys.executable, self.script_path, event.src_path],
                    capture_output=True,
                    text=True,
                    check=True
                )
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Success processing: {os.path.basename(event.src_path)}")
                if "SUCCESS" in result.stdout or "Successfully" in result.stdout:
                    print(result.stdout.strip())
            except subprocess.CalledProcessError as e:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ERROR processing {os.path.basename(event.src_path)}:")
                print(e.stderr or e.stdout)
            except Exception as e:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Unexpected error: {e}")

    def on_created(self, event):
        self.process_event(event)

    def on_modified(self, event):
        self.process_event(event)

    def on_any_event(self, event):
        if not event.is_directory:
            print(f"[DEBUG EVENT] File: {os.path.basename(event.src_path)} | Action: {event.event_type}")

def main():

    # Find script path relative to this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(current_dir, "main.py")
    
    # Try to load watch directory
    watch_dir = DEFAULT_WATCH_DIR
    try:
        from src.config_manager import ConfigManager
        config = ConfigManager(os.path.join(current_dir, "config", "settings.yaml"))
        configured_dir = config.get("paths.watch_dir")
        if configured_dir and os.path.exists(configured_dir):
            watch_dir = configured_dir
        else:
            # Fall back to main.py's INPUT_FILE_PATH
            import main
            if hasattr(main, "INPUT_FILE_PATH") and os.path.exists(main.INPUT_FILE_PATH):
                path = main.INPUT_FILE_PATH
                if os.path.isfile(path):
                    watch_dir = os.path.dirname(path)
                else:
                    watch_dir = path
    except Exception:
        pass

    # Ensure watch_dir is a directory
    if os.path.exists(watch_dir) and os.path.isfile(watch_dir):
        watch_dir = os.path.dirname(watch_dir)

    if not os.path.exists(watch_dir):
        print(f"Error: Watched directory does not exist: {watch_dir}")
        print("Please verify the path or create the folder and restart watch_folder.py.")
        sys.exit(1)

    event_handler = PDFHandler(main_script)
    observer = Observer()
    observer.schedule(event_handler, watch_dir, recursive=False)
    observer.start()

    print("==================================================")
    print("      Bearing Inspection Folder Watcher Service   ")
    print("==================================================")
    print(f"Monitoring folder: {watch_dir}")
    print("Status: Active and listening for new PDF reports...")
    print("Press Ctrl+C to stop the watcher.")
    print("==================================================")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping folder watcher service...")
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
