"""Tests for project configuration and snapshot functionality."""

import os
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from pathmanager.project import ProjectConfig, ProjectConfigManager, EnvironmentSnapshot
from pathmanager.path_manager import PathManager


class TestProjectConfig:
    """Tests for ProjectConfig class."""

    def test_default_config(self):
        """Test default ProjectConfig values."""
        config = ProjectConfig()
        assert config.profile_name is None
        assert config.scope == "user"
        assert config.auto_load is False
        assert config.env_vars == {}
        assert config.path_add == []

    def test_from_toml_full(self):
        """Test creating ProjectConfig from full TOML data."""
        data = {
            "profile": {"name": "dev", "scope": "system", "auto_load": True},
            "env": {"MY_VAR": "value", "ANOTHER": "test"},
            "paths": {"add": ["./venv/Scripts", "./node_modules/.bin"]},
        }
        config = ProjectConfig.from_toml(data)
        assert config.profile_name == "dev"
        assert config.scope == "system"
        assert config.auto_load is True
        assert config.env_vars == {"MY_VAR": "value", "ANOTHER": "test"}
        assert config.path_add == ["./venv/Scripts", "./node_modules/.bin"]

    def test_from_toml_partial(self):
        """Test creating ProjectConfig from partial TOML data."""
        data = {"profile": {"name": "test"}}
        config = ProjectConfig.from_toml(data)
        assert config.profile_name == "test"
        assert config.scope == "user"  # default
        assert config.auto_load is False  # default
        assert config.env_vars == {}
        assert config.path_add == []

    def test_from_toml_empty(self):
        """Test creating ProjectConfig from empty TOML data."""
        data = {}
        config = ProjectConfig.from_toml(data)
        assert config.profile_name is None
        assert config.scope == "user"
        assert config.auto_load is False
        assert config.env_vars == {}
        assert config.path_add == []


class TestProjectConfigManager:
    """Tests for ProjectConfigManager class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.trust_dir = Path(self.temp_dir) / "trusted"
        self.config_manager = ProjectConfigManager()
        # Override trust directory for isolation
        self.config_manager.TRUST_DIR = self.trust_dir
        self.trust_dir.mkdir(parents=True, exist_ok=True)

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_find_config_found(self):
        """Test finding config in current directory."""
        config_file = Path(self.temp_dir) / "pathmanager.toml"
        config_file.write_text("[profile]\nname = \"test\"\n")
        found = self.config_manager.find_config(Path(self.temp_dir))
        assert found.resolve() == config_file.resolve()

    def test_find_config_parent(self):
        """Test finding config in parent directory."""
        subdir = Path(self.temp_dir) / "subdir"
        subdir.mkdir()
        config_file = Path(self.temp_dir) / "pathmanager.toml"
        config_file.write_text("[profile]\nname = \"test\"\n")
        found = self.config_manager.find_config(subdir)
        assert found.resolve() == config_file.resolve()

    def test_find_config_not_found(self):
        """Test when config not found."""
        found = self.config_manager.find_config(Path(self.temp_dir))
        assert found is None

    def test_load_config(self):
        """Test loading config from file."""
        config_file = Path(self.temp_dir) / "pathmanager.toml"
        config_file.write_text('[profile]\nname = "test"\nscope = "system"\nauto_load = true\n\n[env]\nVAR = "value"\n\n[paths]\nadd = ["./bin"]\n')
        config = self.config_manager.load_config(config_file)
        assert config.profile_name == "test"
        assert config.scope == "system"
        assert config.auto_load is True
        assert config.env_vars == {"VAR": "value"}
        assert config.path_add == ["./bin"]

    def test_load_config_not_found(self):
        """Test loading non-existent config."""
        config_file = Path(self.temp_dir) / "nonexistent.toml"
        with pytest.raises(FileNotFoundError):
            self.config_manager.load_config(config_file)

    def test_create_default_config(self):
        """Test creating default config file."""
        config_file = Path(self.temp_dir) / "pathmanager.toml"
        self.config_manager.create_default_config(config_file)
        assert config_file.exists()
        content = config_file.read_text()
        assert "[profile]" in content
        assert "scope = \"user\"" in content
        assert "auto_load = false" in content

    def test_trust_untrust(self):
        """Test trust and untrust operations."""
        project_dir = Path(self.temp_dir) / "myproject"
        project_dir.mkdir()

        # Initially not trusted
        assert not self.config_manager.is_trusted(project_dir)

        # Trust it
        self.config_manager.trust(project_dir)
        assert self.config_manager.is_trusted(project_dir)

        # Trust file exists
        trust_files = list(self.config_manager.TRUST_DIR.glob("*"))
        assert len(trust_files) == 1
        assert trust_files[0].read_text().strip() == str(project_dir.resolve())

        # Untrust it
        result = self.config_manager.untrust(project_dir)
        assert result is True
        assert not self.config_manager.is_trusted(project_dir)

        # Untrust again returns False
        result = self.config_manager.untrust(project_dir)
        assert result is False

    def test_list_trusted(self):
        """Test listing trusted projects."""
        project1 = Path(self.temp_dir) / "project1"
        project2 = Path(self.temp_dir) / "project2"
        project1.mkdir()
        project2.mkdir()

        self.config_manager.trust(project1)
        self.config_manager.trust(project2)

        trusted = self.config_manager.list_trusted()
        assert len(trusted) == 2
        assert project1.resolve() in trusted
        assert project2.resolve() in trusted


class TestEnvironmentSnapshot:
    """Tests for EnvironmentSnapshot class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.pm = MagicMock(spec=PathManager)
        self.pm._read_path.return_value = ["C:\\path1", "C:\\path2"]
        self.pm._read_env_vars.return_value = {"VAR1": "value1", "VAR2": "value2"}
        self.pm.doctor.return_value = {"scope": "user", "checks": [], "summary": {"ok": 0, "warn": 0, "error": 0}}

    def test_create_snapshot(self):
        """Test creating environment snapshot."""
        snapshot = EnvironmentSnapshot(self.pm)
        snap = snapshot.create("user")

        assert "timestamp" in snap
        assert "scopes" in snap
        assert "user" in snap["scopes"]
        assert snap["scopes"]["user"]["path"] == ["C:\\path1", "C:\\path2"]
        assert snap["scopes"]["user"]["env"] == {"VAR1": "value1", "VAR2": "value2"}

    def test_create_snapshot_both_scopes(self):
        """Test creating snapshot for both scopes."""
        snapshot = EnvironmentSnapshot(self.pm)
        snap = snapshot.create("both")

        assert "user" in snap["scopes"]
        assert "system" in snap["scopes"]

    def test_save_load_snapshot(self):
        """Test saving and loading snapshot."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_file = Path(f.name)

        try:
            snapshot = EnvironmentSnapshot(self.pm)
            snap = snapshot.create("user")
            snapshot.save(snap, temp_file)

            loaded = snapshot.load(temp_file)
            assert loaded["scopes"]["user"]["path"] == ["C:\\path1", "C:\\path2"]
            assert loaded["scopes"]["user"]["env"] == {"VAR1": "value1", "VAR2": "value2"}
        finally:
            temp_file.unlink(missing_ok=True)

    def test_compare_snapshots(self):
        """Test comparing two snapshots."""
        snapshot = EnvironmentSnapshot(self.pm)

        snap1 = {
            "timestamp": "2024-01-01T00:00:00",
            "scopes": {
                "user": {
                    "path": ["C:\\path1", "C:\\path2"],
                    "env": {"VAR1": "value1", "VAR2": "value2"},
                }
            },
        }

        snap2 = {
            "timestamp": "2024-01-02T00:00:00",
            "scopes": {
                "user": {
                    "path": ["C:\\path2", "C:\\path3"],
                    "env": {"VAR1": "value1", "VAR3": "value3"},
                }
            },
        }

        diff = snapshot.compare(snap1, snap2)

        assert "path" in diff["scopes"]["user"]
        assert "env" in diff["scopes"]["user"]

        # Path diff
        path_diff = diff["scopes"]["user"]["path"]
        assert path_diff["added"] == ["C:\\path3"]
        assert path_diff["removed"] == ["C:\\path1"]
        assert path_diff["unchanged"] == ["C:\\path2"]

        # Env diff
        env_diff = diff["scopes"]["user"]["env"]
        assert env_diff["added"] == {"VAR3": "value3"}
        assert env_diff["removed"] == {"VAR2": "value2"}
        assert env_diff["changed"] == {}
        assert env_diff["unchanged"] == {"VAR1": "value1"}

    def test_format_diff(self):
        """Test formatting diff for human-readable output."""
        snapshot = EnvironmentSnapshot(self.pm)

        diff = {
            "timestamp": "2024-01-01T00:00:00",
            "scopes": {
                "user": {
                    "path": {
                        "added": ["C:\\new"],
                        "removed": ["C:\\old"],
                        "unchanged": ["C:\\same"],
                    },
                    "env": {
                        "added": {"NEW_VAR": "new_val"},
                        "removed": {"OLD_VAR": "old_val"},
                        "changed": {"CHANGED_VAR": {"old": "old", "new": "new"}},
                        "unchanged": {"SAME_VAR": "same"},
                    },
                }
            },
        }

        formatted = snapshot.format_diff(diff)
        assert "PATH Added (1):" in formatted
        assert "C:\\new" in formatted
        assert "PATH Removed (1):" in formatted
        assert "C:\\old" in formatted
        assert "Env Added (1):" in formatted
        assert "NEW_VAR=new_val" in formatted
        assert "Env Changed (1):" in formatted
        assert "CHANGED_VAR: old -> new" in formatted


class TestPathManagerLoadEnvFile:
    """Tests for PathManager.load_env_file method."""

    def setup_method(self):
        """Set up test fixtures."""
        self.pm = PathManager()

    def test_load_env_file_not_found(self):
        """Test loading non-existent .env file."""
        result = self.pm.load_env_file(Path("/nonexistent/.env"))
        assert result == 1

    def test_load_env_file_success(self):
        """Test loading valid .env file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as f:
            f.write("TEST_VAR=test_value\nANOTHER_VAR=another_value\n# comment\n")
            temp_file = Path(f.name)

        try:
            # Mock admin requirement for user scope
            with patch.object(self.pm, "require_admin"):
                result = self.pm.load_env_file(temp_file, scope="user")
                assert result == 0
        finally:
            temp_file.unlink(missing_ok=True)

    def test_load_env_file_override(self):
        """Test loading .env file with override."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as f:
            f.write("EXISTING_VAR=new_value\n")
            temp_file = Path(f.name)

        try:
            # Mock _read_env_vars to return existing var
            with patch.object(self.pm, "_read_env_vars", return_value={"EXISTING_VAR": "old_value"}):
                with patch.object(self.pm, "require_admin"):
                    with patch.object(self.pm, "_write_env_var") as mock_write:
                        result = self.pm.load_env_file(temp_file, scope="user", override=True)
                        assert result == 0
                        mock_write.assert_called_with("user", "EXISTING_VAR", "new_value")
        finally:
            temp_file.unlink(missing_ok=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
