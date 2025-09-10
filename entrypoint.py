import sys
import os
import platform
import time
import asyncio
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

import process_screenshot

def get_screenshot_folder():
    current_os = platform.system()

    if current_os == "Linux":
        return os.path.expanduser("~/Pictures/Screenshots")
    elif current_os == "Darwin":
        desktop_folder = os.path.expanduser("~/Desktop")
        screenshots_folder = os.path.expanduser("~/Pictures/Screenshots")
        if os.path.isdir(screenshots_folder):
            return screenshots_folder
        else:
            return desktop_folder
    elif current_os == "Windows":
        return os.path.join(os.environ["USERPROFILE"], "Pictures", "Screenshots")
    else:
        print(f"[EntryPoint Error] Unsupported OS: {current_os}")
        sys.exit(1)

class ScreenshotHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            print(f"[Watcher] New screenshot detected: {event.src_path}")
            try:
                # Fix: properly run async main()
                asyncio.run(process_screenshot.main(event.src_path))
            except Exception as e:
                print(f"[Watcher Error] Error processing screenshot: {e}")

def main():
    current_os = platform.system()
    print(f"[EntryPoint] Detected OS: {current_os}")

    screenshot_folder = get_screenshot_folder()

    if not os.path.isdir(screenshot_folder):
        print(f"[Watcher Error] Screenshot folder '{screenshot_folder}' does not exist.")
        sys.exit(1)

    print(f"[Watcher] Monitoring folder: {screenshot_folder}")

    event_handler = ScreenshotHandler()
    observer = Observer()
    observer.schedule(event_handler, screenshot_folder, recursive=False)
    observer.start()

    print("[Watcher] Watches established. Waiting for new screenshots...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[EntryPoint] Stopping watcher...")
        observer.stop()

    observer.join()
    print("[EntryPoint] Watcher stopped gracefully.")

if __name__ == "__main__":
    main()

