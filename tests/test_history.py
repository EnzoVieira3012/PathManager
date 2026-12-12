"""Tests for history command."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from pathmanager.path_manager import PathManager


class TestHistoryCommand:
    @pytest.fixture
    def pm(self):
        manager = PathManager()
        # Override history dir with temp directory
        temp_dir = Path(tempfile.mkdtemp())
        manager._history_dir = temp_dir
        yield manager

    def test_history_no_file(self, pm):
        """Test history with no history file."""
        result = pm.history("user")
        assert result == 0

    def test_history_empty(self, pm):
        """Test history with empty file."""
        history_file = pm._history_dir / "user_history.json"
        history_file.write_text(json.dumps([]))

        result = pm.history("user")
        assert result == 0

    def test_history_invalid_json(self, pm):
        """Test history with invalid JSON."""
        history_file = pm._history_dir / "user_history.json"
        history_file.write_text("not valid json")

        result = pm.history("user")
        assert result == 1

    def test_history_shows_entries(self, pm):
        """Test history shows entries correctly."""
        history_file = pm._history_dir / "user_history.json"
        history = [
            {
                "timestamp": "2024-01-01T00:00:00Z",
                "scope": "user",
                "paths": ["C:\\Path1", "C:\\Path2"],
                "checksum": "sha256:test1"
            },
            {
                "timestamp": "2024-01-02T00:00:00Z",
                "scope": "user",
                "paths": ["C:\\Path1", "C:\\Path2", "C:\\Path3"],
                "checksum": "sha256:test2"
            }
        ]
        history_file.write_text(json.dumps(history))

        result = pm.history("user", limit=10)
        assert result == 0

    def test_history_limit(self, pm):
        """Test history limit parameter."""
        history_file = pm._history_dir / "user_history.json"
        history = [
            {"timestamp": f"2024-01-{i:02d}T00:00:00Z", "scope": "user", "paths": [f"C:\\Path{i}"], "checksum": "sha256:test"}
            for i in range(1, 11)
        ]
        history_file.write_text(json.dumps(history))

        result = pm.history("user", limit=5)
        assert result == 0

    def test_history_limit_zero(self, pm):
        """Test history limit=0 shows all."""
        history_file = pm._history_dir / "user_history.json"
        history = [
            {"timestamp": f"2024-01-{i:02d}T00:00:00Z", "scope": "user", "paths": [f"C:\\Path{i}"], "checksum": "sha256:test"}
            for i in range(1, 11)
        ]
        history_file.write_text(json.dumps(history))

        result = pm.history("user", limit=0)
        assert result == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
