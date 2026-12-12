"""Tests for diff command."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from pathmanager.path_manager import PathManager, BackupValidationError


class TestDiffCommand:
    @pytest.fixture
    def pm(self):
        return PathManager()

    def test_diff_backups_added_removed(self, pm):
        """Test diff with added and removed paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            backup1 = Path(tmpdir) / "backup1.json"
            backup2 = Path(tmpdir) / "backup2.json"

            data1 = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\Path1", "C:\\Path2", "C:\\Path3"],
                "created_at": "2024-01-01T00:00:00Z",
            }
            import hashlib
            content = json.dumps(data1, sort_keys=True, separators=(",", ":"))
            data1["checksum"] = f"sha256:{hashlib.sha256(content.encode()).hexdigest()}"

            data2 = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\Path1", "C:\\Path2", "C:\\Path4"],
                "created_at": "2024-01-01T00:00:00Z",
            }
            content = json.dumps(data2, sort_keys=True, separators=(",", ":"))
            data2["checksum"] = f"sha256:{hashlib.sha256(content.encode()).hexdigest()}"

            backup1.write_text(json.dumps(data1, indent=2))
            backup2.write_text(json.dumps(data2, indent=2))

            result = pm.diff_backups(backup1, backup2)

            assert result == 1  # differences found

    def test_diff_backups_identical(self, pm):
        """Test diff with identical backups."""
        with tempfile.TemporaryDirectory() as tmpdir:
            backup1 = Path(tmpdir) / "backup1.json"
            backup2 = Path(tmpdir) / "backup2.json"

            data1 = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\Path1", "C:\\Path2"],
                "created_at": "2024-01-01T00:00:00Z",
            }
            import hashlib
            content = json.dumps(data1, sort_keys=True, separators=(",", ":"))
            data1["checksum"] = f"sha256:{hashlib.sha256(content.encode()).hexdigest()}"

            data2 = data1.copy()

            backup1.write_text(json.dumps(data1, indent=2))
            backup2.write_text(json.dumps(data2, indent=2))

            result = pm.diff_backups(backup1, backup2)

            assert result == 0  # no differences

    def test_diff_backups_invalid_json(self, pm):
        """Test diff with invalid JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            backup1 = Path(tmpdir) / "backup1.json"
            backup2 = Path(tmpdir) / "backup2.json"

            backup1.write_text("not valid json")
            backup2.write_text("{}")

            result = pm.diff_backups(backup1, backup2)

            assert result == 1

    def test_diff_backups_missing_file(self, pm):
        """Test diff with missing file."""
        result = pm.diff_backups(Path("/nonexistent/backup1.json"), Path("/nonexistent/backup2.json"))
        assert result == 1

    def test_diff_backups_checksum_mismatch(self, pm):
        """Test diff with checksum mismatch."""
        with tempfile.TemporaryDirectory() as tmpdir:
            backup1 = Path(tmpdir) / "backup1.json"
            backup2 = Path(tmpdir) / "backup2.json"

            data1 = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\Path1"],
                "created_at": "2024-01-01T00:00:00Z",
                "checksum": "sha256:invalid"
            }
            data2 = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\Path1"],
                "created_at": "2024-01-01T00:00:00Z",
                "checksum": "sha256:invalid"
            }

            backup1.write_text(json.dumps(data1, indent=2))
            backup2.write_text(json.dumps(data2, indent=2))

            result = pm.diff_backups(backup1, backup2)
            assert result == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])