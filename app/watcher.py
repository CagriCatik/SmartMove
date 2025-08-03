"""
File watcher for Smart File Organizer MCP integration.
"""

import time
import logging
from pathlib import Path

import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

WATCH_DIRECTORY = Path.home() / "Downloads"
MCP_ENDPOINT = "http://localhost:8000/mcp"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def classify_filename(filename: str) -> str:
    """
    Send the filename to the MCP server for classification.
    Returns one of: Images, Documents, Code, Archives, Others.
    """
    payload = {
        "type": "agent_step",
        "agent_state": {
            "messages": [{"role": "user", "content": filename}],
            "metadata": {}
        }
    }
    response = requests.post(MCP_ENDPOINT, json=payload)
    response.raise_for_status()
    return response.json().get("agent_message", "Others")

def request_move(src_path: Path, category: str) -> None:
    """
    Instruct the MCP server to move the file into the given category folder.
    """
    destination = src_path.parent / category
    payload = {
        "type": "tool_use",
        "agent_state": {
            "messages": [],
            "metadata": {
                "tool": {
                    "arguments": {
                        "src": str(src_path),
                        "dst": str(destination)
                    }
                }
            }
        }
    }
    response = requests.post(MCP_ENDPOINT, json=payload)
    response.raise_for_status()

class FileEventHandler(FileSystemEventHandler):
    """Handle new file creation by classifying and moving the file."""
    def on_created(self, event):
        if event.is_directory:
            return
        src_path = Path(event.src_path)
        filename = src_path.name
        try:
            category = classify_filename(filename)
            logger.info(f"Classified '{filename}' as '{category}'")
            request_move(src_path, category)
            logger.info(f"Requested move of '{filename}' to '{category}' folder")
        except Exception as err:
            logger.error(f"Error processing '{filename}': {err}")

def main() -> None:
    observer = Observer()
    observer.schedule(FileEventHandler(), str(WATCH_DIRECTORY), recursive=False)
    observer.start()
    logger.info(f"Watching directory: {WATCH_DIRECTORY}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
