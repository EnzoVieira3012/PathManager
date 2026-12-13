<div align="center">

# PathManager

[![PyPI version](https://img.shields.io/pypi/v/pathmanager?style=flat-square&color=0078D4)](https://pypi.org/project/pathmanager/)
[![Python versions](https://img.shields.io/pypi/pyversions/pathmanager?style=flat-square&color=0078D4)](https://pypi.org/project/pathmanager/)
[![License](https://img.shields.io/github/license/EnzoVieira3012/PathManager?style=flat-square&color=0078D4)](LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/EnzoVieira3012/PathManager/test.yml?branch=main&style=flat-square&color=0078D4)](https://github.com/EnzoVieira3012/PathManager/actions)
[![Platform](https://img.shields.io/badge/platform-Windows-0078D4?style=flat-square&logo=windows)](https://www.microsoft.com/windows)
[![Code style](https://img.shields.io/badge/code%20style-black-000000?style=flat-square)](https://github.com/psf/black)

**Windows Environment Variable Manager** — Manage Windows PATH and environment variables with confidence.

**Your environment. Under control.**

A powerful command-line tool for managing Windows environment variables, validating PATH entries, and maintaining reliable configurations.

[Quick Start](#-quick-start) • [Installation](#-installation) • [Commands](#-commands-reference) • [Architecture](#-architecture) • [Development](#-development) • [Contributing](#-contributing)

</div>

---

## Preview

### Interactive Mode (Double-click `pathmanager.bat`)

Launch a menu-driven interface — no commands to memorize.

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
│  1. List PATH entries (user)     5. Run doctor diagnostics                   │
│  2. List PATH entries (system)   6. Show history                             │
│  3. Add directory to PATH        7. Manage profiles                          │
│  4. Remove directory from PATH   8. Exit                                     │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────╯
```

### Rich CLI Output

When `rich` is installed (`pip install "pathmanager[ui]"`) you get beautiful terminal output:

**`pathmanager list`**
```
┌──────┬──────────────────────────────┬────────┬────────────┐
│  #   │ Path                         │ Exists │ Scope      │
├──────┼──────────────────────────────┼────────┼────────────┤
│  1   │ C:\Windows                   │ ✓      │ System     │
│  2   │ C:\Windows\System32          │ ✓      │ System     │
│  3   │ C:\Python311                 │ ✓      │ User       │
│  4   │ C:\Tools                     │ ✓      │ User       │
│  5   │ C:\Old\Path                  │ ✗      │ User       │
└──────┴──────────────────────────────┴────────┴────────────┘
Total: 5 entries  |  Valid: 4  |  Invalid: 1  |  Duplicates: 0
```

**`pathmanager doctor`**
```
✓  PATH length: 1,247 / 8,191 chars (15%)
✗  Missing directories: 1 (C:\Old\Path)
⚠  Duplicates found: 0
✓  Empty entries: 0
✓  Trailing semicolon: No
✓  Relative paths: 0
✓  Unresolved variables: 0
✓  Long entries (>260 chars): 0

Summary: 7 OK  |  1 WARN  |  0 ERROR
```

> **Note**: Run `pathmanager doctor` to see the actual live output in your terminal.

---

## Features

| Category | Capabilities |
|----------|--------------|
| **PATH Management** | List, add, remove, check, find duplicates, sort, clear invalid |
| **Environment Variables** | Full CRUD: list, get, set, delete, rename, load from .env, temp vars |
| **Safety & Validation** | Backup/restore with SHA-256, undo, history, diff |
| **Profiles** | Named configurations: save, load, list, delete |
| **Diagnostics** | `doctor` — 8 health checks per scope |
| **Project Environments** | Project configs, trust model, shell hooks, snapshots, env snapshots |
| **Advanced Windows** | App Paths, Known Folders, doctor --fix auto-repair |
| **Distribution** | Standalone EXE, shell completions (bash/zsh/fish/PowerShell), winget/Scoop, code signing |
| **Interactive Mode** | Menu-driven TUI for non-technical users |
| **Automation** | `--json` output, `--yes` flags, exit codes |

---

## Installation

### From PyPI (recommended)

```bash
# Core only
pip install pathmanager

# With Rich UI (colors, tables, banners)
pip install "pathmanager[ui]"
```

### From Source

```bash
git clone https://github.com/EnzoVieira3012/PathManager.git
cd PathManager
pip install -e ".[ui]"
```

### Windows Batch File

Double-click `pathmanager.bat` in Explorer to launch interactive mode instantly.

---

## Requirements

- **Python** 3.8+
- **Platform** Windows (uses `winreg` for registry access)
- **Privileges** Administrator required for system-scope operations
- **Optional** `rich>=13.0` for enhanced UI

---

## Quick Start

```bash
# See welcome screen with stats
pathmanager

# List user PATH with validation status
pathmanager list

# Add a directory to user PATH
pathmanager add "C:\Python312\Scripts"

# Run full diagnostics
pathmanager doctor

# Launch interactive menu (or double-click pathmanager.bat)
pathmanager --interactive
```

---

## Commands Reference

### Global Options

| Flag | Description | Default |
|------|-------------|---------|
| `--scope [user\|system]` | Target registry scope | `user` |
| `--json` | Machine-readable JSON output (stdout) | off |
| `--color [auto\|always\|never]` | Color control | `auto` |
| `--no-banner` | Suppress startup banner | off |
| `-y, --yes` | Skip confirmation prompts | off |

> **Note**: `--scope system` requires Administrator privileges (UAC elevation).

### PATH Commands

| Command | Description | Example |
|---------|-------------|---------|
| `list [--scope]` | List PATH entries with filesystem validation | `pathmanager list --scope system` |
| `add <path> [--no-validate]` | Add directory to PATH | `pathmanager add "C:\Tools"` |
| `remove <path> [--yes]` | Remove directory from PATH | `pathmanager remove "C:\Old" --yes` |
| `contains <path> [--scope]` | Check if directory exists in PATH | `pathmanager contains "C:\Python"` |
| `check [--scope]` | Validate all entries against filesystem | `pathmanager check` |
| `duplicates [--scope]` | Find case-insensitive duplicates | `pathmanager duplicates` |
| `sort [--scope]` | Sort entries alphabetically | `pathmanager sort` |
| `clear [--dry-run] [--force]` | Remove invalid (missing) entries | `pathmanager clear --dry-run` |

### Environment Variable Commands

| Command | Description | Example |
|---------|-------------|---------|
| `env list [--scope]` | List all variables | `pathmanager env list` |
| `env get <name> [--scope]` | Get variable value | `pathmanager env get PATH` |
| `env set <name> <value> [--scope]` | Set/update variable | `pathmanager env set MY_VAR "value"` |
| `env delete <name> [--force]` | Delete variable | `pathmanager env delete MY_VAR --force` |
| `env rename <old> <new> [--scope]` | Rename variable | `pathmanager env rename OLD NEW` |

### Backup & Restore

| Command | Description | Example |
|---------|-------------|---------|
| `backup [-o file]` | Backup PATH to JSON (v2, SHA-256) | `pathmanager backup -o backup.json` |
| `restore <file> [--scope]` | Restore PATH from validated backup | `pathmanager restore backup.json` |
| `diff <file1> <file2>` | Compare two backups | `pathmanager diff a.json b.json` |

### History & Undo

| Command | Description | Example |
|--------|-------------|---------|
| `undo [--scope]` | Restore last PATH state from history | `pathmanager undo` |
| `history [--limit N] [--scope]` | Show modification history | `pathmanager history --limit 10` |

### Profiles

| Command | Description | Example |
|--------|-------------|---------|
| `profile save <name> [--scope]` | Save current PATH as profile | `pathmanager profile save dev` |
| `profile load <name> [--scope]` | Load profile into PATH | `pathmanager profile load dev` |
| `profile list` | List saved profiles | `pathmanager profile list` |
| `profile delete <name>` | Delete a profile | `pathmanager profile delete dev` |

### Diagnostics

| Command | Description | Example |
|---------|-------------|---------|
| `doctor [--scope] [--max-length N]` | Run 8 health checks per scope | `pathmanager doctor --max-length 4096` |
| `doctor --fix [--scope] [--max-length N]` | Auto-repair fixable PATH issues | `pathmanager doctor --fix` |

**Doctor Checks:**

| Check | Description | Severity |
|-------|-------------|----------|
| `path_length` | Total PATH length vs threshold | ERROR > max, WARN > 80% |
| `missing_directories` | Directories that don't exist | WARN |
| `duplicates` | Case-insensitive duplicate entries | WARN |
| `empty_entries` | Empty PATH entries | WARN |
| `trailing_semicolon` | PATH ends with semicolon | WARN |
| `relative_paths` | Non-absolute PATH entries | WARN |
| `unexpanded_variables` | Unresolved `%VAR%` references | WARN |
| `long_entries` | Individual entries > 260 chars | WARN |

**Doctor Fixes (with `--fix`):**
1. Remove empty PATH entries
2. Remove duplicate entries (case-insensitive, keeps first)
3. Remove missing directories
4. Remove trailing semicolon

**Doctor Checks:**

| Check | Description | Severity |
|-------|-------------|----------|
| `path_length` | Total PATH length vs threshold | ERROR \> max, WARN \> 80% |
| `missing_directories` | Directories that don't exist | WARN |
| `duplicates` | Case-insensitive duplicate entries | WARN |
| `empty_entries` | Empty PATH entries | WARN |
| `trailing_semicolon` | PATH ends with semicolon | WARN |
| `relative_paths` | Non-absolute PATH entries | WARN |
| `unexpanded_variables` | Unresolved `%VAR%` references | WARN |
| `long_entries` | Individual entries \> 260 chars | WARN |

### Project Environment Commands

| Command | Description | Example |
|---------|-------------|---------|
| `project init [--force]` | Create `pathmanager.toml` in current directory | `pathmanager project init` |
| `project trust [path]` | Trust project directory for auto-load | `pathmanager project trust` |
| `project untrust [path]` | Untrust project directory | `pathmanager project untrust` |
| `project list-trusted` | List all trusted projects | `pathmanager project list-trusted` |
| `project apply [config] [--scope] [--auto-trust]` | Apply project config to environment | `pathmanager project apply --auto-trust` |
| `project snapshot <file> [--scope]` | Create environment snapshot | `pathmanager project snapshot snap.json` |
| `project diff <file1> <file2>` | Compare two snapshots | `pathmanager project diff a.json b.json` |
| `project hook install` | Print shell hook installation instructions | `pathmanager project hook install` |
| `project hook generate` | Generate shell hook script | `pathmanager project hook generate` |

### Project Configuration (`pathmanager.toml`)

Create a `pathmanager.toml` in your project root to define project-specific settings:

```toml
[profile]
# Profile to auto-load (must exist in PathManager profiles)
# name = "dev"
# Scope: "user" or "system"
scope = "user"
# Auto-load when entering project directory (requires trust)
auto_load = false

[env]
# Environment variables to set when loading this project
MY_VAR = "value"
ANOTHER_VAR = "another_value"

[paths]
# Additional PATH entries to add (relative paths resolved from project root)
add = [
    "./venv/Scripts",
    "./node_modules/.bin",
]
```

**Trust Model:** For security, project auto-load requires explicit trust. Run `pathmanager project trust` in the project directory, or use `--auto-trust` with `apply`.

### Shell Hooks (Auto-load on Directory Change)

Enable automatic project environment loading when changing directories:

```bash
# Bash/Zsh - add to .bashrc or .zshrc
source <(pathmanager project hook generate)

# Or print installation instructions
pathmanager project hook install
```

The hook detects `pathmanager.toml` in the current or parent directories and auto-trusts/applies the project configuration.

### Environment Variable Commands (Extended)

| Command | Description | Example |
|---------|-------------|---------|
| `env load [file] [--scope] [--override]` | Load variables from `.env` file | `pathmanager env load .env --override` |
| `env temp <name> <value>` | Set temporary variable (current session) | `pathmanager env temp MY_VAR value` |

### Advanced Windows Features

| Command | Description | Example |
|---------|-------------|---------|
| `app-paths list [--scope]` | List App Paths (per-app PATH overrides) | `pathmanager app-paths list --scope user` |
| `app-paths add <name> <path> [--scope]` | Add App Path for an application | `pathmanager app-paths add myapp.exe "C:\Tools\myapp.exe"` |
| `app-paths delete <name> [--scope]` | Delete an App Path | `pathmanager app-paths delete myapp.exe` |
| `known-folders [--scope]` | List Windows Known Folders | `pathmanager known-folders --scope all` |

**App Paths** allow per-application PATH overrides via `HKCU\Software\Microsoft\Windows\CurrentVersion\App Paths` (user) or `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths` (system). Windows uses these when launching executables by name without full path.

**Known Folders** are Windows standard folders (Desktop, Documents, Downloads, AppData, ProgramFiles, etc.) retrieved via `SHGetKnownFolderPath` API.

### Configuration Import/Export

| Command | Description | Example |
|---------|-------------|---------|
| `config export <file> [--scope] [--format]` | Export full configuration to JSON/TOML | `pathmanager config export config.json --scope user --format json` |
| `config import <file> [--scope] [--dry-run] [--force]` | Import configuration from file | `pathmanager config import config.json --dry-run` |

**Config Export Options:**
- `--scope user|system|both` - Scope to export (default: both)
- `--format json|toml` - Output format (default: json)

**Config Import Options:**
- `--scope user|system|both` - Scope to import into (default: both)
- `--dry-run` - Show what would be imported without applying
- `--force`, `-y`, `--yes` - Skip confirmation prompt

**Exported configuration includes:**
- PATH entries (per scope)
- Environment variables (per scope)
- Profiles (per scope)
- App Paths (per scope)
- Known Folders (system-wide)

**Examples:**
```bash
# Export user scope as JSON
pathmanager config export user_config.json --scope user --format json

# Export both scopes as TOML
pathmanager config export full_config.toml --scope both --format toml

# Dry-run import to see what would change
pathmanager config import config.json --dry-run

# Import with confirmation skipped
pathmanager config import config.json --force
```

### Distribution

| Command | Description | Example |
|---------|-------------|---------|
| `completions bash` | Generate bash completion script | `pathmanager completions bash > pathmanager.bash` |
| `completions zsh` | Generate zsh completion script | `pathmanager completions zsh > _pathmanager` |
| `completions powershell` | Generate PowerShell completion script | `pathmanager completions powershell > pathmanager.ps1` |
| `completions fish` | Generate fish completion script | `pathmanager completions fish > pathmanager.fish` |

**Standalone EXE:** Build with `python build_exe.py` (requires `pyinstaller` via `pip install "pathmanager[build]"`). Produces ~32 MB single-file executable.

**Shell Completions:** Generated scripts support tab completion for all commands, subcommands, and flags.

**Package Managers:**
- **winget:** `winget install EnzoVieira3012.PathManager` (manifest in `packaging/winget/`)
- **Scoop:** `scoop install pathmanager` (manifest in `packaging/scoop/`)

**Code Signing:** SignTool wrapper in `packaging/signtool.ps1` supports timestamping and SHA-256 certificates.

---


## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success (or already present/no changes needed) |
| `1` | Error, not found, validation failed, or warnings (doctor) |

---

## Color & Output Control

### Flags

```bash
# Auto-detect (default): colors in TTY, none in CI/pipes
pathmanager --color auto list

# Force colors even in non-TTY
pathmanager --color always list

# Disable all colors
pathmanager --color never list
```

### Environment Variables

| Variable | Effect |
|----------|--------|
| `NO_COLOR` | Disable colors (standard) |
| `FORCE_COLOR` | Force enable colors |
| `TERM=dumb` | Disable colors |

### JSON Output

```bash
# Machine-readable output (stdout only, no styling)
pathmanager --json list --scope user
# {"scope":"user","paths":["C:\\Windows","C:\\Python312"]}

pathmanager --json doctor
# {"scope":"both","checks":[...],"summary":{"ok":12,"warn":4,"error":0}}
```

---

## Architecture

PathManager currently uses a **modular monolithic architecture** with clear separation of concerns. A full **Hexagonal Architecture (Ports & Adapters)** migration is planned for v2.0.

### Current Structure

```
pathmanager/
├── __init__.py          # Version, exports
├── cli.py               # CLI Adapter - argument parsing, command routing
├── path_manager.py      # Core Logic - all PATH/env operations, registry access
└── ui.py                # Presentation - Rich formatting, tables, panels, prompts
```

### Responsibilities

| Module | Responsibility |
|--------|----------------|
| `cli.py` | Entry point, argparse, command dispatch, I/O handling |
| `path_manager.py` | Registry read/write, PATH operations, env var CRUD, backup/restore, history, profiles, doctor |
| `ui.py` | Rich-based visual output, tables, panels, banners, prompts, color/TTY detection |

### Planned v2.0 Hexagonal Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                    ADAPTERS (Outer Layer)                       │
│  ┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │ cli.py       │  │ Registry Adapter │  │ Filesystem Adpt. │  │
│  │ CLI Adapter  │  │ Windows Registry │  │ JSON Backup      │  │
│  └──────┬───────┘  └────────┬─────────┘  └────────┬─────────┘  │
└─────────┼───────────────────┼────────────────────┼──────────────┘
          │                   │                    │
          ▼                   │                    │
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ path_manager.py  →  Application Service                  │   │
│  └────────────────────────────┬─────────────────────────────┘   │
└───────────────────────────────┼──────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DOMAIN LAYER (Core)                        │
│  ┌──────────────────────┐  ┌────────────────────────────────┐  │
│  │ Domain Services      │  │ Domain Ports (Interfaces)      │  │
│  │ Business Logic       │◄──►│ • PathRepository             │  │
│  │                      │      │ • EnvRepository            │  │
│  └──────────────────────┘      │ • BackupRepository         │  │
│                                │ • Notifier                 │  │
│                                └─────────────┬──────────────┘  │
└─────────────────────────────────────────────┼──────────────────┘
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    ▼                         ▼                         ▼
           ┌───────────────┐          ┌───────────────┐          ┌───────────────┐
           │ Registry      │          │ Filesystem    │          │ Notifier      │
           │ Adapter       │          │ Adapter       │          │ WM_SETTINGCHG │
           │ (implements)  │          │ (implements)  │          │ (implements)  │
           └───────────────┘          └───────────────┘          └───────────────┘
```

**Dependency Rule (v2.0):** Domain → Ports ← Adapters (inversion of control)

---

## Python API

PathManager can be used as a library:

```python
from pathmanager import PathManager
from pathlib import Path

pm = PathManager()

# List PATH entries
paths = pm._read_path("user")

# Add directory
result, already_exists = pm.add_path(Path("C:\\MyTools"), "user")

# Run diagnostics
results = pm.doctor("both", max_length=2048)

# Backup
backup_json = pm.backup_to_file("backup.json", "user")

# Restore
restored_count = pm.restore_from_file("backup.json", "user")
```

See [API Documentation](docs/api.md) for complete reference.

---

## Safety & Permissions

| Scope | Registry Key | Requires Admin |
|-------|--------------|----------------|
| **User** | `HKCU\Environment` | No |
| **System** | `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment` | Yes |

- All modifying operations broadcast `WM_SETTINGCHANGE` to notify running processes
- Backup/restore validates SHA-256 checksums before applying changes
- History/undo validates checksums before restore
- Interactive confirmation for destructive operations (unless `--yes`)

---

## Development

### Branch Strategy

```mermaid
gitGraph
    commit id:"main"
    branch develop
    checkout develop
    commit id:"develop"
    branch feature/xxx
    checkout feature/xxx
    commit id:"feature work"
    checkout develop
    merge feature/xxx
    checkout main
    merge develop
```

### Workflow

1. Create branch from `develop`: `git checkout -b feature/xxx develop`
2. Implement + tests
3. Update documentation **before commit**
4. Document manual tests in `.claude/test_logs.md`
5. Request permission: commit → push → PR to `develop`

### Running Tests

```bash
# All tests
python -m pytest tests/ -v

# With coverage
python -m pytest tests/ --cov=pathmanager --cov-report=term-missing

# Stress test (random order)
python -m pytest tests/ --random-order
```

**Current:** 163 tests passing, 75% core coverage, 58% total coverage

### CI/CD

GitHub Actions workflow (`.github/workflows/test.yml`):
- **Platform**: `windows-latest` (tests require winreg/ctypes.windll)
- **Matrix**: Python 3.8, 3.9, 3.10, 3.11, 3.12
- **Checks**: Tests + coverage (min 55%) + flake8 lint

### Coding Standards

- Type hints on all public functions
- Google-style docstrings
- Result pattern for errors (no exceptions for flow)
- Mocked registry in tests (no real Windows modifications)

---

## Project Links

- **Repository:** https://github.com/EnzoVieira3012/PathManager
- **Issues:** https://github.com/EnzoVieira3012/PathManager/issues
- **Releases:** https://github.com/EnzoVieira3012/PathManager/releases
- **Author:** [Enzo Vieira](https://github.com/EnzoVieira3012) — [LinkedIn](https://www.linkedin.com/in/enzovieira3012/) — enzovieira.trabalho@outlook.com

---

## License

MIT License — see [LICENSE](LICENSE) file.

---

## Contributing

1. Fork the repository
2. Create feature branch from `develop`
3. Implement changes with tests
4. Update documentation
5. Open PR to `develop`

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.