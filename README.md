<div align="center">

# PathManager

**Windows Environment Variable Manager** — Manage Windows PATH and environment variables with confidence.

[![PyPI version](https://img.shields.io/pypi/v/pathmanager?style=flat-square&color=0078D4)](https://pypi.org/project/pathmanager/)
[![Python versions](https://img.shields.io/pypi/pyversions/pathmanager?style=flat-square&color=0078D4)](https://pypi.org/project/pathmanager/)
[![License](https://img.shields.io/github/license/EnzoVieira3012/PathManager?style=flat-square&color=0078D4)](LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/EnzoVieira3012/PathManager/test.yml?branch=main&style=flat-square&color=0078D4)](https://github.com/EnzoVieira3012/PathManager/actions)
[![Platform](https://img.shields.io/badge/platform-Windows-0078D4?style=flat-square&logo=windows)](https://www.microsoft.com/windows)
[![Code style](https://img.shields.io/badge/code%20style-black-000000?style=flat-square)](https://github.com/psf/black)

**Your environment. Under control.**

A powerful command-line tool for managing Windows environment variables, validating PATH entries, and maintaining reliable configurations.

[Quick Start](#-quick-start) • [Installation](#-installation) • [Commands](#-commands-reference) • [Architecture](#-architecture) • [Development](#-development) • [Contributing](#-contributing)

</div>

---

## Preview

### Interactive Mode (Double-click `pathmanager.bat`)

Launch a menu-driven interface — no commands to memorize.

```
┌──────────────────────────────────────────────────────────────────────────────┐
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
└──────────────────────────────────────────────────────────────────────────────┘
```

### Rich CLI Output

When `rich` is installed (`pip install "pathmanager[ui]"`):

| Command | Output |
|---------|--------|
| `pathmanager list` | ![list](https://via.placeholder.com/600x200/1e1e1e/00ff00?text=Rich+Table+with+VALID%2FMISSING+status) |
| `pathmanager doctor` | ![doctor](https://via.placeholder.com/600x300/1e1e1e/ffff00?text=Rich+Panel+with+health+checks+summary) |
| `pathmanager add` | ![add](https://via.placeholder.com/600x150/1e1e1e/00ff00?text=Success+panel+with+operation+details) |

---

## Features

| Category | Capabilities |
|----------|--------------|
| **PATH Management** | List, add, remove, check, find duplicates, sort, clear invalid |
| **Environment Variables** | Full CRUD: list, get, set, delete, rename |
| **Safety & Validation** | Backup/restore with SHA-256, undo, history, diff |
| **Profiles** | Named configurations: save, load, list, delete |
| **Diagnostics** | `doctor` — 8 health checks per scope |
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
|---------|-------------|---------|
| `undo [--scope]` | Restore last PATH state from history | `pathmanager undo` |
| `history [--limit N] [--scope]` | Show modification history | `pathmanager history --limit 10` |

### Profiles

| Command | Description | Example |
|---------|-------------|---------|
| `profile save <name> [--scope]` | Save current PATH as profile | `pathmanager profile save dev` |
| `profile load <name> [--scope]` | Load profile into PATH | `pathmanager profile load dev` |
| `profile list` | List saved profiles | `pathmanager profile list` |
| `profile delete <name>` | Delete a profile | `pathmanager profile delete dev` |

### Diagnostics

| Command | Description | Example |
|---------|-------------|---------|
| `doctor [--scope] [--max-length N]` | Run 8 health checks per scope | `pathmanager doctor --max-length 4096` |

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

PathManager follows **Hexagonal Architecture (Ports & Adapters)**:

```mermaid
graph TB
    CLI[CLI Adapter<br/>cli.py] --> APP[Application Service<br/>path_manager.py]
    APP --> DS[Domain Services<br/>Business Logic]
    APP --> PR[Domain Ports<br/>Interfaces]
    PR -.->|implements| REG[Registry Adapter<br/>Windows Registry]
    PR -.->|implements| FS[Filesystem Adapter<br/>JSON Backup]
    
    style CLI fill:#e3f2fd
    style APP fill:#fff3e0
    style DS fill:#e8eaf6
    style PR fill:#f3e5f5
    style REG fill:#e0f2f1
    style FS fill:#e0f2f1
```

**Dependency Rule:** Domain → Ports ← Adapters (inversion of control)

### Structure

```
pathmanager/
├── cli.py                 # CLI Adapter (entry point)
├── path_manager.py        # Application Service
│
├── domain/                # CORE - Zero external deps
│   ├── models.py
│   ├── ports/             # Interfaces
│   └── services/          # Business logic
│
├── adapters/              # Concrete implementations
│   ├── registry/          # Windows Registry
│   ├── filesystem/        # JSON backup
│   └── cli/               # Formatters, prompts
│
├── application/           # Use Cases
│   └── use_cases/
│
└── utils/                 # Shared utilities
```

---

## Python API

PathManager can be used as a library:

```python
from pathmanager import PathManager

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
```

**Current:** 163 tests passing, 99% core coverage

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