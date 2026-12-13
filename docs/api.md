# Python API Reference

PathManager can be used as a library in Python applications.

## Installation

```bash
pip install "pathmanager[ui]"  # or without [ui] for core only
```

## Quick Example

```python
from pathmanager import PathManager
from pathlib import Path

pm = PathManager()

# List user PATH
paths = pm._read_path("user")
print(f"User PATH: {paths}")

# Add directory
result, already_exists = pm.add_path(Path("C:\\MyTools"), "user")
if result == 0:
    print("Added successfully")
elif already_exists:
    print("Already in PATH")

# Run diagnostics
results = pm.doctor("both", max_length=2048)
for r in results:
    print(f"{r.check}: {r.status} - {r.message}")
```

---

## PathManager Class

### `PathManager()`

Main entry point. Initializes all adapters and services.

```python
from pathmanager import PathManager
pm = PathManager()
```

---

## PATH Operations

### `_read_path(scope: str) -> list[str]`

Read PATH entries from registry.

```python
paths = pm._read_path("user")  # or "system"
```

**Parameters:**
- `scope`: `"user"` (HKCU) or `"system"` (HKLM)

**Returns:** List of directory strings.

---

### `add_path(path: Path, scope: str, validate: bool = True) -> tuple[int, bool]`

Add directory to PATH.

```python
result, already_exists = pm.add_path(Path("C:\\Tools"), "user")
```

**Parameters:**
- `path`: `pathlib.Path` object
- `scope`: `"user"` or `"system"`
- `validate`: Check filesystem existence (default: True)

**Returns:** Tuple of `(exit_code, already_exists)`
- `exit_code`: 0 = success, 1 = error
- `already_exists`: True if path was already in PATH

---

### `remove_path(path: Path, scope: str) -> int`

Remove directory from PATH.

```python
result = pm.remove_path(Path("C:\\OldTools"), "user")
```

**Returns:** Exit code (0 = success, 1 = not found/error)

---

### `contains_path(path: Path, scope: str) -> bool`

Check if directory exists in PATH (case-insensitive).

```python
exists = pm.contains_path(Path("C:\\Windows"), "user")
```

---

### `check_path(scope: str) -> list[tuple[str, bool]]`

Validate all PATH entries against filesystem.

```python
results = pm.check_path("user")
for path, is_valid in results:
    status = "VALID" if is_valid else "MISSING"
    print(f"{path}: {status}")
```

---

### `find_duplicates(scope: str) -> list[str]`

Find case-insensitive duplicate entries.

```python
dupes = pm.find_duplicates("user")
```

---

### `sort_path(scope: str) -> int`

Sort PATH entries alphabetically.

```python
result = pm.sort_path("user")
```

---

### `clear_path(scope: str, dry_run: bool = False, force: bool = False, confirm: bool = True) -> int`

Remove invalid (missing) directories.

```python
# Preview what would be removed
result = pm.clear_path("user", dry_run=True)

# Actually remove
result = pm.clear_path("user", force=True)
```

---

## Environment Variable Operations

### `_read_env_vars(scope: str) -> dict[str, str]`

Read all environment variables.

```python
env = pm._read_env_vars("user")
print(env["PATH"])
```

---

### `get_env_var(name: str, scope: str) -> str | None`

Get single variable value.

```python
value = pm.get_env_var("MY_VAR", "user")
```

---

### `set_env_var(name: str, value: str, scope: str) -> int`

Set or update variable.

```python
result = pm.set_env_var("MY_VAR", "my_value", "user")
```

---

### `delete_env_var(name: str, scope: str, force: bool = False) -> int`

Delete variable.

```python
result = pm.delete_env_var("MY_VAR", "user", force=True)
```

---

### `rename_env_var(old_name: str, new_name: str, scope: str) -> int`

Rename variable (preserves value).

```python
result = pm.rename_env_var("OLD_NAME", "NEW_NAME", "user")
```

---

## Backup & Restore

### `backup_to_file(file_path: str, scope: str) -> str`

Create JSON backup with SHA-256 checksum.

```python
json_str = pm.backup_to_file("backup.json", "user")
```

**Returns:** JSON string written to file.

---

### `restore_from_file(file_path: str, scope: str) -> int`

Restore PATH from validated backup.

```python
result = pm.restore_from_file("backup.json", "user")
```

**Validates:** version, checksum, scope, structure.

---

### `diff_backups(file1: str, file2: str) -> dict`

Compare two backups.

```python
diff = pm.diff_backups("old.json", "new.json")
# {"added": [...], "removed": [...], "changed": [...]}
```

---

## History & Undo

### `history_list(scope: str, limit: int = 10, json_output: bool = False) -> list[dict]`

Get modification history.

```python
history = pm.history_list("user", limit=5)
for entry in history:
    print(f"{entry['timestamp']} - {entry['action']}: {entry['paths_preview']}")
```

**Returns:** List of dicts with keys: `scope`, `timestamp`, `action`, `entries`, `paths_preview`, `checksum`

---

### `undo(scope: str) -> int`

Restore last PATH state from history.

```python
result = pm.undo("user")
```

Validates checksum before restore.

---

## Profiles

### `profile_save(name: str, scope: str) -> int`

Save current PATH as named profile.

```python
result = pm.profile_save("dev", "user")
```

---

### `profile_load(name: str, scope: str) -> int`

Load profile into PATH.

```python
result = pm.profile_load("dev", "user")
```

---

### `profile_list(json_output: bool = False) -> list[dict]`

List saved profiles.

```python
profiles = pm.profile_list()
for p in profiles:
    print(f"{p['name']} ({p['scope']}) - {p['entries']} entries")
```

---

### `profile_delete(name: str) -> int`

Delete a profile.

```python
result = pm.profile_delete("dev")
```

---

## Diagnostics

### `doctor(scope: str = "both", max_length: int = 2048, verbose: bool = True) -> list[DoctorResult]`

Run health checks.

```python
results = pm.doctor("both", max_length=4096)
for r in results:
    print(f"[{r.status}] {r.check}: {r.message}")
```

**Scope options:** `"user"`, `"system"`, `"both"`

**Returns:** List of `DoctorResult` objects:
- `check`: Check name
- `status`: `"OK"`, `"WARN"`, `"ERROR"`
- `message`: Human-readable details
- `details`: Additional data (optional)

**Exit code mapping:**
- All OK → 0
- Any WARN/ERROR → 1

---

## Domain Models

### `Result`

Wrapper for operations that can fail (no exceptions for flow).

```python
from pathmanager.domain.models import Result

result = Result(success=True, data="value")
result = Result(success=False, error="reason")

if result.success:
    print(result.data)
else:
    print(result.error)
```

---

### `DoctorResult`

```python
from pathmanager.domain.models import DoctorResult

@dataclass
class DoctorResult:
    check: str
    status: str  # "OK", "WARN", "ERROR"
    message: str
    details: Any = None
```

---

### `HistoryEntry`

```python
@dataclass
class HistoryEntry:
    scope: str
    timestamp: str
    action: str
    entries: int
    paths_preview: str
    checksum: str
```

---

### `Profile`

```python
@dataclass
class Profile:
    name: str
    scope: str
    paths: list[str]
    created_at: str
    entries: int
```

---

## Error Handling

All public methods use **Result pattern** or **exit codes** — no exceptions for normal flow.

```python
# Pattern 1: Exit codes (0 = success)
result = pm.add_path(Path("C:\\Tools"), "user")
if result == 0:
    print("Success")

# Pattern 2: Result objects (domain services)
from pathmanager.domain.services.path_service import PathService
result = PathService(...).add_path(path, scope)
if result.success:
    print(result.data)
else:
    print(result.error)
```

---

## Async / Threading

PathManager is **not thread-safe**. Registry operations are synchronous and should not be called concurrently.

For async applications, run in executor:

```python
import asyncio
from pathmanager import PathManager

async def get_paths():
    loop = asyncio.get_event_loop()
    pm = PathManager()
    paths = await loop.run_in_executor(None, pm._read_path, "user")
    return paths
```

---

## Complete Example: PATH Manager Tool

```python
#!/usr/bin/env python3
"""Custom PATH management script using PathManager as library."""

from pathmanager import PathManager
from pathlib import Path
import sys

def main():
    pm = PathManager()
    
    # Ensure development tools in PATH
    dev_paths = [
        Path(r"C:\Python312\Scripts"),
        Path(r"C:\NodeJS"),
        Path(r"C:\Go\bin"),
        Path(r"C:\Rust\.cargo\bin"),
    ]
    
    print("Ensuring development tools in PATH...")
    for path in dev_paths:
        result, exists = pm.add_path(path, "user", validate=True)
        if result == 0:
            if exists:
                print(f"  ✓ Already present: {path}")
            else:
                print(f"  + Added: {path}")
        else:
            print(f"  ✗ Failed: {path}")
    
    # Run diagnostics
    print("\nRunning diagnostics...")
    results = pm.doctor("user")
    for r in results:
        icon = {"OK": "✓", "WARN": "⚠", "ERROR": "✗"}[r.status]
        print(f"  {icon} {r.check}: {r.message}")
    
    # Show final PATH
    print("\nFinal user PATH:")
    for i, p in enumerate(pm._read_path("user"), 1):
        print(f"  {i}. {p}")

if __name__ == "__main__":
    main()
```

Run with: `python manage_paths.py`