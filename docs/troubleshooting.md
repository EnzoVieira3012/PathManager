# Troubleshooting

Common issues and solutions.

## Installation Issues

### `pip install pathmanager` fails

**Cause**: Python version < 3.8 or no Windows platform.

**Solution:**
```bash
python --version  # Must be 3.8+
pip install --upgrade pip
pip install pathmanager
```

### `ModuleNotFoundError: No module named 'winreg'`

**Cause**: Running on non-Windows platform.

**Solution**: PathManager is Windows-only. Use Windows or WSL2 with Windows Python.

### `ModuleNotFoundError: No module named 'rich'`

**Cause**: UI extras not installed.

**Solution:**
```bash
pip install "pathmanager[ui]"
# or
pip install rich>=13.0
```

---

## Runtime Issues

### "Access denied" / "Permission denied"

**Cause**: System scope requires Administrator.

**Solution:**
```bash
# Option 1: Run as Administrator
# Right-click Command Prompt/PowerShell → "Run as Administrator"

# Option 2: Use user scope (no admin needed)
pathmanager list --scope user
pathmanager add "C:\Tools" --scope user
```

### "Python not found" when double-clicking `pathmanager.bat`

**Cause**: Batch file has hardcoded Python path.

**Solution:** Edit `pathmanager.bat` with your Python path:
```bat
@echo off
title PathManager - Windows Environment Manager
cmd /k "C:\YOUR\PYTHON\PATH\python.exe -m pathmanager.cli --interactive"
```

Find your Python:
```bash
where python
# or
py --version
```

### Changes not visible in existing terminals

**Cause**: Environment changes broadcast via `WM_SETTINGCHANGE` but existing processes don't automatically refresh.

**Solution:** Restart terminals / command prompts / IDEs after PATH changes.

### Colors not showing / ANSI codes visible

**Cause**: Terminal doesn't support colors or `NO_COLOR` set.

**Solution:**
```bash
# Force colors
pathmanager --color always list

# Disable colors
pathmanager --color never list
# or
export NO_COLOR=1
```

### JSON output mixed with banners/styling

**Cause**: Using `--json` without proper flags.

**Solution:**
```bash
# Clean JSON (stdout only)
pathmanager --json --no-banner --color never list

# In scripts
output=$(pathmanager --json --no-banner --color never list)
echo "$output" | jq .
```

---

## PATH Issues

### "Directory already exists" but not visible

**Cause**: Case-insensitive comparison, trailing slash differences.

```bash
# These are treated as same:
pathmanager add "C:\Tools"
pathmanager add "c:\tools"
pathmanager add "C:\Tools\"
```

### Duplicate entries not detected

**Cause**: Different case or trailing slashes.

**Solution:** Use `duplicates` command:
```bash
pathmanager duplicates
pathmanager sort  # Normalizes and sorts
```

### PATH too long / truncated

**Cause**: Windows PATH limit (~2048 chars user, ~8192 system).

**Solution:**
```bash
# Check current length
pathmanager doctor

# Clear invalid entries
pathmanager clear --dry-run
pathmanager clear --force

# Remove unused entries manually
pathmanager remove "C:\Unused\Path"
```

### `%VAR%` not expanded

**Cause**: Unresolved environment variable references.

**Solution:**
```bash
# Doctor detects this
pathmanager doctor

# Check manually
pathmanager list | grep "%"
```

---

## Backup/Restore Issues

### "Checksum mismatch" on restore

**Cause**: Backup file corrupted or manually edited.

**Solution:**
```bash
# Verify backup integrity
pathmanager --json backup -o verify.json
# Check checksum manually

# Create fresh backup
pathmanager backup -o fresh_backup.json
```

### "Version mismatch" on restore

**Cause**: Backup format version incompatible.

**Solution:** PathManager v2 backups only. Re-create backup with current version.

### "Scope mismatch" on restore

**Cause**: Restoring user backup to system scope or vice versa.

**Solution:**
```bash
# Match scope
pathmanager restore backup.json --scope user  # for user backup
pathmanager restore backup.json --scope system  # for system backup
```

---

## History/Undo Issues

### "No history found"

**Cause**: First run or history file deleted.

**Solution:** History builds automatically on modifications. No action needed.

### Undo doesn't restore expected state

**Cause**: Multiple operations since last checkpoint.

**Solution:**
```bash
# Check history first
pathmanager history --limit 20

# Undo steps back one operation at a time
pathmanager undo
```

---

## Profile Issues

### "Profile not found"

**Cause**: Typo in name or profile deleted.

**Solution:**
```bash
# List available profiles
pathmanager profile list
```

### Profile load doesn't match expected

**Cause**: Profile saved from different scope.

**Solution:**
```bash
# Save/load with explicit scope
pathmanager profile save myprofile --scope user
pathmanager profile load myprofile --scope user
```

---

## Doctor Diagnostics

### False positive "MISSING" for valid directories

**Cause**: Network drives, junctions, or permissions.

**Solution:**
```bash
# Check specific path
pathmanager contains "C:\NetworkDrive"

# Use --no-validate when adding
pathmanager add "C:\NetworkDrive" --no-validate
```

### "PATH length warning" but seems fine

**Cause**: Threshold configurable (default 2048).

**Solution:**
```bash
# Custom threshold
pathmanager doctor --max-length 4096
```

---

## Getting Help

1. **Check logs**: Run with `--json` for structured output
2. **Run doctor**: `pathmanager doctor` for health checks
3. **GitHub Issues**: https://github.com/EnzoVieira3012/PathManager/issues
4. **Source code**: Read `pathmanager/` for implementation details

---

## Debug Mode

Enable verbose output by setting environment variable:

```bash
# PowerShell
$env:PATHMANAGER_DEBUG=1
pathmanager list

# CMD
set PATHMANAGER_DEBUG=1
pathmanager list
```

(Note: Debug flag not yet implemented — check source for `logging` module usage)