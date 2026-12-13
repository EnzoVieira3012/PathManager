"""Core PATH management logic for Windows."""

import os
import sys
import json
import hashlib
import winreg
import ctypes
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

try:
    import tomllib
except ImportError:
    import tomli as tomllib

try:
    import tomli_w
except ImportError:
    tomli_w = None

# Conditional imports for cross-platform testing
if sys.platform == "win32":
    import winreg
    import ctypes
else:
    # Create mock modules for non-Windows platforms (testing)
    from types import ModuleType
    from contextlib import contextmanager

    winreg = ModuleType("winreg")
    winreg.HKEY_CURRENT_USER = 0x80000001
    winreg.HKEY_LOCAL_MACHINE = 0x80000002
    winreg.KEY_READ = 0x20019
    winreg.KEY_SET_VALUE = 0x0002
    winreg.REG_EXPAND_SZ = 2

    class MockKey:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

    @contextmanager
    def mock_open_key(*args, **kwargs):
        yield MockKey()

    winreg.OpenKey = mock_open_key
    winreg.QueryValueEx = lambda *args, **kwargs: ("", 0)
    winreg.SetValueEx = lambda *args, **kwargs: None
    winreg.DeleteValue = lambda *args, **kwargs: None
    winreg.EnumValue = lambda *args, **kwargs: None

    # Mock ctypes.windll for non-Windows
    class MockCtypes:
        class windll:
            class shell32:
                @staticmethod
                def IsUserAnAdmin():
                    return False

            class user32:
                @staticmethod
                def SendMessageTimeoutW(*args, **kwargs):
                    return True

    ctypes = ModuleType("ctypes")
    ctypes.windll = MockCtypes.windll
    sys.modules["ctypes"] = ctypes


from pathmanager.ui import get_ui  # noqa: E402
from rich.rule import Rule


# --- Error Hierarchy ---
class PathManagerError(Exception):
    """Base error for PathManager."""
    pass


class PermissionDeniedError(PathManagerError):
    """Access denied - insufficient privileges."""
    pass


class RegistryKeyNotFoundError(PathManagerError):
    """Registry key or value not found."""
    pass


class BackupValidationError(PathManagerError):
    """Backup file failed validation (schema, checksum, version)."""
    pass


class BackupIntegrityError(BackupValidationError):
    """Checksum mismatch or corruption detected."""
    pass


class BackupVersionError(BackupValidationError):
    """Unsupported or missing backup version."""
    pass


class ConfirmationCancelledError(PathManagerError):
    """User cancelled confirmation prompt."""
    pass


class AdminRequiredError(PathManagerError):
    """Operation requires administrator elevation."""
    pass


class PathManager:
    """Manage Windows PATH environment variables via registry."""

    USER_PATH_KEY = r"Environment"
    SYSTEM_PATH_KEY = r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
    PATH_VALUE_NAME = "Path"

    def __init__(self):
        self._user_hkey = winreg.HKEY_CURRENT_USER
        self._system_hkey = winreg.HKEY_LOCAL_MACHINE
        self._history_dir = Path(os.environ.get("APPDATA", Path.home())) / "PathManager" / "history"
        self._history_dir.mkdir(parents=True, exist_ok=True)
        self._project_config_manager = None

    @property
    def project_config_manager(self):
        """Lazy-load ProjectConfigManager."""
        if self._project_config_manager is None:
            from pathmanager.project import ProjectConfigManager
            self._project_config_manager = ProjectConfigManager()
        return self._project_config_manager

    def find_project_config(self, start_path: Path = None) -> Path | None:
        """Find pathmanager.toml in current or parent directories."""
        return self.project_config_manager.find_config(start_path)

    def load_project_config(self, config_path: Path):
        """Load project configuration from file."""
        return self.project_config_manager.load_config(config_path)

    def apply_project_config(self, config, config_path: Path, scope: str = None, auto_trust: bool = False) -> int:
        """Apply project configuration to environment."""
        if scope is None:
            scope = config.scope

        project_dir = config_path.parent

        if config.auto_load or auto_trust:
            if not self.project_config_manager.is_trusted(project_dir):
                if auto_trust:
                    self.project_config_manager.trust(project_dir)
                    print(f"Auto-trusted project: {project_dir}")
                else:
                    print(f"Project not trusted. Run 'pathmanager project trust {project_dir}' to enable auto-load.")
                    return 1

        # Apply environment variables
        if config.env_vars:
            current_env = self._read_env_vars(scope)
            for key, value in config.env_vars.items():
                if key in current_env:
                    print(f"Skipping existing env var: {key}")
                    continue
                self._write_env_var(scope, key, value)
            print(f"Applied {len(config.env_vars)} environment variable(s) from project config")

        # Apply PATH additions
        if config.path_add:
            current_paths = self._read_path(scope)
            added = 0
            for path in config.path_add:
                # Resolve relative paths
                if not os.path.isabs(path):
                    project_dir = config_path.parent if hasattr(config, 'config_path') else Path.cwd()
                    path = str((project_dir / path).resolve())
                if path not in current_paths:
                    current_paths.append(path)
                    added += 1
            if added:
                self._write_path(scope, current_paths)
                print(f"Added {added} PATH entries from project config")

        # Apply profile if specified
        if config.profile_name:
            self._apply_profile(config.profile_name, scope)

        return 0

    def _apply_profile(self, profile_name: str, scope: str) -> int:
        """Apply a saved profile."""
        # Import here to avoid circular import
        from pathmanager.path_manager import PathManager
        # Find and apply profile
        profiles_dir = Path(os.environ.get("APPDATA", Path.home())) / "PathManager" / "profiles"
        profile_file = profiles_dir / f"{profile_name}.json"
        if profile_file.exists():
            import json
            with open(profile_file) as f:
                profile = json.load(f)
            self._write_path(scope, profile.get("paths", []))
            for key, value in profile.get("env_vars", {}).items():
                self._write_env_var(scope, key, value)
            print(f"Applied profile: {profile_name}")
            return 0
        else:
            print(f"Profile not found: {profile_name}")
            return 1

    @staticmethod
    def is_admin() -> bool:
        """Check if current process has elevated administrator token."""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except Exception:
            return False

    def require_admin(self, scope: str) -> None:
        """Raise AdminRequiredError if scope is system and not elevated."""
        if scope == "system" and not self.is_admin():
            raise AdminRequiredError(
                "Administrator privileges required for system scope. "
                "Please reopen terminal as Administrator."
            )

    def _get_registry_key(self, scope: str, write: bool = False):
        """Get registry key for PATH."""
        if scope == "user":
            hkey = self._user_hkey
            subkey = self.USER_PATH_KEY
        else:
            hkey = self._system_hkey
            subkey = self.SYSTEM_PATH_KEY

        access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if write else 0)
        return winreg.OpenKey(hkey, subkey, 0, access)

    def _read_path(self, scope: str) -> List[str]:
        """Read PATH entries from registry."""
        try:
            with self._get_registry_key(scope) as key:
                value, _ = winreg.QueryValueEx(key, self.PATH_VALUE_NAME)
                return [p for p in value.split(";") if p]
        except FileNotFoundError:
            return []
        except OSError as e:
            raise RuntimeError(f"Failed to read {scope} PATH: {e}")

    def _write_path(self, scope: str, paths: List[str]) -> None:
        """Write PATH entries to registry."""
        self.require_admin(scope)
        try:
            with self._get_registry_key(scope, write=True) as key:
                winreg.SetValueEx(key, self.PATH_VALUE_NAME, 0, winreg.REG_EXPAND_SZ, ";".join(paths))
        except OSError as e:
            raise RuntimeError(f"Failed to write {scope} PATH: {e}")

        # Broadcast environment change
        self._broadcast_env_change()

    def _save_history(self, scope: str, paths: List[str]) -> None:
        """Save PATH state to history stack before modification."""
        import datetime
        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        history_file = self._history_dir / f"{scope}_history.json"

        entry = {
            "timestamp": timestamp,
            "scope": scope,
            "paths": paths,
            "checksum": f"sha256: {self._compute_checksum({'paths': paths})}"
        }

        history = []
        if history_file.exists():
            try:
                history = json.loads(history_file.read_text())
            except (json.JSONDecodeError, OSError):
                history = []

        history.append(entry)
        # Keep only last 50 entries
        if len(history) > 50:
            history = history[-50:]

        history_file.write_text(json.dumps(history, indent=2))

    def undo(self, scope: str) -> int:
        """Undo last PATH modification by restoring from history."""
        history_file = self._history_dir / f"{scope}_history.json"

        if not history_file.exists():
            print(f"No history found for {scope} scope", file=sys.stderr)
            return 1

        try:
            history = json.loads(history_file.read_text())
        except (json.JSONDecodeError, OSError) as e:
            print(f"Error reading history: {e}", file=sys.stderr)
            return 1

        if not history:
            print(f"No history entries for {scope} scope", file=sys.stderr)
            return 1

        # Pop last entry (most recent)
        last_entry = history.pop()
        paths_to_restore = last_entry.get("paths", [])

        try:
            self._write_path(scope, paths_to_restore)
        except RuntimeError as e:
            print(f"Failed to restore PATH: {e}", file=sys.stderr)
            return 1

        # Save updated history
        history_file.write_text(json.dumps(history, indent=2))

        print(f"Undone last change to {scope} PATH ({len(paths_to_restore)} entries restored)")
        return 0

    def history(self, scope: str, limit: int = 20) -> int:
        """Show history of PATH modifications."""
        history_file = self._history_dir / f"{scope}_history.json"

        if not history_file.exists():
            print(f"No history found for {scope} scope")
            return 0

        try:
            history = json.loads(history_file.read_text())
        except (json.JSONDecodeError, OSError) as e:
            print(f"Error reading history: {e}", file=sys.stderr)
            return 1

        if not history:
            print(f"No history entries for {scope} scope")
            return 0

        # Show most recent first
        history = list(reversed(history))

        if limit > 0:
            history = history[:limit]

        print(f"PATH History ({scope} scope, showing {len(history)} entries): ")
        print()

        for i, entry in enumerate(history, 1):
            timestamp = entry.get("timestamp", "unknown")
            paths = entry.get("paths", [])
            checksum = entry.get("checksum", "no-checksum")

            # Format timestamp for readability
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S UTC")
            except (ValueError, AttributeError):
                formatted_time = timestamp

            print(f"  {i}. [{formatted_time}]")
            print(f"      Entries: {len(paths)}")
            print(f"      Checksum: {checksum}")

            # Show first few paths
            if paths:
                for j, path in enumerate(paths[:3]):
                    print(f"        {path}")
                if len(paths) > 3:
                    print(f"        ... and {len(paths) - 3} more")
            print()

        return 0

    def _get_profiles_dir(self) -> Path:
        """Get profiles directory, creating if needed."""
        profiles_dir = self._history_dir / "profiles"
        profiles_dir.mkdir(parents=True, exist_ok=True)
        return profiles_dir

    def profile_save(self, name: str, scope: str = "user") -> int:
        """Save current PATH as a named profile."""
        profiles_dir = self._get_profiles_dir()
        profile_file = profiles_dir / f"{name}.json"

        paths = self._read_path(scope)

        profile_data = {
            "name": name,
            "scope": scope,
            "paths": paths,
            "created_at": datetime.utcnow().isoformat() + "Z",
        }
        profile_data["checksum"] = f"sha256: {self._compute_checksum(profile_data)}"

        if profile_file.exists():
            print(f"Profile '{name}' already exists. Use a different name or delete first.", file=sys.stderr)
            return 1

        try:
            profile_file.write_text(json.dumps(profile_data, indent=2))
        except OSError as e:
            print(f"Error saving profile: {e}", file=sys.stderr)
            return 1

        print(f"Saved profile '{name}' ({scope} scope, {len(paths)} entries)")
        return 0

    def profile_load(self, name: str, scope: str = "user") -> int:
        """Load PATH from a named profile."""
        profiles_dir = self._get_profiles_dir()
        profile_file = profiles_dir / f"{name}.json"

        if not profile_file.exists():
            print(f"Profile '{name}' not found", file=sys.stderr)
            return 1

        try:
            content = profile_file.read_text()
            profile_data = json.loads(content)
        except (json.JSONDecodeError, OSError) as e:
            print(f"Error reading profile: {e}", file=sys.stderr)
            return 1

        # Validate checksum
        expected_checksum = profile_data.get("checksum", "")
        computed_checksum = f"sha256: {self._compute_checksum(profile_data)}"
        if expected_checksum != computed_checksum:
            print(f"Profile '{name}' checksum mismatch - data may be corrupted", file=sys.stderr)
            return 1

        # Check scope compatibility
        profile_scope = profile_data.get("scope", "user")
        if profile_scope != scope:
            print(f"Warning: Profile '{name}' was saved with scope '{profile_scope}', loading to '{scope}'")

        paths = profile_data.get("paths", [])

        try:
            self._write_path(scope, paths)
        except RuntimeError as e:
            print(f"Failed to restore PATH: {e}", file=sys.stderr)
            return 1

        print(f"Loaded profile '{name}' ({len(paths)} entries restored to {scope} PATH)")
        return 0

    def profile_list(self, json_output: bool = False) -> Union[int, List]:
        """List all saved profiles."""
        profiles_dir = self._get_profiles_dir()

        if not profiles_dir.exists():
            if json_output:
                return []
            print("No profiles found")
            return 0

        profiles = []
        for profile_file in profiles_dir.glob("*.json"):
            try:
                content = profile_file.read_text()
                profile_data = json.loads(content)
                profiles.append({
                    "name": profile_data.get("name", profile_file.stem),
                    "scope": profile_data.get("scope", "unknown"),
                    "entries": len(profile_data.get("paths", [])),
                    "created_at": profile_data.get("created_at", "unknown"),
                })
            except (json.JSONDecodeError, OSError):
                continue

        if not profiles:
            if json_output:
                return []
            print("No profiles found")
            return 0

        # Sort by name
        profiles.sort(key=lambda p: p["name"].lower())

        if json_output:
            return profiles

        print(f"Saved Profiles ({len(profiles)}): ")
        print()
        for profile in profiles:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(profile["created_at"].replace("Z", "+00:00"))
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S UTC")
            except (ValueError, AttributeError):
                formatted_time = profile["created_at"]

            print(f"  {profile['name']} ({profile['scope']} scope, {profile['entries']} entries)")
            print(f"      Created: {formatted_time}")
            print()

        return 0

    def profile_delete(self, name: str) -> int:
        """Delete a saved profile."""
        profiles_dir = self._get_profiles_dir()
        profile_file = profiles_dir / f"{name}.json"

        if not profile_file.exists():
            print(f"Profile '{name}' not found", file=sys.stderr)
            return 1

        try:
            profile_file.unlink()
        except OSError as e:
            print(f"Error deleting profile: {e}", file=sys.stderr)
            return 1

        print(f"Deleted profile '{name}'")
        return 0

    def doctor(self, scope: str = "both", max_length: int = 2048, json_output: bool = False) -> Union[int, Dict]:
        """Run diagnostics on PATH configuration."""
        results = {
            "scope": scope,
            "checks": [],
            "summary": {"ok": 0, "warn": 0, "error": 0}
        }

        scopes_to_check = ["user", "system"] if scope == "both" else [scope]

        for s in scopes_to_check:
            paths = self._read_path(s)
            path_str = ";".join(paths)
            length = len(path_str)

            # Check 1: PATH length
            if length > max_length:
                results["checks"].append({
                    "scope": s,
                    "check": "path_length",
                    "status": "ERROR",
                    "message": f"PATH length ({length}) exceeds {max_length} chars - may cause truncation",
                    "value": length
                })
                results["summary"]["error"] += 1
            elif length > max_length * 0.8:
                results["checks"].append({
                    "scope": s,
                    "check": "path_length",
                    "status": "WARN",
                    "message": f"PATH length ({length}) approaching {max_length} char limit",
                    "value": length
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "path_length",
                    "status": "OK",
                    "message": f"PATH length ({length}) within limits",
                    "value": length
                })
                results["summary"]["ok"] += 1

            # Check 2: Missing directories
            missing = []
            for p in paths:
                if not Path(p).exists():
                    missing.append(p)

            if missing:
                results["checks"].append({
                    "scope": s,
                    "check": "missing_directories",
                    "status": "WARN",
                    "message": f"{len(missing)} directory(s) in PATH do not exist",
                    "details": missing
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "missing_directories",
                    "status": "OK",
                    "message": "All PATH directories exist",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 3: Duplicate entries (case-insensitive)
            seen = {}
            duplicates = []
            for i, p in enumerate(paths):
                lower = p.lower()
                if lower in seen:
                    duplicates.append({"original": paths[seen[lower]], "duplicate": p, "index": i})
                else:
                    seen[lower] = i

            if duplicates:
                results["checks"].append({
                    "scope": s,
                    "check": "duplicates",
                    "status": "WARN",
                    "message": f"{len(duplicates)} duplicate PATH entr(ies) found",
                    "details": duplicates
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "duplicates",
                    "status": "OK",
                    "message": "No duplicate PATH entries",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 4: Empty entries
            empty_entries = [p for p in paths if not p.strip()]
            if empty_entries:
                results["checks"].append({
                    "scope": s,
                    "check": "empty_entries",
                    "status": "WARN",
                    "message": f"{len(empty_entries)} empty PATH entry/entries found",
                    "details": empty_entries
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "empty_entries",
                    "status": "OK",
                    "message": "No empty PATH entries",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 5: Trailing semicolon (would create empty entry at end)
            if path_str.endswith(";"):
                results["checks"].append({
                    "scope": s,
                    "check": "trailing_semicolon",
                    "status": "WARN",
                    "message": "PATH ends with semicolon (creates empty entry)",
                    "details": []
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "trailing_semicolon",
                    "status": "OK",
                    "message": "No trailing semicolon",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 6: Relative paths
            relative_paths = []
            for p in paths:
                try:
                    Path(p).resolve()
                except Exception:
                    pass
                if not os.path.isabs(p):
                    relative_paths.append(p)

            if relative_paths:
                results["checks"].append({
                    "scope": s,
                    "check": "relative_paths",
                    "status": "WARN",
                    "message": f"{len(relative_paths)} relative path(s) in PATH",
                    "details": relative_paths
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "relative_paths",
                    "status": "OK",
                    "message": "All PATH entries are absolute paths",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 7: Expandable environment variables (unexpanded %VAR%)
            unexpanded_vars = []
            for p in paths:
                if "%" in p:
                    unexpanded_vars.append(p)

            if unexpanded_vars:
                results["checks"].append({
                    "scope": s,
                    "check": "unexpanded_variables",
                    "status": "WARN",
                    "message": f"{len(unexpanded_vars)} PATH entr(ies) contain unexpanded environment variables",
                    "details": unexpanded_vars
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "unexpanded_variables",
                    "status": "OK",
                    "message": "No unexpanded environment variables in PATH",
                    "details": []
                })
                results["summary"]["ok"] += 1

            # Check 8: Long individual entries (> 260 chars)
            long_entries = [p for p in paths if len(p) > 260]
            if long_entries:
                results["checks"].append({
                    "scope": s,
                    "check": "long_entries",
                    "status": "WARN",
                    "message": f"{len(long_entries)} PATH entr(ies) exceed 260 chars (MAX_PATH)",
                    "details": long_entries
                })
                results["summary"]["warn"] += 1
            else:
                results["checks"].append({
                    "scope": s,
                    "check": "long_entries",
                    "status": "OK",
                    "message": "All PATH entries within MAX_PATH (260 chars)",
                    "details": []
                })
                results["summary"]["ok"] += 1

        if json_output:
            return results

        # Human-readable output
        self._print_doctor_results(results)
        return 0

    def doctor_fix(self, scope: str = "both", max_length: int = 2048, json_output: bool = False) -> Union[int, Dict]:
        """Run diagnostics and automatically fix fixable issues."""
        scopes_to_fix = ["user", "system"] if scope == "both" else [scope]
        total_fixed = 0
        results = {}

        for s in scopes_to_fix:
            if not self.is_admin() and s == "system":
                msg = f"Skipping {s} scope: requires administrator privileges"
                if json_output:
                    results[s] = {"skipped": True, "reason": msg}
                else:
                    print(msg)
                continue

            paths = self._read_path(s)
            original_count = len(paths)
            fixed = 0
            fixes_applied = []

            # Fix 1: Remove empty entries
            paths = [p for p in paths if p.strip()]
            if len(paths) < original_count:
                fixed += original_count - len(paths)
                fixes_applied.append(f"Removed {original_count - len(paths)} empty entries")
                original_count = len(paths)

            # Fix 2: Remove duplicates (keep first occurrence)
            seen = set()
            deduped = []
            for p in paths:
                lower = p.lower()
                if lower not in seen:
                    seen.add(lower)
                    deduped.append(p)
            if len(deduped) < original_count:
                fixed += original_count - len(deduped)
                fixes_applied.append(f"Removed {original_count - len(deduped)} duplicate entries")
                paths = deduped
                original_count = len(paths)

            # Fix 3: Remove missing directories
            existing = [p for p in paths if Path(p).exists()]
            if len(existing) < original_count:
                fixed += original_count - len(existing)
                fixes_applied.append(f"Removed {original_count - len(existing)} missing directories")
                paths = existing

            # Fix 4: Remove trailing semicolon (already handled by empty entry removal)
            path_str = ";".join(paths)
            if path_str.endswith(";"):
                paths = [p for p in paths if p]
                path_str = ";".join(paths)
                fixed += 1
                fixes_applied.append("Removed trailing semicolon")

            if fixed > 0:
                self._write_path(s, paths)
                if json_output:
                    results[s] = {"fixed": fixed, "fixes": fixes_applied, "remaining_entries": len(paths)}
                else:
                    print(f"Fixed {fixed} issue(s) in {s} scope")
                total_fixed += fixed
            else:
                if json_output:
                    results[s] = {"fixed": 0, "fixes": [], "remaining_entries": len(paths)}
                else:
                    print(f"No fixable issues in {s} scope")

        if json_output:
            results["total_fixed"] = total_fixed
            return results
        else:
            print(f"Total fixed: {total_fixed}")
            return 0

    def get_app_paths(self, scope: str = "user") -> Dict[str, str]:
        """Get App Paths from registry (per-application path overrides)."""
        if scope == "user":
            key_path = r"Software\Microsoft\Windows\CurrentVersion\App Paths"
            hkey = winreg.HKEY_CURRENT_USER
        else:
            key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"
            hkey = winreg.HKEY_LOCAL_MACHINE

        app_paths = {}
        try:
            with winreg.OpenKey(hkey, key_path, 0, winreg.KEY_READ) as key:
                i = 0
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, subkey_name, 0, winreg.KEY_READ) as subkey:
                            path_val = winreg.QueryValueEx(subkey, "")[0]
                            if path_val:
                                app_paths[subkey_name] = path_val
                    except OSError:
                        break
                    i += 1
        except OSError:
            pass
        return app_paths

    def get_known_folders(self) -> Dict[str, str]:
        """Get Windows Known Folders via SHGetKnownFolderPath."""
        known_folders = {}

        # Common Known Folder GUIDs
        folder_guids = {
            "Desktop": "{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}",
            "Documents": "{FDD39AD0-238F-46AF-ADB4-6C85480369C7}",
            "Downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
            "Music": "{4BD8D571-6D19-48D3-BE97-422220080E43}",
            "Pictures": "{33E28130-4E1E-4676-835A-98395C3BC3BB}",
            "Videos": "{18989B1D-99B5-455B-841C-AB7C74E4DDFC}",
            "AppData": "{FDD39AD0-238F-46AF-ADB4-6C85480369C7}",
            "LocalAppData": "{F1B32785-6FBA-4FCF-9D55-7B8E7F157091}",
            "ProgramFiles": "{905e63b6-c1bf-494e-b29c-65b732d3d21a}",
            "ProgramFilesX86": "{7C5A4049-BFAE-429D-8FD9-06E1DB5B2F22}",
            "System": "{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}",
            "Windows": "{F38BF404-1D43-42F2-9305-67DE0B28FC23}",
            "ProgramData": "{62AB5D82-FDC1-4DC3-A9DD-070D1D495D97}",
            "Public": "{DFDF76A2-C82A-4D63-906A-5644AC457385}",
            "UserProfile": "{59031A47-3F72-44A7-89C5-5595FE6B30EE}",
        }

        # Use SHGetKnownFolderPath via ctypes
        try:
            from ctypes import windll, byref, create_unicode_buffer
            from ctypes.wintypes import GUID, HRESULT

            SHGetKnownFolderPath = windll.shell32.SHGetKnownFolderPath
            SHGetKnownFolderPath.argtypes = [GUID, ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_wchar_p)]
            SHGetKnownFolderPath.restype = HRESULT

            def guid_from_string(guid_str: str) -> GUID:
                g = GUID()
                windll.ole32.CLSIDFromString(guid_str, byref(g))
                return g

            for name, guid_str in folder_guids.items():
                try:
                    guid = guid_from_string(guid_str)
                    path_ptr = ctypes.c_wchar_p()
                    hr = SHGetKnownFolderPath(guid, 0, None, byref(path_ptr))
                    if hr == 0 and path_ptr.value:
                        known_folders[name] = path_ptr.value
                        windll.ole32.CoTaskMemFree(path_ptr)
                except Exception:
                    pass
        except Exception:
            # Fallback to environment variables
            fallback = {
                "Desktop": os.environ.get("USERPROFILE", "") + r"\Desktop",
                "Documents": os.environ.get("USERPROFILE", "") + r"\Documents",
                "Downloads": os.environ.get("USERPROFILE", "") + r"\Downloads",
                "AppData": os.environ.get("APPDATA", ""),
                "LocalAppData": os.environ.get("LOCALAPPDATA", ""),
                "ProgramFiles": os.environ.get("ProgramFiles", ""),
                "ProgramFilesX86": os.environ.get("ProgramFiles(x86)", ""),
                "System": os.environ.get("SystemRoot", "") + r"\System32",
                "Windows": os.environ.get("SystemRoot", ""),
                "ProgramData": os.environ.get("ProgramData", ""),
                "Public": os.environ.get("PUBLIC", ""),
                "UserProfile": os.environ.get("USERPROFILE", ""),
            }
            known_folders.update({k: v for k, v in fallback.items() if v})

        return known_folders

    def _print_doctor_results(self, results: dict) -> None:
        """Print doctor results in formatted table."""
        ui = get_ui()
        console = ui.console

        console.print()
        console.print(Rule("[bold cyan]PathManager Doctor Report[/bold cyan]"))
        console.print()

        for check in results["checks"]:
            scope = check["scope"]
            status = check["status"]
            message = check["message"]

            if status == "OK":
                icon = "[green][OK][/green]"
                style = "green"
            elif status == "WARN":
                icon = "[yellow][WARN][/yellow]"
                style = "yellow"
            else:  # ERROR
                icon = "[red][ERROR][/red]"
                style = "red"

            console.print(f"  {icon} [{style}]{scope.upper()}[/{style}] {check['check'].replace('_', ' ').title()}: {message}")

            # Print details if any
            if check.get("details"):
                details = check["details"]
                if isinstance(details, list) and details:
                    for d in details[:5]:  # Show max 5
                        if isinstance(d, dict):
                            if "original" in d:
                                console.print(f"      [dim]-> {d['original']} (duplicate of {d['duplicate']})[/dim]")
                            else:
                                console.print(f"      [dim]-> {d}[/dim]")
                        else:
                            console.print(f"      [dim]-> {d}[/dim]")
                    if len(details) > 5:
                        console.print(f"      [dim]... and {len(details) - 5} more[/dim]")

        # Summary
        console.print()
        console.print(Rule("[bold]Summary[/bold]"))
        s = results["summary"]
        console.print(f"  [green][OK][/green]   {s['ok']}")
        console.print(f"  [yellow][WARN][/yellow] {s['warn']}")
        console.print(f"  [red][ERROR][/red]  {s['error']}")
        console.print()

        if s["error"] > 0:
            console.print("[red][ERROR] Doctor found ERROR(s) - PATH configuration has critical issues[/red]")
        elif s["warn"] > 0:
            console.print("[yellow][WARN] Doctor found WARNING(s) - PATH configuration has minor issues[/yellow]")
        else:
            console.print("[green][OK] All checks passed - PATH configuration is healthy[/green]")

    def _broadcast_env_change(self) -> None:
        """Broadcast WM_SETTINGCHANGE to notify apps of PATH change."""
        import ctypes
        HWND_BROADCAST = 0xFFFF
        WM_SETTINGCHANGE = 0x001A
        SMTO_ABORTIFHUNG = 0x0002
        result = ctypes.c_long()
        ctypes.windll.user32.SendMessageTimeoutW(
            HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment",
            SMTO_ABORTIFHUNG, 5000, ctypes.byref(result)
        )

    def list_paths(self, scope: str) -> int:
        """List all PATH entries."""
        paths = self._read_path(scope)
        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        print(f"{scope.capitalize()} PATH entries: ")
        for i, path in enumerate(paths, 1):
            exists = "[OK]" if Path(path).exists() else "[MISSING]"
            print(f"  {i:3d}. [{exists}] {path}")  # noqa: E231
        return 0

    def add_path(self, path: Path, scope: str, validate: bool = True) -> Tuple[int, bool]:
        """Add directory to PATH. Returns (exit_code, already_exists)."""
        self.require_admin(scope)
        path_str = str(path.resolve())

        if validate and not path.exists():
            print(f"Error: Path does not exist: {path_str}", file=sys.stderr)
            return 1, False

        paths = self._read_path(scope)

        # Check if already exists (case-insensitive on Windows)
        if any(p.lower() == path_str.lower() for p in paths):
            return 0, True

        # Save history before modification
        self._save_history(scope, paths)

        paths.append(path_str)
        self._write_path(scope, paths)
        return 0, False

    def remove_path(self, path: Path, scope: str) -> int:
        """Remove directory from PATH."""
        path_str = str(path.resolve())
        paths = self._read_path(scope)

        original_len = len(paths)
        paths = [p for p in paths if p.lower() not in (path_str.lower(),)]

        if len(paths) == original_len:
            print(f"Path not found in {scope} PATH: {path_str} ")  # noqa: E713
            return 1

        # Save history before modification
        self._save_history(scope, self._read_path(scope))

        self._write_path(scope, paths)
        print(f"Removed from {scope} PATH: {path_str}")
        return 0

    def _compute_checksum(self, data: dict) -> str:
        """Compute SHA-256 checksum of backup data (excluding checksum field)."""
        data_copy = data.copy()
        data_copy.pop("checksum", None)
        content = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(content.encode()).hexdigest()

    def _validate_backup(self, data: dict) -> None:
        """Validate backup JSON schema, version, and checksum."""
        # Check version
        version = data.get("version")
        if version is None:
            raise BackupVersionError("Missing backup version")
        if version != 2:
            raise BackupVersionError(f"Unsupported backup version: {version} (expected 2)")

        # Check required fields
        required_fields = ["scope", "paths", "created_at", "checksum"]
        for field in required_fields:
            if field not in data:
                raise BackupValidationError(f"Missing required field: {field}")

        # Validate paths is a list
        paths = data.get("paths")
        if not isinstance(paths, list):
            raise BackupValidationError("'paths' must be a list")

        # Validate scope
        scope = data.get("scope")
        if scope not in ("user", "system"):
            raise BackupValidationError(f"Invalid scope: {scope}")

        # Verify checksum
        expected_checksum = data.get("checksum")
        if not expected_checksum or not expected_checksum.startswith("sha256:"):
            raise BackupIntegrityError("Invalid or missing checksum")

        computed_checksum = self._compute_checksum(data)
        if expected_checksum != f"sha256: {computed_checksum}":  # noqa: E701
            raise BackupIntegrityError(f"Checksum mismatch: expected {expected_checksum}, got sha256: {computed_checksum}")

    def backup(self, scope: str, output: Optional[Path] = None) -> int:
        """Backup current PATH to file or stdout (v2 format with checksum)."""
        paths = self._read_path(scope)
        data = {
            "version": 2,
            "scope": scope,
            "paths": paths,
            "created_at": datetime.utcnow().isoformat() + "Z",
        }
        data["checksum"] = f"sha256: {self._compute_checksum(data)}"

        json_str = json.dumps(data, indent=2)
        if output:
            output.write_text(json_str)
            print(f"Backed up {scope} PATH to {output}")
        else:
            print(json_str)
        return 0

    def restore(self, backup_file: Path, scope: str) -> int:
        """Restore PATH from backup file with validation."""
        try:
            content = backup_file.read_text()
            data = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"Error reading backup: invalid JSON - {e}", file=sys.stderr)
            return 1
        except OSError as e:
            print(f"Error reading backup: {e}", file=sys.stderr)
            return 1

        try:
            self._validate_backup(data)
        except BackupVersionError as e:
            print(f"Backup validation failed: {e}", file=sys.stderr)
            return 1
        except BackupIntegrityError as e:
            print(f"Backup integrity check failed: {e}", file=sys.stderr)
            return 1
        except BackupValidationError as e:
            print(f"Backup validation failed: {e}", file=sys.stderr)
            return 1

        if data.get("scope") != scope:
            print(f"Warning: Backup scope ({data.get('scope')}) differs from target ({scope})")

        paths = data.get("paths", [])
        self._write_path(scope, paths)
        print(f"Restored {len(paths)} entries to {scope} PATH")
        return 0

    def contains_path(self, path: Path, scope: str) -> int:
        """Check if a directory exists in PATH."""
        path_str = str(path.resolve())
        # Normalize: remove trailing slash for comparison
        path_str_norm = path_str.rstrip("\\/")
        paths = self._read_path(scope)

        found = any(p.rstrip("\\/").lower() == path_str_norm.lower() for p in paths)

        if found:
            print(f"Found in {scope} PATH: {path_str}")
            return 0
        else:
            print(f"Not found in {scope} PATH: {path_str}")
            return 1

    def check_path(self, scope: str) -> int:
        """Check PATH entries for validity (existence on filesystem)."""
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        print(f"{scope.capitalize()} PATH validation: ")
        missing_count = 0
        for i, path in enumerate(paths, 1):
            exists = Path(path).exists()
            status = "[OK]" if exists else "[MISSING]"
            if not exists:
                missing_count += 1
            print(f"  {i:3d}. [{status}] {path} ")  # noqa: E231

        print(f"\nSummary: {len(paths)} total, {missing_count} missing, {len(paths) - missing_count} valid")
        return 1 if missing_count > 0 else 0

    def find_duplicates(self, scope: str) -> int:
        """Find duplicate entries in PATH (case-insensitive)."""
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        # Track seen paths (normalized) and their indices
        seen: Dict[str, List[int]] = {}
        for i, path in enumerate(paths):
            norm = path.rstrip("\\/").lower()
            if norm not in seen:
                seen[norm] = []
            seen[norm].append(i)

        # Find duplicates
        duplicates = {norm: indices for norm, indices in seen.items() if len(indices) > 1}

        if not duplicates:
            print(f"No duplicates found in {scope} PATH")
            return 0

        print(f"Duplicates in {scope} PATH: ")
        for norm, indices in duplicates.items():
            print(f"  Path: {paths[indices[0]]}")
            for idx in indices:
                print(f"    Entry {idx + 1}: {paths[idx]}")

        total_dupes = sum(len(v) - 1 for v in duplicates.values())
        print(f"\nTotal: {len(duplicates)} duplicate paths, {total_dupes} extra entries")
        return 1

    def sort_path(self, scope: str) -> int:
        """Sort PATH entries alphabetically (case-insensitive)."""
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        # Sort case-insensitively, preserving original case
        sorted_paths = sorted(paths, key=lambda p: p.lower())

        if sorted_paths == paths:
            print(f"{scope.capitalize()} PATH is already sorted")
            return 0

        # Save history before modification
        self._save_history(scope, paths)

        self._write_path(scope, sorted_paths)
        print(f"{scope.capitalize()} PATH sorted alphabetically")
        print(f"Entries: {len(sorted_paths)}")
        return 0

    def clear_path(self, scope: str, dry_run: bool = False, force: bool = False) -> int:
        """Remove invalid (missing) PATH entries."""
        self.require_admin(scope)
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        # Find missing entries
        missing = [(i, p) for i, p in enumerate(paths) if not Path(p).exists()]

        if not missing:
            print(f"No invalid entries found in {scope} PATH")
            return 0

        print(f"Invalid entries in {scope} PATH: ")
        for i, (idx, path) in enumerate(missing, 1):
            print(f"  {i}. [{idx + 1}] {path}")

        if dry_run:
            print(f"\n[DRY RUN] Would remove {len(missing)} invalid entries")
            return 0

        if not force:
            try:
                confirm = input(f"\nRemove {len(missing)} invalid entries? [y/N]: ").strip().lower()
                if confirm not in ('y', 'yes'):
                    print("Cancelled")
                    return 0
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled")
                return 1

        # Save history before modification
        self._save_history(scope, paths)

        # Remove missing entries (from end to preserve indices)
        new_paths = [p for p in paths if Path(p).exists()]
        self._write_path(scope, new_paths)
        print(f"Removed {len(missing)} invalid entries from {scope} PATH")
        return 0

    # --- Environment Variable Methods ---

    def _get_env_registry_key(self, scope: str, write: bool = False):
        """Get registry key for environment variables."""
        if scope == "user":
            hkey = self._user_hkey
            subkey = self.USER_PATH_KEY  # "Environment"
        else:
            hkey = self._system_hkey
            subkey = self.SYSTEM_PATH_KEY  # "SYSTEM\CurrentControlSet\Control\Session Manager\Environment"

        access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if write else 0)
        return winreg.OpenKey(hkey, subkey, 0, access)

    def _read_env_vars(self, scope: str) -> dict:
        """Read all environment variables from registry."""
        try:
            with self._get_env_registry_key(scope) as key:
                env_vars = {}
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        env_vars[name] = value
                        i += 1
                    except OSError:
                        break
                return env_vars
        except FileNotFoundError:
            return {}
        except OSError as e:
            raise RuntimeError(f"Failed to read {scope} environment variables: {e}")

    def _write_env_var(self, scope: str, name: str, value: str) -> None:
        """Write a single environment variable to registry."""
        self.require_admin(scope)
        try:
            with self._get_env_registry_key(scope, write=True) as key:
                winreg.SetValueEx(key, name, 0, winreg.REG_EXPAND_SZ, value)
        except OSError as e:
            raise RuntimeError(f"Failed to write {scope} env var {name}: {e}")
        self._broadcast_env_change()

    def _delete_env_var(self, scope: str, name: str) -> None:
        """Delete an environment variable from registry."""
        self.require_admin(scope)
        try:
            with self._get_env_registry_key(scope, write=True) as key:
                winreg.DeleteValue(key, name)
        except FileNotFoundError:
            raise RuntimeError(f"Environment variable not found: {name}")
        except OSError as e:
            raise RuntimeError(f"Failed to delete {scope} env var {name}: {e}")
        self._broadcast_env_change()

    def list_env(self, scope: str) -> int:
        """List all environment variables."""
        env_vars = self._read_env_vars(scope)

        if not env_vars:
            print(f"No environment variables in {scope} scope")
            return 0

        print(f"{scope.capitalize()} environment variables: ")
        # Sort by name for consistent output
        for name in sorted(env_vars.keys(), key=str.lower):
            value = env_vars[name]
            # Truncate long values for display
            display_value = value if len(value) <= 80 else value[:77] + "..."
            print(f"  {name}={display_value}")
        print(f"\nTotal: {len(env_vars)} variables")
        return 0

    def get_env(self, name: str, scope: str) -> int:
        """Get a specific environment variable."""
        env_vars = self._read_env_vars(scope)

        if name in env_vars:
            print(f"{name}={env_vars[name]}")
            return 0
        else:
            # Case-insensitive search
            for key, value in env_vars.items():
                if key.lower() == name.lower():
                    print(f"{key}={value}")
                    return 0
            print(f"Environment variable not found: {name}")
            return 1

    def set_env(self, name: str, value: str, scope: str) -> int:
        """Set an environment variable."""
        self.require_admin(scope)
        env_vars = self._read_env_vars(scope)

        # Check if exists (case-insensitive)
        existing_key = None
        for key in env_vars:
            if key.lower() == name.lower():
                existing_key = key
                break

        if existing_key:
            print(f"Updating {scope} environment variable: {existing_key}={value}")
        else:
            print(f"Setting {scope} environment variable: {name}={value}")

        self._write_env_var(scope, name, value)
        return 0

    def delete_env(self, name: str, scope: str, force: bool = False) -> int:
        """Delete an environment variable."""
        self.require_admin(scope)
        env_vars = self._read_env_vars(scope)

        # Find actual key name (case-insensitive)
        actual_name = None
        for key in env_vars:
            if key.lower() == name.lower():
                actual_name = key
                break

        if not actual_name:
            print(f"Environment variable not found: {name}")
            return 1

        if not force:
            try:
                confirm = input(f"Delete {scope} environment variable '{actual_name}'? [y/N]: ").strip().lower()
                if confirm not in ('y', 'yes'):
                    print("Cancelled")
                    return 0
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled")
                return 1

        self._delete_env_var(scope, actual_name)
        print(f"Deleted {scope} environment variable: {actual_name}")
        return 0

    def rename_env(self, old_name: str, new_name: str, scope: str) -> int:
        """Rename an environment variable."""
        self.require_admin(scope)
        env_vars = self._read_env_vars(scope)

        # Find actual old key name (case-insensitive)
        actual_old = None
        for key in env_vars:
            if key.lower() == old_name.lower():
                actual_old = key
                break

        if not actual_old:
            print(f"Environment variable not found: {old_name}")
            return 1

        # Check if new name already exists (case-insensitive)
        for key in env_vars:
            if key.lower() == new_name.lower():
                print(f"Environment variable already exists: {key}")
                return 1

        value = env_vars[actual_old]
        self._delete_env_var(scope, actual_old)
        self._write_env_var(scope, new_name, value)
        print(f"Renamed {scope} environment variable: {actual_old} -> {new_name}")
        return 0

    def load_env_file(self, env_file: Path, scope: str = "user", override: bool = False) -> int:
        """Load environment variables from .env file."""
        if not env_file.exists():
            print(f"Environment file not found: {env_file}")
            return 1

        self.require_admin(scope)
        try:
            content = env_file.read_text(encoding="utf-8")
        except OSError as e:
            print(f"Error reading {env_file}: {e}")
            return 1

        env_vars = {}
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"\'')
            env_vars[key] = value

        if not env_vars:
            print("No valid environment variables found in file")
            return 0

        current_env = self._read_env_vars(scope)
        added = 0
        skipped = 0

        for key, value in env_vars.items():
            if key in current_env and not override:
                skipped += 1
                continue
            self._write_env_var(scope, key, value)
            added += 1

        print(f"Loaded {added} environment variable(s) from {env_file} into {scope} scope")
        if skipped:
            print(f"Skipped {skipped} existing variable(s) (use --override to replace)")
        return 0

    def diff_backups(self, backup_file1: Path, backup_file2: Path) -> int:
        """Compare two backup files and show differences."""
        try:
            content1 = backup_file1.read_text()
            data1 = json.loads(content1)
        except json.JSONDecodeError as e:
            print(f"Error reading {backup_file1}: invalid JSON - {e}", file=sys.stderr)
            return 1
        except OSError as e:
            print(f"Error reading {backup_file1}: {e}", file=sys.stderr)
            return 1

        try:
            content2 = backup_file2.read_text()
            data2 = json.loads(content2)
        except json.JSONDecodeError as e:
            print(f"Error reading {backup_file2}: invalid JSON - {e}", file=sys.stderr)
            return 1
        except OSError as e:
            print(f"Error reading {backup_file2}: {e}", file=sys.stderr)
            return 1

        try:
            self._validate_backup(data1)
        except (BackupVersionError, BackupIntegrityError, BackupValidationError) as e:
            print(f"Backup 1 validation failed: {e}", file=sys.stderr)
            return 1

        try:
            self._validate_backup(data2)
        except (BackupVersionError, BackupIntegrityError, BackupValidationError) as e:
            print(f"Backup 2 validation failed: {e}", file=sys.stderr)
            return 1

        scope1 = data1.get("scope", "unknown")
        scope2 = data2.get("scope", "unknown")
        paths1 = set(data1.get("paths", []))
        paths2 = set(data2.get("paths", []))

        added = paths2 - paths1
        removed = paths1 - paths2
        common = paths1 & paths2

        print("Comparing backups:")
        print(f"  Backup 1: {backup_file1} (scope: {scope1}, {len(paths1)} entries)")
        print(f"  Backup 2: {backup_file2} (scope: {scope2}, {len(paths2)} entries)")
        print()

        if added:
            print(f"Added ({len(added)}): ")
            for path in sorted(added):
                print(f"  + {path}")  # noqa: E221
            print()

        if removed:
            print(f"Removed ({len(removed)}): ")
            for path in sorted(removed):
                print(f"  - {path}")  # noqa: E221
            print()

        if common:
            print(f"Unchanged ({len(common)}): ")
            for path in sorted(common):
                print(f"    {path}")
            print()

        print(f"Summary: {len(added)} added, {len(removed)} removed, {len(common)} unchanged")
        return 1 if (added or removed) else 0

    def export_config(self, output_path: Path | str, scope: str = "both", format: str = "json", ui=None, json_output: bool = False) -> int:
        output_path = Path(output_path)
        """Export full configuration (PATH, env vars, profiles, App Paths) to file."""
        config = {"version": "1.0", "scope": scope, "exported_at": datetime.now().isoformat()}

        scopes = ["user", "system"] if scope == "both" else [scope]

        for s in scopes:
            key = "user" if s == "user" else "system"
            config[key] = {}

            # PATH entries
            paths = self._read_path(s)
            config[key]["path"] = paths

            # Environment variables
            env_vars = self._read_env_vars(s)
            config[key]["env_vars"] = env_vars

            # Profiles
            import json
            profiles_dir = self._get_profiles_dir()
            profiles_file = profiles_dir / "profiles.json"
            if profiles_file.exists():
                with open(profiles_file) as f:
                    all_profiles = json.load(f)
                config[key]["profiles"] = {k: v for k, v in all_profiles.items() if v.get("scope") == s}

            # App Paths
            app_paths = self.get_app_paths(s)
            config[key]["app_paths"] = app_paths

        # Known folders (always same, but include for completeness)
        known = self.get_known_folders()
        config["known_folders"] = {name: str(path) for name, path in known.items()}

        # Write output
        if format == "json":
            output_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
        elif format == "toml":
            if tomli_w is None:
                raise RuntimeError("tomli_w not installed. Run: pip install tomli_w")
            output_path.write_text(tomli_w.dumps(config), encoding="utf-8")

        if not json_output and ui:
            ui.print_success(f"Configuration exported to {output_path} ({format})")
        elif json_output:
            print(json.dumps({"success": True, "file": str(output_path), "format": format}))
        return 0

    def import_config(self, input_path: Path, scope: str = "both", dry_run: bool = False, force: bool = False, ui=None, json_output: bool = False) -> int:
        """Import configuration from file."""
        if not input_path.exists():
            if json_output:
                print(json.dumps({"success": False, "error": f"File not found: {input_path}"}))
            else:
                if ui:
                    ui.print_error(f"File not found: {input_path}")
                else:
                    print(f"Error: File not found: {input_path}")
            return 1

        # Load config
        content = input_path.read_text(encoding="utf-8")
        if input_path.suffix.lower() in [".toml", ".tml"]:
            config = tomllib.loads(content)
        else:
            config = json.loads(content)

        if config.get("version") != "1.0":
            if json_output:
                print(json.dumps({"success": False, "error": f"Unsupported config version: {config.get('version')}"}))
            else:
                if ui:
                    ui.print_error(f"Unsupported config version: {config.get('version')}")
                else:
                    print(f"Error: Unsupported config version: {config.get('version')}")
            return 1

        scopes = ["user", "system"] if scope == "both" else [scope]
        actions = []

        for s in scopes:
            key = "user" if s == "user" else "system"
            if key not in config:
                continue

            scope_config = config[key]

            # PATH entries
            if "path" in scope_config:
                current_paths = self._read_path(s)
                new_paths = [p for p in scope_config["path"] if p not in current_paths]
                if new_paths:
                    actions.append(f"PATH ({s}): add {len(new_paths)} entries")
                    if not dry_run:
                        for path in new_paths:
                            self.add_path(Path(path), s)

            # Environment variables
            if "env_vars" in scope_config:
                current_env = self._read_env_vars(s)
                new_env = {k: v for k, v in scope_config["env_vars"].items() if k not in current_env}
                if new_env:
                    actions.append(f"Env vars ({s}): add {len(new_env)} variables")
                    if not dry_run:
                        for name, value in new_env.items():
                            self.set_env(name, value, s)

            # Profiles
            if "profiles" in scope_config:
                new_profiles = list(scope_config["profiles"].keys())
                if new_profiles:
                    actions.append(f"Profiles ({s}): add {len(new_profiles)} profiles")
                    if not dry_run:
                        profiles_dir = self._get_profiles_dir()
                        profiles_file = profiles_dir / "profiles.json"
                        if profiles_file.exists():
                            with open(profiles_file) as f:
                                all_profiles = json.load(f)
                        else:
                            all_profiles = {}
                        all_profiles.update(scope_config["profiles"])
                        with open(profiles_file, "w") as f:
                            json.dump(all_profiles, f, indent=2)

            # App Paths
            if "app_paths" in scope_config:
                current_app_paths = self.get_app_paths(s)
                new_app_paths = {k: v for k, v in scope_config["app_paths"].items()
                                if k not in current_app_paths}
                if new_app_paths:
                    actions.append(f"App Paths ({s}): add {len(new_app_paths)} entries")
                    if not dry_run:
                        for name, path in new_app_paths.items():
                            self.add_app_path(name, path, s)

        if dry_run:
            if json_output:
                print(json.dumps({"success": True, "dry_run": True, "actions": actions}))
            else:
                if ui:
                    ui.print_info("Dry run - would perform:")
                else:
                    print("Dry run - would perform:")
                for action in actions:
                    print(f"  {action}")
            return 0

        if not force and actions:
            if json_output:
                print(json.dumps({"success": False, "error": "Confirmation required. Use --force to skip.", "actions": actions}))
            else:
                if ui:
                    ui.print_warning("Import would perform:")
                else:
                    print("Import would perform:")
                for action in actions:
                    print(f"  {action}")
                print()
                confirm = input("Proceed? [y/N]: ")
                if confirm.lower() != "y":
                    if ui:
                        ui.print_info("Import cancelled")
                    else:
                        print("Import cancelled")
                    return 1

        if not json_output and ui:
            ui.print_success(f"Configuration imported from {input_path}")
        elif json_output:
            print(json.dumps({"success": True, "file": str(input_path), "actions": actions}))
        return 0
