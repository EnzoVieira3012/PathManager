# Architecture

## Overview

PathManager currently uses a **modular monolithic architecture** with clear separation of concerns. A full **Hexagonal Architecture (Ports & Adapters)** migration is planned for v2.0.

---

## Current Structure (v1.x)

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
| `cli.py` | Entry point, argparse, command dispatch, I/O handling, interactive mode |
| `path_manager.py` | Registry read/write, PATH operations, env var CRUD, backup/restore, history, profiles, doctor |
| `ui.py` | Rich-based visual output, tables, panels, banners, prompts, color/TTY detection |

### Dependency Flow

```
User Input
    │
    ▼
cli.py (argparse, dispatch)
    │
    ▼
path_manager.py (core operations)
    │
    ├── winreg (Windows Registry)  ──► HKCU/HKLM
    ├── json (file I/O)            ──► backup files
    ├── ctypes                     ──► WM_SETTINGCHANGE broadcast
    └── ui.py (Rich formatting)    ──► Terminal output
```

---

## Planned v2.0 Hexagonal Structure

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

### Target Directory Structure (v2.0)

```
pathmanager/
├── __init__.py
├── cli.py                           # Adapter: CLI (entry point)
├── path_manager.py                  # Application Service (orchestration)
│
├── domain/                          # CORE - Zero external dependencies
│   ├── __init__.py
│   ├── models.py                    # Entities, Value Objects, Result types
│   ├── ports/                       # Interfaces (Ports)
│   │   ├── __init__.py
│   │   ├── path_repository.py
│   │   ├── env_repository.py
│   │   ├── backup_repository.py
│   │   └── notifier.py
│   └── services/                    # Domain Services (pure business logic)
│       ├── __init__.py
│       ├── path_service.py
│       ├── env_service.py
│       ├── diagnostic_service.py
│       └── history_service.py
│
├── adapters/                        # Concrete implementations
│   ├── __init__.py
│   ├── registry/                    # Windows Registry Adapter
│   │   ├── __init__.py
│   │   ├── path_registry_repository.py
│   │   ├── env_registry_repository.py
│   │   └── windows_notifier.py
│   ├── filesystem/                  # File System Adapter
│   │   ├── __init__.py
│   │   └── json_backup_repository.py
│   └── cli/                         # CLI Presentation Adapter
│       ├── __init__.py
│       ├── formatters.py
│       └── prompts.py
│
├── application/                     # Use Cases
│   ├── __init__.py
│   ├── use_cases/
│   └── dto.py
│
└── utils/                           # Shared utilities
    ├── __init__.py
    ├── permissions.py               # Admin detection
    └── validation.py                # Input validation
```

### Dependency Rule (v2.0)

```
Domain → Ports ← Adapters (Inversion of Control)
```

- **Domain** never knows about adapters
- **Adapters** implement **Ports** defined by Domain
- **Application** orchestrates Use Cases using Domain Services + Ports

---

## Data Flow Examples

### Add PATH Entry (Current v1.x)

```
User: pathmanager add "C:\Tools"
         │
         ▼
cli.py (parse args, dispatch)
         │
         ▼
path_manager.add_path(path, scope)
         │
         ├─► Validate path
         ├─► Read current PATH (winreg)
         ├─► Check duplicate (case-insensitive)
         ├─► Append if new
         ├─► Write updated PATH (winreg)
         ├─► Record history (JSON)
         └─► Notify OS (ctypes: WM_SETTINGCHANGE)
         │
         ▼
ui.py formats output → Terminal
```

### Doctor Diagnostics (Current v1.x)

```
User: pathmanager doctor
         │
         ▼
path_manager.doctor(scope)
         │
         ▼
For each of 8 checks:
  - Read PATH (winreg)
  - Analyze
  - Return result
         │
         ▼
Aggregate → Summary (OK/WARN/ERROR)
         │
         ▼
ui.py formats Rich table + panels → Terminal
```

---

## Testing Strategy (Current)

| Layer | Approach | Tools |
|-------|----------|-------|
| Core Logic (`path_manager.py`) | Unit tests, 99% coverage | `pytest`, `unittest.mock` |
| Registry Access | Mocked registry (no real Windows calls) | `unittest.mock.patch` |
| CLI | End-to-end with mocked adapters | `pytest` |

**Key rule**: No real Windows registry access in tests. All registry calls mocked.

---

## Future Evolution (v2.0)

The hexagonal structure will enable:

1. **New adapters**: Linux/macOS support via filesystem adapters
2. **New ports**: Cloud backup (S3, Azure Blob) via `BackupRepository`
3. **New notifiers**: Webhook, email via `Notifier` port
4. **GUI/TUI**: Separate presentation adapter using same application service
5. **Python API**: Direct `PathManager` class usage (already available in v1.x)