"""Tests for PathManager core logic."""

import json
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open

import pytest

from pathmanager.path_manager import (
    PathManager,
    AdminRequiredError,
    BackupVersionError,
    BackupIntegrityError,
    BackupValidationError,
    PermissionDeniedError,
    RegistryKeyNotFoundError,
)


class TestPathManager:
    @pytest.fixture
    def pm(self):
        return PathManager()

    @patch("pathmanager.path_manager.winreg.OpenKey")
    @patch("pathmanager.path_manager.winreg.QueryValueEx")
    def test_read_path_user(self, mock_query, mock_open):
        mock_query.return_value = ("C:\\Path1;C:\\Path2", 0)
        mock_open.return_value.__enter__.return_value = MagicMock()

        pm = PathManager()
        paths = pm._read_path("user")

        assert paths == ["C:\\Path1", "C:\\Path2"]
        mock_open.assert_called_once()

    @patch("pathmanager.path_manager.winreg.OpenKey")
    @patch("pathmanager.path_manager.winreg.QueryValueEx")
    def test_read_path_empty(self, mock_query, mock_open):
        mock_query.return_value = ("", 0)
        mock_open.return_value.__enter__.return_value = MagicMock()

        pm = PathManager()
        paths = pm._read_path("user")

        assert paths == []

    @patch("pathmanager.path_manager.winreg.OpenKey")
    @patch("pathmanager.path_manager.winreg.SetValueEx")
    def test_write_path(self, mock_set, mock_open):
        mock_open.return_value.__enter__.return_value = MagicMock()

        pm = PathManager()
        pm._write_path("user", ["C:\\Path1", "C:\\Path2"])

        mock_set.assert_called_once()
        args = mock_set.call_args[0]
        assert args[1] == "Path"
        assert args[4] == "C:\\Path1;C:\\Path2"

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_add_path_new(self, mock_save_history, mock_write, mock_read):
        mock_read.return_value = ["C:\\Existing"]

        pm = PathManager()
        with patch("pathmanager.path_manager.Path.exists", return_value=True):
            result = pm.add_path(Path("C:\\NewPath"), "user")

        assert result == (0, False)
        mock_write.assert_called_once_with("user", ["C:\\Existing", "C:\\NewPath"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    def test_add_path_duplicate(self, mock_write, mock_read):
        mock_read.return_value = ["C:\\Existing"]

        pm = PathManager()
        with patch("pathmanager.path_manager.Path.exists", return_value=True):
            result = pm.add_path(Path("C:\\Existing"), "user")

        assert result == (0, True)
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_add_path_invalid(self, mock_read):
        pm = PathManager()
        with patch("pathmanager.path_manager.Path.exists", return_value=False):
            result = pm.add_path(Path("C:\\NotExist"), "user", validate=True)

        assert result == (1, False)

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_remove_path(self, mock_save_history, mock_write, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2", "C:\\Path3"]

        pm = PathManager()
        result = pm.remove_path(Path("C:\\Path2"), "user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\Path1", "C:\\Path3"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_remove_path_not_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1"]

        pm = PathManager()
        result = pm.remove_path(Path("C:\\NotThere"), "user")

        assert result == 1

    def test_backup_to_file(self, pm):
        with patch.object(pm, "_read_path", return_value=["C:\\Path1", "C:\\Path2"]):
            with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
                tmp_path = Path(f.name)

            try:
                result = pm.backup("user", tmp_path)
                assert result == 0

                data = json.loads(tmp_path.read_text())
                assert data["scope"] == "user"
                assert data["paths"] == ["C:\\Path1", "C:\\Path2"]
            finally:
                tmp_path.unlink(missing_ok=True)

    def test_restore_from_file(self, pm):
        backup_data = {
            "version": 2,
            "scope": "user",
            "paths": ["C:\\Path1", "C:\\Path2"],
            "created_at": "2026-12-12T12:00:00Z",
        }
        import hashlib
        data_copy = backup_data.copy()
        content = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
        checksum = hashlib.sha256(content.encode()).hexdigest()
        backup_data["checksum"] = f"sha256:{checksum}"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            with patch.object(pm, "_write_path") as mock_write:
                result = pm.restore(tmp_path, "user")
                assert result == 0
                mock_write.assert_called_once_with("user", ["C:\\Path1", "C:\\Path2"])
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_invalid_json(self, pm):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("not json")
            tmp_path = Path(f.name)

        try:
            result = pm.restore(tmp_path, "user")
            assert result == 1
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_missing_version(self, pm):
        backup_data = {"scope": "user", "paths": ["C:\\Test"]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            result = pm.restore(tmp_path, "user")
            assert result == 1
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_wrong_version(self, pm):
        backup_data = {
            "version": 1,
            "scope": "user",
            "paths": ["C:\\Test"],
            "created_at": "2026-12-12T12:00:00Z",
        }
        import hashlib
        data_copy = backup_data.copy()
        content = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
        checksum = hashlib.sha256(content.encode()).hexdigest()
        backup_data["checksum"] = f"sha256:{checksum}"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            result = pm.restore(tmp_path, "user")
            assert result == 1
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_checksum_mismatch(self, pm):
        backup_data = {
            "version": 2,
            "scope": "user",
            "paths": ["C:\\Test"],
            "created_at": "2026-12-12T12:00:00Z",
            "checksum": "sha256:invalid",
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            result = pm.restore(tmp_path, "user")
            assert result == 1
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_missing_checksum(self, pm):
        backup_data = {
            "version": 2,
            "scope": "user",
            "paths": ["C:\\Test"],
            "created_at": "2026-12-12T12:00:00Z",
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            result = pm.restore(tmp_path, "user")
            assert result == 1
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_restore_scope_mismatch_warning(self, pm, capsys):
        backup_data = {
            "version": 2,
            "scope": "system",
            "paths": ["C:\\Test"],
            "created_at": "2026-12-12T12:00:00Z",
        }
        import hashlib
        data_copy = backup_data.copy()
        content = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
        checksum = hashlib.sha256(content.encode()).hexdigest()
        backup_data["checksum"] = f"sha256:{checksum}"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(backup_data, f)
            tmp_path = Path(f.name)

        try:
            with patch.object(pm, "_write_path") as mock_write:
                result = pm.restore(tmp_path, "user")
                assert result == 0
                mock_write.assert_called_once_with("user", ["C:\\Test"])
            captured = capsys.readouterr()
            assert "differs from target" in captured.out
        finally:
            tmp_path.unlink(missing_ok=True)

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\Path1"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_not_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\Path3"), "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_case_insensitive(self, mock_read):
        mock_read.return_value = ["C:\\Path1"]

        pm = PathManager()
        result = pm.contains_path(Path("c:\\path1"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_trailing_slash(self, mock_read):
        mock_read.return_value = ["C:\\Path1\\"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\Path1"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_check_path_all_valid(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]
        mock_exists.return_value = True

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 0
        assert mock_exists.call_count == 2

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_check_path_some_missing(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2", "C:\\Path3"]
        mock_exists.side_effect = [True, False, True]

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 1
        assert mock_exists.call_count == 3

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_check_path_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_none(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2", "C:\\Path3"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_case_insensitive(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "c:\\path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_multiple(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "c:\\path1", "C:\\Path2", "C:\\Path2\\", "C:\\Path3"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_sort_path_unsorted(self, mock_save_history, mock_write, mock_read):
        mock_read.return_value = ["C:\\Path3", "C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\Path1", "C:\\Path2", "C:\\Path3"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    def test_sort_path_already_sorted(self, mock_write, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2", "C:\\Path3"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_sort_path_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_sort_path_case_insensitive(self, mock_save_history, mock_write, mock_read):
        mock_read.return_value = ["C:\\Path3", "c:\\path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["c:\\path1", "C:\\Path2", "C:\\Path3"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_dry_run(self, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\InvalidPath", "C:\\AnotherValid"]
        mock_exists.side_effect = [True, False, True]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=True)

        assert result == 0
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_clear_path_force(self, mock_save_history, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\InvalidPath", "C:\\AnotherValid"]
        # Called twice: once to find missing, once to filter
        mock_exists.side_effect = [True, False, True, True, False, True]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=True)

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\ValidPath", "C:\\AnotherValid"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_no_invalid(self, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\AnotherValid"]
        mock_exists.return_value = True

        pm = PathManager()
        result = pm.clear_path("user")

        assert result == 0
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("builtins.input", return_value="y")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_clear_path_confirm_yes(self, mock_save_history, mock_input, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\InvalidPath"]
        # Called twice: once to find missing, once to filter
        mock_exists.side_effect = [True, False, True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=False)

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\ValidPath"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("builtins.input", return_value="n")
    def test_clear_path_confirm_no(self, mock_input, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\InvalidPath"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=False)

        assert result == 0
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("builtins.input", side_effect=KeyboardInterrupt)
    def test_clear_path_keyboard_interrupt(self, mock_input, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\ValidPath", "C:\\InvalidPath"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=False)

        assert result == 1
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_clear_path_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.clear_path("user")

        assert result == 0

    # --- Environment Variable Tests ---

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_list_env_empty(self, mock_read):
        mock_read.return_value = {}

        pm = PathManager()
        result = pm.list_env("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_list_env_with_vars(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1;C:\\Path2", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.list_env("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_exists(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "MY_VAR": "my_value"}

        pm = PathManager()
        result = pm.get_env("MY_VAR", "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_case_insensitive(self, mock_read):
        mock_read.return_value = {"My_Var": "my_value"}

        pm = PathManager()
        result = pm.get_env("my_var", "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.get_env("NONEXISTENT", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_new(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.set_env("NEW_VAR", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "NEW_VAR", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_update(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value"}

        pm = PathManager()
        result = pm.set_env("OLD_VAR", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "OLD_VAR", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_update_case_insensitive(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "Old_Var": "old_value"}

        pm = PathManager()
        result = pm.set_env("old_var", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "old_var", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", return_value="y")
    def test_delete_env_confirm_yes(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 0
        mock_delete.assert_called_once_with("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", return_value="n")
    def test_delete_env_confirm_no(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 0
        mock_delete.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    def test_delete_env_force(self, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=True)

        assert result == 0
        mock_delete.assert_called_once_with("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_delete_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.delete_env("NONEXISTENT", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_rename_env(self, mock_write, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value"}

        pm = PathManager()
        result = pm.rename_env("OLD_VAR", "NEW_VAR", "user")

        assert result == 0
        mock_delete.assert_called_once_with("user", "OLD_VAR")
        mock_write.assert_called_once_with("user", "NEW_VAR", "old_value")

    @patch("pathmanager.path_manager.ctypes.windll.shell32.IsUserAnAdmin", return_value=False)
    def test_is_admin_false(self, mock_admin):
        pm = PathManager()
        assert pm.is_admin() is False

    @patch("pathmanager.path_manager.ctypes.windll.shell32.IsUserAnAdmin", return_value=True)
    def test_is_admin_true(self, mock_admin):
        pm = PathManager()
        assert pm.is_admin() is True

    def test_require_admin_user_scope(self):
        pm = PathManager()
        # Should not raise for user scope
        pm.require_admin("user")

    @patch("pathmanager.path_manager.PathManager.is_admin", return_value=False)
    def test_require_admin_system_scope_raises(self, mock_is_admin):
        pm = PathManager()
        with pytest.raises(AdminRequiredError):
            pm.require_admin("system")

    @patch("pathmanager.path_manager.PathManager.is_admin", return_value=True)
    def test_require_admin_system_scope_ok(self, mock_is_admin):
        pm = PathManager()
        # Should not raise for system scope when admin
        pm.require_admin("system")

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_add_path_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = []

        with pytest.raises(AdminRequiredError):
            pm.add_path(Path("C:\\Test"), "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_set_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {}

        with pytest.raises(AdminRequiredError):
            pm.set_env("TEST_VAR", "value", "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_delete_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {"TEST_VAR": "value"}

        with pytest.raises(AdminRequiredError):
            pm.delete_env("TEST_VAR", "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {"OLD_VAR": "value"}

        with pytest.raises(AdminRequiredError):
            pm.rename_env("OLD_VAR", "NEW_VAR", "system")

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_system_requires_admin(self, mock_exists, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = ["C:\\Valid"]
        mock_exists.return_value = True

        with pytest.raises(AdminRequiredError):
            pm.clear_path("system", dry_run=False, force=True)

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.rename_env("NONEXISTENT", "NEW_VAR", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_target_exists(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value", "NEW_VAR": "new_value"}

        pm = PathManager()
        result = pm.rename_env("OLD_VAR", "NEW_VAR", "user")

        assert result == 1

    # --- Additional tests for full coverage ---

    @patch("pathmanager.path_manager.ctypes.windll.shell32.IsUserAnAdmin", side_effect=Exception("test"))
    def test_is_admin_exception(self, mock_admin):
        pm = PathManager()
        assert pm.is_admin() is False

    def test_require_admin_invalid_scope(self):
        pm = PathManager()
        # Invalid scope should not raise (only system requires admin)
        pm.require_admin("invalid")  # Should not raise

    @patch("pathmanager.path_manager.winreg.OpenKey")
    def test_get_registry_key_user(self, mock_open_key):
        import winreg
        pm = PathManager()
        mock_key = MagicMock()
        mock_open_key.return_value = mock_key

        result = pm._get_registry_key("user", write=False)
        assert result == mock_key
        mock_open_key.assert_called_once_with(
            winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_READ
        )

    @patch("pathmanager.path_manager.winreg.OpenKey")
    def test_get_registry_key_system(self, mock_open_key):
        import winreg
        pm = PathManager()
        mock_key = MagicMock()
        mock_open_key.return_value = mock_key

        result = pm._get_registry_key("system", write=True)
        assert result == mock_key
        mock_open_key.assert_called_once_with(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            0,
            winreg.KEY_READ | winreg.KEY_SET_VALUE,
        )

    @patch("pathmanager.path_manager.PathManager._get_registry_key")
    def test_read_path_filenotfound(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        mock_key.__enter__.return_value = mock_key
        # Make QueryValueEx raise FileNotFoundError
        import winreg
        mock_key.__exit__.return_value = None
        with patch("pathmanager.path_manager.winreg.QueryValueEx", side_effect=FileNotFoundError()):
            result = pm._read_path("user")
            assert result == []

    @patch("pathmanager.path_manager.PathManager._get_registry_key")
    def test_read_path_oserror(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        with patch("pathmanager.path_manager.winreg.QueryValueEx", side_effect=OSError("access denied")):
            with pytest.raises(RuntimeError, match="Failed to read user PATH"):
                pm._read_path("user")

    @patch("pathmanager.path_manager.PathManager._get_registry_key")
    def test_write_path_oserror(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        with patch("pathmanager.path_manager.winreg.SetValueEx", side_effect=OSError("access denied")):
            with pytest.raises(RuntimeError, match="Failed to write user PATH"):
                pm._write_path("user", ["C:\\Test"])

    @patch("pathmanager.path_manager.ctypes.windll.user32.SendMessageTimeoutW")
    def test_broadcast_env_change(self, mock_send):
        pm = PathManager()
        pm._broadcast_env_change()
        mock_send.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_list_paths_user_scope(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.list_paths("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_remove_path(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2", "C:\\Path3"]

        pm = PathManager()
        with patch.object(pm, "_write_path") as mock_write:
            result = pm.remove_path(Path("C:\\Path2"), "user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\Path1", "C:\\Path3"])

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_remove_path_not_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        with patch.object(pm, "_write_path") as mock_write:
            result = pm.remove_path(Path("C:\\NotExist"), "user")

        assert result == 1
        mock_write.assert_not_called()

    def test_compute_checksum(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": ["C:\\Test"], "created_at": "2024-01-01"}
        checksum = pm._compute_checksum(data)
        assert len(checksum) == 64  # SHA-256 hex

    def test_validate_backup_missing_version(self):
        pm = PathManager()
        data = {"scope": "user", "paths": [], "created_at": "2024-01-01", "checksum": "sha256:abc"}
        with pytest.raises(BackupVersionError, match="Missing backup version"):
            pm._validate_backup(data)

    def test_validate_backup_wrong_version(self):
        pm = PathManager()
        data = {"version": 1, "scope": "user", "paths": [], "created_at": "2024-01-01", "checksum": "sha256:abc"}
        with pytest.raises(BackupVersionError, match="Unsupported backup version"):
            pm._validate_backup(data)

    def test_validate_backup_missing_field(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": [], "created_at": "2024-01-01"}  # missing checksum
        with pytest.raises(BackupValidationError, match="Missing required field: checksum"):
            pm._validate_backup(data)

    def test_validate_backup_paths_not_list(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": "not-a-list", "created_at": "2024-01-01", "checksum": "sha256:abc"}
        with pytest.raises(BackupValidationError, match="'paths' must be a list"):
            pm._validate_backup(data)

    def test_validate_backup_invalid_scope(self):
        pm = PathManager()
        data = {"version": 2, "scope": "invalid", "paths": [], "created_at": "2024-01-01", "checksum": "sha256:abc"}
        with pytest.raises(BackupValidationError, match="Invalid scope: invalid"):
            pm._validate_backup(data)

    def test_validate_backup_invalid_checksum_format(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": [], "created_at": "2024-01-01", "checksum": "invalid"}
        with pytest.raises(BackupIntegrityError, match="Invalid or missing checksum"):
            pm._validate_backup(data)

    def test_validate_backup_checksum_mismatch(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": ["C:\\Test"], "created_at": "2024-01-01", "checksum": "sha256:wrong"}
        with pytest.raises(BackupIntegrityError, match="Checksum mismatch"):
            pm._validate_backup(data)

    def test_validate_backup_success(self):
        pm = PathManager()
        data = {"version": 2, "scope": "user", "paths": ["C:\\Test"], "created_at": "2024-01-01"}
        data["checksum"] = f"sha256:{pm._compute_checksum(data)}"
        # Should not raise
        pm._validate_backup(data)

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_backup_to_file(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            temp_path = Path(f.name)

        try:
            result = pm.backup("user", temp_path)
            assert result == 0
            content = temp_path.read_text()
            data = json.loads(content)
            assert data["version"] == 2
            assert data["scope"] == "user"
            assert data["paths"] == ["C:\\Path1", "C:\\Path2"]
            assert data["checksum"].startswith("sha256:")
        finally:
            temp_path.unlink(missing_ok=True)

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_backup_stdout(self, mock_read, capsys):
        mock_read.return_value = ["C:\\Path1"]

        pm = PathManager()
        result = pm.backup("user", output=None)

        assert result == 0
        captured = capsys.readouterr()
        assert "version" in captured.out
        assert "sha256:" in captured.out

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.PathManager._validate_backup")
    def test_restore_success(self, mock_validate, mock_write, mock_read):
        mock_read.return_value = ["C:\\Old1", "C:\\Old2"]

        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {
                "version": 2,
                "scope": "user",
                "paths": ["C:\\New1", "C:\\New2"],
                "created_at": "2024-01-01T00:00:00Z",
                "checksum": "sha256:abc123",
            }
            json.dump(data, f)
            temp_path = Path(f.name)

        try:
            with patch.object(pm, "_compute_checksum", return_value="abc123"):
                result = pm.restore(temp_path, "user")

            assert result == 0
            mock_write.assert_called_once_with("user", ["C:\\New1", "C:\\New2"])
        finally:
            temp_path.unlink(missing_ok=True)

    def test_restore_invalid_json(self):
        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("invalid json")
            temp_path = Path(f.name)

        try:
            result = pm.restore(temp_path, "user")
            assert result == 1
        finally:
            temp_path.unlink(missing_ok=True)

    def test_restore_oserror(self):
        pm = PathManager()
        result = pm.restore(Path("C:\\NonExistent\\file.json"), "user")
        assert result == 1

    def test_restore_backup_version_error(self):
        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {"version": 1, "scope": "user", "paths": [], "created_at": "2024-01-01", "checksum": "sha256:abc"}
            json.dump(data, f)
            temp_path = Path(f.name)

        try:
            result = pm.restore(temp_path, "user")
            assert result == 1
        finally:
            temp_path.unlink(missing_ok=True)

    def test_restore_backup_integrity_error(self):
        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {"version": 2, "scope": "user", "paths": [], "created_at": "2024-01-01", "checksum": "sha256:wrong"}
            json.dump(data, f)
            temp_path = Path(f.name)

        try:
            result = pm.restore(temp_path, "user")
            assert result == 1
        finally:
            temp_path.unlink(missing_ok=True)

    def test_restore_backup_validation_error(self):
        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {"version": 2, "scope": "user", "paths": "not-list", "created_at": "2024-01-01", "checksum": "sha256:abc"}
            json.dump(data, f)
            temp_path = Path(f.name)

        try:
            result = pm.restore(temp_path, "user")
            assert result == 1
        finally:
            temp_path.unlink(missing_ok=True)

    def test_restore_scope_mismatch_warning(self, capsys):
        pm = PathManager()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {
                "version": 2,
                "scope": "system",  # different scope
                "paths": ["C:\\Test"],
                "created_at": "2024-01-01T00:00:00Z",
                "checksum": "sha256:abc123",
            }
            json.dump(data, f)
            temp_path = Path(f.name)

        try:
            with patch.object(pm, "_compute_checksum", return_value="abc123"):
                with patch.object(pm, "_write_path") as mock_write:
                    result = pm.restore(temp_path, "user")

            assert result == 0
            captured = capsys.readouterr()
            assert "Warning: Backup scope" in captured.out
        finally:
            temp_path.unlink(missing_ok=True)

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\Path1"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_not_found(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\NotExist"), "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_case_insensitive(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("c:\\path1"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_contains_path_trailing_slash(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.contains_path(Path("C:\\Path1\\"), "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_check_path_all_valid(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Windows", "C:\\Program Files"]
        mock_exists.return_value = True

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_check_path_some_missing(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Windows", "C:\\NotExist"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_check_path_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.check_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_none(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_case_insensitive(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "c:\\path1", "C:\\Path2"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_multiple(self, mock_read):
        mock_read.return_value = ["C:\\Path1", "C:\\Path1", "C:\\Path2", "c:\\path2", "C:\\Path3"]

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_find_duplicates_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.find_duplicates("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    def test_sort_path_unsorted(self, mock_write, mock_read):
        mock_read.return_value = ["C:\\ZPath", "C:\\APath", "C:\\BPath"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\APath", "C:\\BPath", "C:\\ZPath"])

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_sort_path_already_sorted(self, mock_read):
        mock_read.return_value = ["C:\\APath", "C:\\BPath", "C:\\ZPath"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_sort_path_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_sort_path_case_insensitive(self, mock_read):
        mock_read.return_value = ["C:\\zpath", "C:\\Apath", "C:\\bpath"]

        pm = PathManager()
        result = pm.sort_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_dry_run(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Valid", "C:\\Invalid"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=True)

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("pathmanager.path_manager.PathManager._save_history")
    def test_clear_path_force(self, mock_save_history, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\Valid", "C:\\Invalid"]
        # Called 4 times: 2 for finding missing, 2 for filtering
        mock_exists.side_effect = [True, False, True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=True)

        assert result == 0
        mock_write.assert_called_once_with("user", ["C:\\Valid"])
        mock_save_history.assert_called_once()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_no_invalid(self, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Valid1", "C:\\Valid2"]
        mock_exists.return_value = True

        pm = PathManager()
        result = pm.clear_path("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.PathManager._write_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("builtins.input", return_value="n")
    def test_clear_path_confirm_no(self, mock_input, mock_exists, mock_write, mock_read):
        mock_read.return_value = ["C:\\Valid", "C:\\Invalid"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=False)

        assert result == 0
        mock_write.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    @patch("builtins.input", side_effect=EOFError)
    def test_clear_path_eof_error(self, mock_input, mock_exists, mock_read):
        mock_read.return_value = ["C:\\Valid", "C:\\Invalid"]
        mock_exists.side_effect = [True, False]

        pm = PathManager()
        result = pm.clear_path("user", dry_run=False, force=False)

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_list_env_with_vars(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1;C:\\Path2", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.list_env("user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_exists(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "MY_VAR": "my_value"}

        pm = PathManager()
        result = pm.get_env("MY_VAR", "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_case_insensitive(self, mock_read):
        mock_read.return_value = {"My_Var": "my_value"}

        pm = PathManager()
        result = pm.get_env("my_var", "user")

        assert result == 0

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_get_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.get_env("NONEXISTENT", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_new(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.set_env("NEW_VAR", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "NEW_VAR", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_update(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value"}

        pm = PathManager()
        result = pm.set_env("OLD_VAR", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "OLD_VAR", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_set_env_update_case_insensitive(self, mock_write, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "Old_Var": "old_value"}

        pm = PathManager()
        result = pm.set_env("old_var", "new_value", "user")

        assert result == 0
        mock_write.assert_called_once_with("user", "old_var", "new_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", return_value="y")
    def test_delete_env_confirm_yes(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 0
        mock_delete.assert_called_once_with("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", return_value="n")
    def test_delete_env_confirm_no(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 0
        mock_delete.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    def test_delete_env_force(self, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=True)

        assert result == 0
        mock_delete.assert_called_once_with("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", side_effect=KeyboardInterrupt)
    def test_delete_env_keyboard_interrupt(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 1
        mock_delete.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("builtins.input", side_effect=EOFError)
    def test_delete_env_eof_error(self, mock_input, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "TEST_VAR": "test_value"}

        pm = PathManager()
        result = pm.delete_env("TEST_VAR", "user", force=False)

        assert result == 1
        mock_delete.assert_not_called()

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_list_paths_empty(self, mock_read):
        mock_read.return_value = []

        pm = PathManager()
        result = pm.list_paths("user")

        assert result == 0

    @patch("pathmanager.path_manager.winreg.OpenKey")
    def test_get_env_registry_key_user_filenotfound(self, mock_open_key):
        pm = PathManager()
        mock_open_key.side_effect = FileNotFoundError()
        with pytest.raises(FileNotFoundError):
            pm._get_env_registry_key("user")

    @patch("pathmanager.path_manager.winreg.OpenKey")
    def test_get_env_registry_key_system_filenotfound(self, mock_open_key):
        pm = PathManager()
        mock_open_key.side_effect = FileNotFoundError()
        with pytest.raises(FileNotFoundError):
            pm._get_env_registry_key("system")

    @patch("pathmanager.path_manager.winreg.OpenKey")
    def test_get_env_registry_key_user_oserror(self, mock_open_key):
        pm = PathManager()
        mock_open_key.side_effect = OSError("access denied")
        with pytest.raises(OSError):
            pm._get_env_registry_key("user")

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_read_env_vars_filenotfound(self, mock_get_key):
        pm = PathManager()
        mock_get_key.side_effect = FileNotFoundError()
        result = pm._read_env_vars("user")
        assert result == {}

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_read_env_vars_oserror(self, mock_get_key):
        pm = PathManager()
        mock_get_key.side_effect = OSError("access denied")
        with pytest.raises(RuntimeError, match="Failed to read user environment variables"):
            pm._read_env_vars("user")

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_read_env_vars_enum_error(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        # EnumValue raises OSError on first call (no values)
        import winreg
        with patch("pathmanager.path_manager.winreg.EnumValue", side_effect=OSError()):
            result = pm._read_env_vars("user")
            assert result == {}

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_write_env_var_oserror(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        with patch("pathmanager.path_manager.winreg.SetValueEx", side_effect=OSError("access denied")):
            with pytest.raises(RuntimeError, match="Failed to write user env var TEST_VAR"):
                pm._write_env_var("user", "TEST_VAR", "value")

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_delete_env_var_filenotfound(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        with patch("pathmanager.path_manager.winreg.DeleteValue", side_effect=FileNotFoundError()):
            with pytest.raises(RuntimeError, match="Environment variable not found: TEST_VAR"):
                pm._delete_env_var("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._get_env_registry_key")
    def test_delete_env_var_oserror(self, mock_get_key):
        pm = PathManager()
        mock_key = MagicMock()
        mock_get_key.return_value.__enter__.return_value = mock_key
        with patch("pathmanager.path_manager.winreg.DeleteValue", side_effect=OSError("access denied")):
            with pytest.raises(RuntimeError, match="Failed to delete user env var TEST_VAR"):
                pm._delete_env_var("user", "TEST_VAR")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_delete_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1"}

        pm = PathManager()
        result = pm.delete_env("NONEXISTENT", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    @patch("pathmanager.path_manager.PathManager._delete_env_var")
    @patch("pathmanager.path_manager.PathManager._write_env_var")
    def test_rename_env(self, mock_write, mock_delete, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value"}

        pm = PathManager()
        result = pm.rename_env("OLD_VAR", "NEW_VAR", "user")

        assert result == 0
        mock_delete.assert_called_once_with("user", "OLD_VAR")
        mock_write.assert_called_once_with("user", "NEW_VAR", "old_value")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_not_found(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value"}

        pm = PathManager()
        result = pm.rename_env("NONEXISTENT", "NEW_VAR", "user")

        assert result == 1

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_target_exists(self, mock_read):
        mock_read.return_value = {"PATH": "C:\\Path1", "OLD_VAR": "old_value", "NEW_VAR": "new_value"}

        pm = PathManager()
        result = pm.rename_env("OLD_VAR", "NEW_VAR", "user")

        assert result == 1

    @patch("pathmanager.path_manager.ctypes.windll.shell32.IsUserAnAdmin", return_value=False)
    def test_is_admin_false(self, mock_admin):
        pm = PathManager()
        assert pm.is_admin() is False

    @patch("pathmanager.path_manager.ctypes.windll.shell32.IsUserAnAdmin", return_value=True)
    def test_is_admin_true(self, mock_admin):
        pm = PathManager()
        assert pm.is_admin() is True

    def test_require_admin_user_scope(self):
        pm = PathManager()
        pm.require_admin("user")

    @patch("pathmanager.path_manager.PathManager.is_admin", return_value=False)
    def test_require_admin_system_scope_raises(self, mock_is_admin):
        pm = PathManager()
        with pytest.raises(AdminRequiredError):
            pm.require_admin("system")

    @patch("pathmanager.path_manager.PathManager.is_admin", return_value=True)
    def test_require_admin_system_scope_ok(self, mock_is_admin):
        pm = PathManager()
        pm.require_admin("system")

    @patch("pathmanager.path_manager.PathManager._read_path")
    def test_add_path_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = []

        with pytest.raises(AdminRequiredError):
            pm.add_path(Path("C:\\Test"), "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_set_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {}

        with pytest.raises(AdminRequiredError):
            pm.set_env("TEST_VAR", "value", "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_delete_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {"TEST_VAR": "value"}

        with pytest.raises(AdminRequiredError):
            pm.delete_env("TEST_VAR", "system")

    @patch("pathmanager.path_manager.PathManager._read_env_vars")
    def test_rename_env_system_requires_admin(self, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = {"OLD_VAR": "value"}

        with pytest.raises(AdminRequiredError):
            pm.rename_env("OLD_VAR", "NEW_VAR", "system")

    @patch("pathmanager.path_manager.PathManager._read_path")
    @patch("pathmanager.path_manager.Path.exists")
    def test_clear_path_system_requires_admin(self, mock_exists, mock_read):
        pm = PathManager()
        pm.is_admin = lambda: False
        mock_read.return_value = ["C:\\Valid"]
        mock_exists.return_value = True

        with pytest.raises(AdminRequiredError):
            pm.clear_path("system", dry_run=False, force=True)