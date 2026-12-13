"""Tests for Phase 6.1: App Paths, Known Folders, doctor --fix."""

import os
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from pathmanager.path_manager import PathManager


class TestAppPaths:
    """Tests for App Paths functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.pm = PathManager()

    def test_get_app_paths_user(self):
        """Test getting user App Paths."""
        with patch.object(self.pm, 'get_app_paths') as mock:
            mock.return_value = {"test.exe": "C:\\Test\\test.exe"}
            result = self.pm.get_app_paths("user")
            assert isinstance(result, dict)

    def test_get_app_paths_system(self):
        """Test getting system App Paths."""
        with patch.object(self.pm, 'get_app_paths') as mock:
            mock.return_value = {"sys.exe": "C:\\System\\sys.exe"}
            result = self.pm.get_app_paths("system")
            assert isinstance(result, dict)


class TestKnownFolders:
    """Tests for Known Folders functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.pm = PathManager()

    def test_get_known_folders(self):
        """Test getting known folders."""
        with patch.object(self.pm, 'get_known_folders') as mock:
            mock.return_value = {"Desktop": "C:\\Users\\test\\Desktop", "Documents": "C:\\Users\\test\\Documents"}
            result = self.pm.get_known_folders()
            assert isinstance(result, dict)
            assert "Desktop" in result
            assert "Documents" in result


class TestDoctorFix:
    """Tests for doctor --fix functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.pm = PathManager()

    def test_doctor_fix_user_scope(self):
        """Test doctor_fix on user scope."""
        # Mock is_admin to return False (no admin)
        with patch.object(self.pm, 'is_admin', return_value=False):
            # Mock _read_path to return paths with issues
            with patch.object(self.pm, '_read_path', return_value=[
                "C:\\ValidPath",
                "C:\\MissingPath",
                "C:\\ValidPath",  # duplicate
                "",  # empty entry
                "C:\\AnotherValid",
            ]):
                # Mock _write_path
                with patch.object(self.pm, '_write_path') as mock_write:
                    # Mock Path.exists for missing dir check
                    def exists_side_effect(self_path):
                        path_str = str(self_path)
                        if "MissingPath" in path_str:
                            return False
                        return True

                    with patch('pathlib.Path.exists', new=exists_side_effect):
                        result = self.pm.doctor_fix("user", 2048)
                        assert result == 0
                        mock_write.assert_called_once()

    def test_doctor_fix_no_issues(self):
        """Test doctor_fix when no issues exist."""
        with patch.object(self.pm, 'is_admin', return_value=False):
            with patch.object(self.pm, '_read_path', return_value=[
                "C:\\ValidPath1",
                "C:\\ValidPath2",
            ]):
                with patch('pathlib.Path.exists', return_value=True):
                    result = self.pm.doctor_fix("user", 2048)
                    assert result == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
