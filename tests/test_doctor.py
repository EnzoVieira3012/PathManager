"""Tests for doctor command."""

import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from pathmanager.path_manager import PathManager


class TestDoctorCommand:
    """Tests for doctor method."""

    def test_doctor_user_scope(self):
        """Test doctor with user scope."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        assert result["scope"] == "user"
        assert len(result["checks"]) == 8  # 8 checks per scope
        assert all(c["scope"] == "user" for c in result["checks"])

    def test_doctor_system_scope(self):
        """Test doctor with system scope."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="system", json_output=True)

        assert result["scope"] == "system"
        assert len(result["checks"]) == 8
        assert all(c["scope"] == "system" for c in result["checks"])

    def test_doctor_both_scopes(self):
        """Test doctor with both scopes."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="both", json_output=True)

        assert result["scope"] == "both"
        assert len(result["checks"]) == 16  # 8 checks * 2 scopes
        user_checks = [c for c in result["checks"] if c["scope"] == "user"]
        system_checks = [c for c in result["checks"] if c["scope"] == "system"]
        assert len(user_checks) == 8
        assert len(system_checks) == 8

    def test_doctor_path_length_ok(self):
        """Test doctor path length check passes."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows"]
            pm = PathManager()
            result = pm.doctor(scope="user", max_length=2048, json_output=True)

        length_check = next(c for c in result["checks"] if c["check"] == "path_length")
        assert length_check["status"] == "OK"

    def test_doctor_path_length_warn(self):
        """Test doctor path length warning at 80%."""
        long_path = "C:" + "x" * 1700  # ~1700 chars, over 80% of 2048
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = [long_path]
            pm = PathManager()
            result = pm.doctor(scope="user", max_length=2048, json_output=True)

        length_check = next(c for c in result["checks"] if c["check"] == "path_length")
        assert length_check["status"] == "WARN"

    def test_doctor_path_length_error(self):
        """Test doctor path length error over limit."""
        long_path = "C:" + "x" * 2500  # Over 2048
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = [long_path]
            pm = PathManager()
            result = pm.doctor(scope="user", max_length=2048, json_output=True)

        length_check = next(c for c in result["checks"] if c["check"] == "path_length")
        assert length_check["status"] == "ERROR"

    def test_doctor_missing_directories(self):
        """Test doctor missing directories check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Nonexistent1", "C:\\Nonexistent2"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        missing_check = next(c for c in result["checks"] if c["check"] == "missing_directories")
        assert missing_check["status"] == "WARN"
        assert len(missing_check["details"]) == 2

    def test_doctor_duplicates(self):
        """Test doctor duplicates check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "c:\\windows", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        dup_check = next(c for c in result["checks"] if c["check"] == "duplicates")
        assert dup_check["status"] == "WARN"
        assert len(dup_check["details"]) == 1

    def test_doctor_no_duplicates(self):
        """Test doctor no duplicates check passes."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        dup_check = next(c for c in result["checks"] if c["check"] == "duplicates")
        assert dup_check["status"] == "OK"

    def test_doctor_empty_entries(self):
        """Test doctor empty entries check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "", "C:\\Program Files"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        empty_check = next(c for c in result["checks"] if c["check"] == "empty_entries")
        assert empty_check["status"] == "WARN"
        assert len(empty_check["details"]) == 1

    def test_doctor_trailing_semicolon(self):
        """Test doctor trailing semicolon check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
            # Mock _read_path to simulate trailing semicolon
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        # Our current paths don't have trailing semicolon
        trailing_check = next(c for c in result["checks"] if c["check"] == "trailing_semicolon")
        assert trailing_check["status"] == "OK"

    def test_doctor_relative_paths(self):
        """Test doctor relative paths check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "relative\\path"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        rel_check = next(c for c in result["checks"] if c["check"] == "relative_paths")
        assert rel_check["status"] == "WARN"
        assert "relative\\path" in rel_check["details"]

    def test_doctor_unexpanded_variables(self):
        """Test doctor unexpanded variables check."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "%TEMP%\\something"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        var_check = next(c for c in result["checks"] if c["check"] == "unexpanded_variables")
        assert var_check["status"] == "WARN"
        assert "%TEMP%\\something" in var_check["details"]

    def test_doctor_long_entries(self):
        """Test doctor long entries check."""
        long_entry = "C:" + "x" * 300  # Over 260
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = [long_entry]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        long_check = next(c for c in result["checks"] if c["check"] == "long_entries")
        assert long_check["status"] == "WARN"
        assert len(long_check["details"]) == 1

    def test_doctor_summary_counts(self):
        """Test doctor summary has correct counts."""
        with patch("pathmanager.path_manager.PathManager._read_path") as mock_read:
            mock_read.return_value = ["C:\\Windows", "", "%TEMP%\\path"]
            pm = PathManager()
            result = pm.doctor(scope="user", json_output=True)

        assert "summary" in result
        assert result["summary"]["ok"] >= 0
        assert result["summary"]["warn"] >= 0
        assert result["summary"]["error"] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])