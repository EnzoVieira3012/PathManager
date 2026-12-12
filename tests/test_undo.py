"""Tests for undo command."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from pathmanager.path_manager import PathManager


class TestUndoCommand:
    @pytest.fixture
    def pm(self):
        manager = PathManager()
        # Override history dir with temp directory
        temp_dir = Path(tempfile.mkdtemp())
        manager._history_dir = temp_dir
        yield manager

    def test_undo_no_history(self, pm):
        """Test undo with no history file."""
        result = pm.undo("user")
        assert result == 1

    def test_undo_empty_history(self, pm):
        """Test undo with empty history."""
        history_file = pm._history_dir / "user_history.json"
        history_file.write_text(json.dumps([]))

        result = pm.undo("user")
        assert result == 1

    def test_undo_restores_last_state(self, pm):
        """Test undo restores previous PATH state."""
        # Create history with one entry
        history_file = pm._history_dir / "user_history.json"
        history = [{
            "timestamp": "2024-01-01T00:00:00Z",
            "scope": "user",
            "paths": ["C:\\OldPath1", "C:\\OldPath2"],
            "checksum": "sha256:test"
        }]
        history_file.write_text(json.dumps(history))

        with patch.object(pm, "_write_path") as mock_write:
            result = pm.undo("user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\OldPath1", "C:\\OldPath2"])

        # Verify history was updated (entry removed)
        updated_history = json.loads(history_file.read_text())
        assert len(updated_history) == 0

    def test_undo_removes_entry_from_history(self, pm):
        """Test undo removes the restored entry from history."""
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

        with patch.object(pm, "_write_path") as mock_write:
            result = pm.undo("user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\Path1", "C:\\Path2", "C:\\Path3"])

        # Verify only first entry remains
        updated_history = json.loads(history_file.read_text())
        assert len(updated_history) == 1
        assert updated_history[0]["paths"] == ["C:\\Path1", "C:\\Path2"]

    def test_undo_write_failure(self, pm):
        """Test undo handles write failure."""
        history_file = pm._history_dir / "user_history.json"
        history = [{
            "timestamp": "2024-01-01T00:00:00Z",
            "scope": "user",
            "paths": ["C:\\OldPath"],
            "checksum": "sha256:test"
        }]
        history_file.write_text(json.dumps(history))

        with patch.object(pm, "_write_path", side_effect=RuntimeError("Write failed")):
            result = pm.undo("user")

        assert result == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
