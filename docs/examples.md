# Examples

Real-world usage examples.

## Daily Workflow

### Morning Setup: Ensure dev tools in PATH

```bash
# Add common development paths
pathmanager add "C:\Python312\Scripts"
pathmanager add "C:\NodeJS"
pathmanager add "C:\Go\bin"
pathmanager add "C:\Rust\.cargo\bin"

# Verify
pathmanager doctor
```

### Clean Up: Remove invalid entries

```bash
# Preview what will be removed
pathmanager clear --dry-run

# Actually clean
pathmanager clear --force
```

### Organize: Sort alphabetically

```bash
pathmanager sort
```

---

## Automation Scripts

### CI/CD Pipeline: Validate PATH

```yaml
# .github/workflows/validate-path.yml
name: Validate PATH
on: [push, pull_request]
jobs:
  validate:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install PathManager
        run: pip install "pathmanager[ui]"
      - name: Run doctor
        run: pathmanager --json --color never doctor
      - name: Check for errors
        run: |
          RESULT=$(pathmanager --json --color never doctor)
          echo "$RESULT" | jq -e '.summary.error == 0'
```

### PowerShell: Bulk add from file

```powershell
# paths.txt - one path per line
Get-Content paths.txt | ForEach-Object {
    pathmanager add $_ --no-validate
}
```

### Batch: Restore from backup

```bat
@echo off
REM restore_path.bat - Restore PATH from backup
pathmanager restore "C:\Backups\path_backup_2026-01-15.json" --scope user
```

---

## Profile Management

### Development Profile

```bash
# Save current clean PATH as dev profile
pathmanager profile save dev --scope user

# Later: switch to dev profile
pathmanager profile load dev --scope user
```

### Project-Specific Profiles

```bash
# Save project-specific PATH
pathmanager profile save project-api --scope user
pathmanager profile save project-frontend --scope user

# Switch between projects
pathmanager profile load project-api
# ... work on API ...
pathmanager profile load project-frontend
# ... work on frontend ...
```

---

## Backup Strategy

### Daily Backup (Task Scheduler)

```powershell
# Save as backup_path.ps1
$date = Get-Date -Format "yyyy-MM-dd"
$backupPath = "C:\Backups\path_backup_$date.json"
pathmanager backup -o $backupPath --scope user
pathmanager backup -o $backupPath.system.json --scope system
```

Schedule with Task Scheduler: Daily at 6 AM.

### Pre-Change Backup

```bash
# Before major changes
pathmanager backup -o pre_change_backup.json

# Make changes...
pathmanager add "C:\Risky\Path"
pathmanager sort

# If issues: restore
pathmanager restore pre_change_backup.json
```

---

## Diagnostics Integration

### Health Check Script

```python
#!/usr/bin/env python3
"""Health check for monitoring systems."""
import json
import sys
from pathmanager import PathManager

pm = PathManager()
results = pm.doctor("both", max_length=2048)

errors = [r for r in results if r.status == "ERROR"]
warnings = [r for r in results if r.status == "WARN"]

output = {
    "healthy": len(errors) == 0,
    "errors": len(errors),
    "warnings": len(warnings),
    "checks": [
        {"check": r.check, "status": r.status, "message": r.message}
        for r in results
    ]
}

print(json.dumps(output, indent=2))
sys.exit(0 if output["healthy"] else 1)
```

Run in monitoring: `python health_check.py`

---

## Interactive Mode

### Non-Technical User Setup

1. Double-click `pathmanager.bat` in Explorer
2. Press `3` → Add directory
3. Type path: `C:\MyApp\bin`
4. Press `1` → User scope
5. Press `1` → Verify added
6. Press `8` → Exit

### Quick Diagnostics

1. Double-click `pathmanager.bat`
2. Press `5` → Doctor diagnostics
3. Review results
4. Press `8` → Exit

---

## Advanced: Python Library Usage

### Custom PATH Validator

```python
from pathmanager import PathManager
from pathlib import Path

def validate_path_structure(required_paths: list[Path], scope: str = "user") -> dict:
    """Validate required paths exist in PATH."""
    pm = PathManager()
    current = pm._read_path(scope)
    current_lower = [p.lower() for p in current]
    
    results = {}
    for req in required_paths:
        exists = str(req).lower() in current_lower
        valid = req.exists()
        results[str(req)] = {
            "in_path": exists,
            "directory_exists": valid,
            "status": "OK" if exists and valid else "MISSING" if not exists else "INVALID"
        }
    return results

# Usage
required = [
    Path(r"C:\Python312\Scripts"),
    Path(r"C:\NodeJS"),
    Path(r"C:\Go\bin"),
]

report = validate_path_structure(required)
for path, info in report.items():
    print(f"{info['status']}: {path}")
```

### Automated Cleanup with Logging

```python
import json
from datetime import datetime
from pathmanager import PathManager
from pathlib import Path

def cleanup_and_log(scope: str = "user", log_file: str = "path_cleanup.log"):
    pm = PathManager()
    
    # Pre-cleanup state
    before = pm._read_path(scope)
    before_count = len(before)
    
    # Dry run first
    pm.clear_path(scope, dry_run=True)
    
    # Actual cleanup
    result = pm.clear_path(scope, force=True)
    
    # Post-cleanup state
    after = pm._read_path(scope)
    after_count = len(after)
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "scope": scope,
        "before_count": before_count,
        "after_count": after_count,
        "removed": before_count - after_count,
        "exit_code": result
    }
    
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry) + "\n")
    
    return log_entry

# Run
cleanup_and_log("user")
cleanup_and_log("system")
```

---

## Migration Examples

### From Manual Registry Editing

```bash
# Old way: reg edit
# New way: PathManager
pathmanager add "C:\Old\Manual\Path"

# Verify
pathmanager contains "C:\Old\Manual\Path"
```

### From setx Commands

```bash
# Old way
setx PATH "%PATH%;C:\New\Path"

# New way (persistent, validated, with backup)
pathmanager add "C:\New\Path"

# With backup
pathmanager backup -o before_setx.json
pathmanager add "C:\New\Path"
```

---

## IDE Integration

### VS Code Task

```json
// .vscode/tasks.json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "PathManager: Doctor",
      "type": "shell",
      "command": "pathmanager",
      "args": ["doctor"],
      "group": "test",
      "presentation": {
        "reveal": "always",
        "panel": "new"
      }
    },
    {
      "label": "PathManager: Add to PATH",
      "type": "shell",
      "command": "pathmanager",
      "args": ["add", "${input:pathToAdd}"],
      "group": "build"
    }
  ],
  "inputs": [
    {
      "id": "pathToAdd",
      "type": "promptString",
      "description": "Directory to add to PATH"
    }
  ]
}
```

Run: `Ctrl+Shift+P` → Tasks: Run Task → PathManager

---

## More Examples

See test files for additional usage patterns:
- `tests/test_path_manager.py` — Core operations
- `tests/test_ui.py` — UI/color handling
- `tests/test_doctor.py` — Diagnostics
- `tests/test_profile.py` — Profiles
- `tests/test_history.py` — History/undo