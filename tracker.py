import json
from pathlib import Path
from typing import Set


class VersionTracker:
    """Simple JSON-based tracker for downloaded Tomcat versions."""

    def __init__(self, tracker_file: Path):
        self.tracker_file = tracker_file
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create tracker file if it doesn't exist."""
        if not self.tracker_file.exists():
            self.tracker_file.write_text(json.dumps({"versions": []}))

    def get_downloaded_versions(self) -> Set[str]:
        """Get set of all downloaded versions."""
        data = json.loads(self.tracker_file.read_text())
        return set(data.get("versions", []))

    def is_new_version(self, version: str) -> bool:
        """Check if version is new (not yet downloaded)."""
        return version not in self.get_downloaded_versions()

    def add_version(self, version: str):
        """Add a new version to the tracker."""
        data = json.loads(self.tracker_file.read_text())
        if version not in data["versions"]:
            data["versions"].append(version)
            self.tracker_file.write_text(json.dumps(data, indent=2))
