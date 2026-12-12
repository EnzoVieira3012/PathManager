# Architecture

## Overview

PathManager follows **Hexagonal Architecture (Ports & Adapters)** — also known as Clean Architecture. This ensures:

- **Domain isolation**: Core business logic has zero external dependencies
- **Testability**: Adapters can be mocked; 100% unit test coverage on domain
- **Flexibility**: Swap registry/filesystem implementations without touching domain
- **Maintainability**: Clear separation of concerns

---

## Layer Diagram

```mermaid
graph TB
    subgraph CLI["CLI Adapter (cli.py)"]
        direction TB
        PARSER[Argument Parser]
        HANDLERS[Command Handlers]
        UI[UI Module]
    end

    subgraph APP["Application Service (path_manager.py)"]
        direction TB
        ORCH[Orchestration]
        PATH_OPS[Path Operations]
        ENV_OPS[Env Operations]
        BACKUP[Backup/Restore]
        HISTORY[History/Undo]
        PROFILE[Profiles]
        DOCTOR[Diagnostics]
    end

    subgraph DOMAIN["Domain Core (Zero External Deps)"]
        direction TB
        MODELS[Models/Value Objects]
        PORTS[Ports/Interfaces]
        SERVICES[Domain Services]
    end

    subgraph ADAPTERS["Adapters (Concrete Implementations)"]
        direction TB
        REG[Registry Adapter<br/>Windows winreg]
        FS[Filesystem Adapter<br/>JSON Backup]
        WINNOTIF[Windows Notifier<br/>WM_SETTINGCHANGE]
    end

    CLI --> APP
    APP --> DOMAIN
    DOMAIN --> PORTS
    PORTS -.->|implements| REG
    PORTS -.->|implements| FS
    PORTS -.->|implements| WINNOTIF
```

---

## Dependency Rule

```
┌─────────────────────────────────────────────────────────────────┐
│                      OUTER LAYERS                               │
│  CLI Adapter ──► Application ──► Domain Services ──► Ports     │
│                            │                    ▲               │
│                            ▼                    │               │
│                  Registry Adapter  ◄────────────┘               │
│                  Filesystem Adapter                               │
└─────────────────────────────────────────────────────────────────┘
```

**Key principle**: Inner layers never depend on outer layers. Adapters implement Port interfaces defined by Domain.

---

## Directory Structure

```
pathmanager/
├── __init__.py              # Version, exports
├── cli.py                   # CLI Adapter - entry point, argument parsing
├── path_manager.py          # Application Service - orchestration
│
├── domain/                  # CORE - Zero external dependencies
│   ├── __init__.py
│   ├── models.py            # Entities, Value Objects, Result types
│   ├── ports/               # Interfaces (Ports)
│   │   ├── __init__.py
│   │   ├── path_repository.py      # Path read/write
│   │   ├── env_repository.py       # Env var read/write
│   │   ├── backup_repository.py    # Backup read/write/validate
│   │   └── notifier.py             # Environment change notification
│   └── services/            # Domain Services (pure business logic)
│       ├── __init__.py
│       ├── path_service.py         # Path operations
│       ├── env_service.py          # Env var operations
│       ├── diagnostic_service.py   # Doctor checks
│       └── history_service.py      # History/undo
│
├── adapters/                # Concrete implementations
│   ├── __init__.py
│   ├── registry/            # Windows Registry Adapter
│   │   ├── __init__.py
│   │   ├── path_registry_repository.py
│   │   ├── env_registry_repository.py
│   │   └── windows_notifier.py
│   ├── filesystem/          # File System Adapter
│   │   ├── __init__.py
│   │   └── json_backup_repository.py
│   └── cli/                 # CLI Presentation Adapter
│       ├── __init__.py
│       ├── formatters.py
│       └── prompts.py
│
├── application/             # Use Cases (future)
│   ├── __init__.py
│   ├── use_cases/
│   └── dto.py
│
└── utils/                   # Shared utilities
    ├── __init__.py
    ├── permissions.py       # Admin detection
    └── validation.py        # Input validation
```

---

## Core Components

### Domain Models (`domain/models.py`)

| Type | Purpose |
|------|---------|
| `PathEntry` | Single PATH directory with validation status |
| `EnvVariable` | Name/value pair with scope |
| `BackupData` | v2 backup structure with checksum |
| `DoctorResult` | Individual health check result |
| `HistoryEntry` | Modification audit record |
| `Profile` | Named PATH configuration |
| `Result` | Success/error wrapper (no exceptions for flow) |

### Domain Ports (`domain/ports/`)

| Port | Methods | Purpose |
|------|---------|---------|
| `PathRepository` | `read(scope)`, `write(scope, paths)` | PATH persistence |
| `EnvRepository` | `list(scope)`, `get(scope, name)`, `set(...)`, `delete(...)`, `rename(...)` | Env var persistence |
| `BackupRepository` | `save(data)`, `load(file)`, `validate(data)` | Backup persistence |
| `Notifier` | `broadcast_change()` | Notify OS of changes |

### Domain Services (`domain/services/`)

| Service | Responsibility |
|---------|----------------|
| `PathService` | Add, remove, check, duplicates, sort, clear, contains |
| `EnvService` | CRUD for environment variables |
| `DiagnosticService` | 8 doctor health checks |
| `HistoryService` | Record, list, undo modifications |

---

## Application Service (`path_manager.py`)

Orchestrates use cases by coordinating Domain Services + Ports:

```python
class PathManager:
    def __init__(self):
        self.path_repo = PathRegistryRepository()
        self.env_repo = EnvRegistryRepository()
        self.backup_repo = JsonBackupRepository()
        self.notifier = WindowsNotifier()
        
        self.path_service = PathService(self.path_repo, self.notifier, self.history_service)
        self.env_service = EnvService(self.env_repo, self.notifier)
        self.diagnostic_service = DiagnosticService(self.path_repo)
        self.history_service = HistoryService(self.path_repo)
```

**Methods by category:**
- **PATH**: `list_paths`, `add_path`, `remove_path`, `contains_path`, `check_path`, `find_duplicates`, `sort_path`, `clear_path`
- **Env**: `list_env_vars`, `get_env_var`, `set_env_var`, `delete_env_var`, `rename_env_var`
- **Backup**: `backup_to_file`, `restore_from_file`, `diff_backups`
- **History**: `undo`, `history_list`
- **Profiles**: `profile_save`, `profile_load`, `profile_list`, `profile_delete`
- **Doctor**: `doctor`

---

## Adapters

### Registry Adapter (`adapters/registry/`)

| File | Purpose |
|------|---------|
| `path_registry_repository.py` | Read/write PATH from `HKCU\Environment` or `HKLM\...\Environment` |
| `env_registry_repository.py` | CRUD for env vars in registry |
| `windows_notifier.py` | `SendMessageTimeout(HWND_BROADCAST, WM_SETTINGCHANGE, ...)` |

**Key implementation details:**
- Opens keys with `KEY_READ | KEY_WRITE | KEY_WOW64_64KEY`
- Expands `%VAR%` references on read
- Normalizes paths: `rstrip("\\/")`, case-insensitive compare
- Broadcasts `WM_SETTINGCHANGE` with `SMTO_ABORTIFHUNG` timeout

### Filesystem Adapter (`adapters/filesystem/`)

| File | Purpose |
|------|---------|
| `json_backup_repository.py` | JSON v2 backup with SHA-256 checksum validation |

**Backup format v2:**
```json
{
  "version": 2,
  "scope": "user",
  "created_at": "2026-12-12T23:00:00Z",
  "paths": ["C:\\Windows", "C:\\Tools"],
  "checksum": "sha256:abc123..."
}
```

### CLI Adapter (`adapters/cli/`)

| File | Purpose |
|------|---------|
| `formatters.py` | Rich tables, panels, banners, progress |
| `prompts.py` | Interactive confirmations, menus |

---

## Data Flow Examples

### Add PATH Entry

```
User: pathmanager add "C:\Tools"
         │
         ▼
CLI Adapter (cli.py)
  - Parse args
  - Create PathManager
         │
         ▼
Application Service (path_manager.add_path)
  - Call PathService.add_path(Path, scope)
         │
         ▼
Domain Service (PathService)
  - Validate path
  - Read current PATH (via PathRepository port)
  - Check duplicate (case-insensitive)
  - Append if new
  - Write updated PATH (via PathRepository port)
  - Record history (via HistoryService)
  - Notify OS (via Notifier port)
         │
         ▼
Registry Adapter
  - Open HKCU/HKLM key
  - Write REG_EXPAND_SZ value
  - Broadcast WM_SETTINGCHANGE
         │
         ▼
Return Result → CLI formats output
```

### Doctor Diagnostics

```
User: pathmanager doctor
         │
         ▼
DiagnosticService.doctor(scope)
         │
         ▼
For each of 8 checks:
  - Read PATH (PathRepository)
  - Analyze
  - Return DoctorResult
         │
         ▼
Aggregate → Summary (OK/WARN/ERROR counts)
         │
         ▼
CLI formats Rich table + panels
```

---

## Testing Strategy

| Layer | Approach | Tools |
|-------|----------|-------|
| Domain Services | Unit tests, 100% coverage | `pytest`, `unittest.mock` |
| Adapters | Integration tests with mocked registry | `pytest`, `unittest.mock` |
| Application | Contract tests via Ports | `pytest` |
| CLI | End-to-end with mocked adapters | `pytest` |

**Key rule**: No real Windows registry access in tests. All registry calls mocked.

---

## Future Evolution

The hexagonal structure enables:

1. **New adapters**: Linux/macOS support via filesystem adapters
2. **New ports**: Cloud backup (S3, Azure Blob) via `BackupRepository`
3. **New notifiers**: Webhook, email via `Notifier` port
4. **GUI/TUI**: Separate presentation adapter using same application service
5. **Python API**: Direct `PathManager` class usage (already available)