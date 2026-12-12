"""Core PATH management logic for Windows."""

import os
import sys
import json
import winreg
from pathlib import Path
from typing import List, Optional


class PathManager:
    """Manage Windows PATH environment variables via registry."""

    USER_PATH_KEY = r"Environment"
    SYSTEM_PATH_KEY = r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
    PATH_VALUE_NAME = "Path"

    def __init__(self):
        self._user_hkey = winreg.HKEY_CURRENT_USER
        self._system_hkey = winreg.HKEY_LOCAL_MACHINE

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
        try:
            with self._get_registry_key(scope, write=True) as key:
                winreg.SetValueEx(key, self.PATH_VALUE_NAME, 0, winreg.REG_EXPAND_SZ, ";".join(paths))
        except OSError as e:
            raise RuntimeError(f"Failed to write {scope} PATH: {e}")

        # Broadcast environment change
        self._broadcast_env_change()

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

        print(f"{scope.capitalize()} PATH entries:")
        for i, path in enumerate(paths, 1):
            exists = "[OK]" if Path(path).exists() else "[MISSING]"
            print(f"  {i:3d}. [{exists}] {path}")
        return 0

    def add_path(self, path: Path, scope: str, validate: bool = True) -> int:
        """Add directory to PATH."""
        path_str = str(path.resolve())

        if validate and not path.exists():
            print(f"Error: Path does not exist: {path_str}", file=sys.stderr)
            return 1

        paths = self._read_path(scope)

        # Check if already exists (case-insensitive on Windows)
        if any(p.lower() == path_str.lower() for p in paths):
            print(f"Path already in {scope} PATH: {path_str}")
            return 0

        paths.append(path_str)
        self._write_path(scope, paths)
        print(f"Added to {scope} PATH: {path_str}")
        return 0

    def remove_path(self, path: Path, scope: str) -> int:
        """Remove directory from PATH."""
        path_str = str(path.resolve())
        paths = self._read_path(scope)

        original_len = len(paths)
        paths = [p for p in paths if p.lower() != path_str.lower()]

        if len(paths) == original_len:
            print(f"Path not found in {scope} PATH: {path_str}")
            return 1

        self._write_path(scope, paths)
        print(f"Removed from {scope} PATH: {path_str}")
        return 0

    def backup(self, scope: str, output: Optional[Path] = None) -> int:
        """Backup current PATH to file or stdout."""
        paths = self._read_path(scope)
        data = {"scope": scope, "paths": paths}

        if output:
            output.write_text(json.dumps(data, indent=2))
            print(f"Backed up {scope} PATH to {output}")
        else:
            print(json.dumps(data, indent=2))
        return 0

    def restore(self, backup_file: Path, scope: str) -> int:
        """Restore PATH from backup file."""
        try:
            data = json.loads(backup_file.read_text())
        except (json.JSONDecodeError, OSError) as e:
            print(f"Error reading backup: {e}", file=sys.stderr)
            return 1

        if data.get("scope") != scope:
            print(f"Warning: Backup scope ({data.get('scope')}) differs from target ({scope})")

        paths = data.get("paths", [])
        if not isinstance(paths, list):
            print("Invalid backup format: 'paths' must be a list", file=sys.stderr)
            return 1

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

        print(f"{scope.capitalize()} PATH validation:")
        missing_count = 0
        for i, path in enumerate(paths, 1):
            exists = Path(path).exists()
            status = "[OK]" if exists else "[MISSING]"
            if not exists:
                missing_count += 1
            print(f"  {i:3d}. [{status}] {path}")

        print(f"\nSummary: {len(paths)} total, {missing_count} missing, {len(paths) - missing_count} valid")
        return 1 if missing_count > 0 else 0

    def find_duplicates(self, scope: str) -> int:
        """Find duplicate entries in PATH (case-insensitive)."""
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        # Track seen paths (normalized) and their indices
        seen: dict[str, list[int]] = {}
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

        print(f"Duplicates in {scope} PATH:")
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

        self._write_path(scope, sorted_paths)
        print(f"{scope.capitalize()} PATH sorted alphabetically")
        print(f"Entries: {len(sorted_paths)}")
        return 0

    def clear_path(self, scope: str, dry_run: bool = False, force: bool = False) -> int:
        """Remove invalid (missing) PATH entries."""
        paths = self._read_path(scope)

        if not paths:
            print(f"No entries in {scope} PATH")
            return 0

        # Find missing entries
        missing = [(i, p) for i, p in enumerate(paths) if not Path(p).exists()]

        if not missing:
            print(f"No invalid entries found in {scope} PATH")
            return 0

        print(f"Invalid entries in {scope} PATH:")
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

        # Remove missing entries (from end to preserve indices)
        new_paths = [p for p in paths if Path(p).exists()]
        self._write_path(scope, new_paths)
        print(f"Removed {len(missing)} invalid entries from {scope} PATH")
        return 0