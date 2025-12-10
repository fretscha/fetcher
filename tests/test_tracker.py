import pytest
import json
from pathlib import Path
from tracker import VersionTracker


def test_version_tracker_init(tmp_path):
    """Test VersionTracker initialization creates file."""
    tracker_file = tmp_path / "test_versions.json"
    tracker = VersionTracker(tracker_file)

    assert tracker_file.exists()
    data = json.loads(tracker_file.read_text())
    assert data == {"versions": []}


def test_version_tracker_existing_file(tmp_path):
    """Test VersionTracker with existing file."""
    tracker_file = tmp_path / "test_versions.json"
    tracker_file.write_text(json.dumps({"versions": ["10.1.49"]}))

    tracker = VersionTracker(tracker_file)
    versions = tracker.get_downloaded_versions()

    assert "10.1.49" in versions


def test_is_new_version(tmp_path):
    """Test checking if version is new."""
    tracker_file = tmp_path / "test_versions.json"
    tracker = VersionTracker(tracker_file)

    assert tracker.is_new_version("10.1.50") is True

    tracker.add_version("10.1.50")
    assert tracker.is_new_version("10.1.50") is False


def test_add_version(tmp_path):
    """Test adding a version."""
    tracker_file = tmp_path / "test_versions.json"
    tracker = VersionTracker(tracker_file)

    tracker.add_version("10.1.50")
    versions = tracker.get_downloaded_versions()

    assert "10.1.50" in versions

    # Test adding duplicate
    tracker.add_version("10.1.50")
    data = json.loads(tracker_file.read_text())
    assert data["versions"].count("10.1.50") == 1


def test_get_downloaded_versions(tmp_path):
    """Test getting all downloaded versions."""
    tracker_file = tmp_path / "test_versions.json"
    tracker = VersionTracker(tracker_file)

    tracker.add_version("9.0.113")
    tracker.add_version("10.1.50")
    tracker.add_version("11.0.15")

    versions = tracker.get_downloaded_versions()

    assert len(versions) == 3
    assert "9.0.113" in versions
    assert "10.1.50" in versions
    assert "11.0.15" in versions
