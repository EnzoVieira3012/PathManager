# Installation Guide

## Requirements

| Requirement | Version |
|-------------|---------|
| Python | 3.8+ |
| Platform | Windows 10/11 |
| Privileges | Administrator (for system scope) |
| Optional | `rich>=13.0` (enhanced UI) |

## Methods

### From PyPI (Recommended)

```bash
# Core only - no colors, basic output
pip install pathmanager

# With Rich UI - colors, tables, banners, progress
pip install "pathmanager[ui]"
```

### From Source

```bash
git clone https://github.com/EnzoVieira3012/PathManager.git
cd PathManager

# Development install with UI
pip install -e ".[ui]"

# Or without UI
pip install -e .
```

### Windows Batch File

1. Clone or download the repository
2. Double-click `pathmanager.bat` in Windows Explorer
3. Interactive menu launches automatically

> **Note**: The batch file uses `C:\Users\enzov\AppData\Local\Programs\Python\Python312\python.exe` by default. Edit the path if your Python is elsewhere.

## Verification

```bash
# Show welcome screen with stats
pathmanager

# Test basic command
pathmanager list --scope user

# Test with JSON output
pathmanager --json list
```

Expected output (welcome screen):
```
╭──────────────────────────────────────────────────────────────────────────────╮
│                                                                              │
│  PathManager                                                                 │
│  Windows Environment Manager                                                 │
│  v1.0.0                                                                      │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  Quick Stats                                                                 │
│  PATH ENTRIES         18                                                     │
│  ENV VARIABLES        24                                                     │
├──────────────────────────────────────────────────────────────────────────────┤
│  Quick Start                                                                 │
│  pathmanager list --scope user                                               │
│  pathmanager add "C:\Python312\Scripts"                                      │
│  pathmanager doctor                                                          │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────╯
```

## Troubleshooting

### "Python not found" / "Command not recognized"

Ensure Python is in your PATH:
```bash
python --version
# or
py --version
```

If using the batch file, edit `pathmanager.bat` with your Python path:
```bat
@echo off
title PathManager - Windows Environment Manager
cmd /k "C:\YOUR\PYTHON\PATH\python.exe -m pathmanager.cli --interactive"
```

### "Access denied" / "Permission denied"

System scope requires Administrator:
- Right-click Command Prompt → "Run as Administrator"
- Or use User scope: `pathmanager list --scope user`

### Rich not available / Colors not showing

Install UI extras:
```bash
pip install "pathmanager[ui]"
```

Or check color flags:
```bash
pathmanager --color always list
pathmanager --color never list
```

### Module not found errors

```bash
# Reinstall in development mode
pip install -e ".[ui]"
```

## CI/CD Environments

For automated pipelines (GitHub Actions, Azure Pipelines, etc.):

```yaml
# GitHub Actions example
- name: Install PathManager
  run: pip install "pathmanager[ui]"

- name: Run doctor in CI
  run: pathmanager --json --color never doctor
  # JSON output to stdout, no colors, exit code 0/1
```

JSON output is always clean (stdout only, no banners/styling).