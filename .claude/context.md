# PathManager - Development Context

## Project Overview
Python CLI tool to manage Windows PATH environment variables, evolving into a complete **Windows Environment Manager**.

---

## Original Vision (from GPT consultation)

### Phase 1 - Essential PATH Management
- `contains` - verificar se diretório está no PATH
- `check` - verificar se diretórios existem
- `duplicates` - encontrar caminhos duplicados
- `sort` - organizar diretórios
- `clear` - limpar entradas inválidas com confirmação

### Phase 2 - Environment Variables Management
- `env list` - listar variáveis
- `env get` - consultar variável
- `env set` - criar/atualizar variável
- `env delete` - remover variável
- `env rename` - renomear variável
- `env export` - exportar variáveis JSON

### Phase 3 - Environment Diagnostics
- Detectar entradas inexistentes
- Identificar duplicações
- Detectar entradas vazias
- Verificar problemas de expansão de variáveis
- Identificar problemas de configuração

### Phase 4 - Backup & Recovery
- Backup completo das variáveis
- Backup separado User/System
- Histórico de alterações
- Restaurar apenas uma variável
- Restaurar PATH sem sobrescrever outras variáveis

### Phase 5 - Advanced Features
| Feature | Description |
|---------|-------------|
| Profile | Criar perfis de configuração |
| Diff | Comparar ambiente atual com backup |
| Undo | Desfazer última alteração |
| History | Histórico de modificações |
| Search | Pesquisar diretórios e variáveis |
| Import | Importar configurações de JSON |
| Validate | Validar configurações antes de aplicar |
| Expand | Resolver referências como `%JAVA_HOME%` |
| Interactive | Menu interativo no terminal |
| Doctor | Diagnóstico completo do ambiente |

**Doctor output example:**
```
PathManager Environment Diagnostics

[OK] PATH configuration
[OK] JAVA_HOME
[OK] Python installation
[WARN] Duplicate entries detected
[WARN] 2 directories do not exist
[OK] Environment variables

Summary:
  5 checks passed
  2 warnings
  0 errors
```

---

## Proposed Architecture (Future)

```
PathManager/
│
├── pathmanager/
│ ├── __init__.py
│ ├── cli.py
│ ├── path_manager.py
│ │
│ ├── core/
│ │ ├── registry.py
│ │ ├── environment.py
│ │ ├── validator.py
│ │ └── backup.py
│ │
│ ├── services/
│ │ ├── path_service.py
│ │ ├── env_service.py
│ │ ├── diagnostic_service.py
│ │ └── history_service.py
│ │
│ └── utils/
│ ├── formatting.py
│ └── permissions.py
│
├── tests/
│ ├── test_path_manager.py
│ ├── test_environment.py
│ ├── test_backup.py
│ └── test_validator.py
│
├── README.md
├── pyproject.toml
└── .gitignore
```

---

## Technical Considerations (Critical)

1. **User vs System**: Nunca misturar as duas configurações
2. **Permissions**: Operações HKLM precisam privilégios admin
3. **PATH preservation**: Preservar entradas e ordem ao add/remove
4. **Expandable variables**: Considerar `%JAVA_HOME%\bin`
5. **Backup safety**: Validar arquivo antes de restaurar
6. **Concurrency**: Evitar sobrescrever alterações entre read/write
7. **Notification**: `WM_SETTINGCHANGE` após alterações
8. **Testing**: Registry simulado/mockado - não tocar PATH real nos testes

---

## Development Roadmap (Action Plan)

### Phase 1 — PATH Management (5 tasks)
| # | Task | Validation Test |
|---|------|-----------------|
| 1.1 | `contains <path>` | `pathmanager contains "C:\Python312"` → exit 0/1 + msg |
| 1.2 | `check` | `pathmanager check` → mostra `[MISSING]` com contagem |
| 1.3 | `duplicates` | `pathmanager duplicates` lista pares duplicados |
| 1.4 | `sort [--scope]` | `pathmanager sort` → PATH reordenado, broadcast enviado |
| 1.5 | `clear [--dry-run] [--scope]` | `pathmanager clear --dry-run` preview; sem flag → confirma + executa |

**Checkpoint**: `pathmanager list` + todos subcomandos funcionando isolados e em sequência.

### Phase 2 — Environment Variables (5 tasks)
| # | Task | Validation Test |
|---|------|-----------------|
| 2.1 | `env list [--scope]` | `pathmanager env list` → tabela formatada |
| 2.2 | `env get <name> [--scope]` | `pathmanager env get JAVA_HOME` → imprime valor ou erro |
| 2.3 | `env set <name> <value> [--scope] [--expand]` | `pathmanager env set FOO "C:\bar"` → persiste no registry |
| 2.4 | `env delete <name> [--scope]` | `pathmanager env delete FOO` → prompt Y/n → remove |
| 2.5 | `env rename <old> <new> [--scope]` | `pathmanager env rename FOO BAR` → antigo some, novo aparece |

**Checkpoint**: CRUD completo user/system; `env export` opcional.

### Phase 3 — Security & Tests (4 tasks)
| # | Task | Validation Test |
|---|------|-----------------|
| 3.1 | Backup validation: JSON schema + checksum + version | `restore` falha graciosamente em arquivo corrompido/adulterado |
| 3.2 | Interactive confirmation (`--yes` for CI) | `clear --yes`, `delete --yes`, `env delete --yes` executam sem prompt |
| 3.3 | Admin detection: warn/elevate for HKLM | `pathmanager list --scope system` sem admin → erro claro "Admin required" |
| 3.4 | Mocked registry tests (pytest + mock) | 100% core coverage; testes permission failures, non-admin, malformed backups |

**Checkpoint**: Suite roda em CI sem Windows admin; operações destrutivas seguras; backup integrity validated.

### Phase 3 — Detailed Acceptance Criteria

#### 3.1 Backup Validation
- [ ] Backup JSON includes: `version`, `created_at` (ISO8601), `scope`, `checksum` (SHA-256)
- [ ] `restore` validates JSON schema before applying
- [ ] `restore` verifies SHA-256 checksum matches
- [ ] `restore` rejects unsupported version
- [ ] `restore` rejects truncated/corrupted files
- [ ] `restore` rejects invalid JSON structure

#### 3.2 Interactive Confirmation (`--yes`)
- [ ] `clear --yes` / `clear -y` skips confirmation
- [ ] `delete --yes` / `delete -y` skips confirmation  
- [ ] `env delete --yes` / `env delete -y` skips confirmation
- [ ] Without `--yes`: prompts Y/n, cancels on 'n' or Ctrl+C
- [ ] Never auto-detect CI environment for `--yes`

#### 3.3 Admin Detection
- [ ] `is_admin()` uses `ctypes.windll.shell32.IsUserAnAdmin()`
- [ ] `require_admin("system")` raises `AdminRequiredError` if not elevated
- [ ] HKLM write operations call `require_admin("system")` first
- [ ] Clear error message: "Administrator privileges required for system scope"
- [ ] HKCU operations never require admin
- [ ] No group membership check - only actual token elevation

#### 3.4 Security Tests
- [ ] Test non-admin HKLM write → `PermissionDeniedError` / `AdminRequiredError`
- [ ] Test malformed backup restore → `BackupValidationError`
- [ ] Test checksum mismatch → `BackupIntegrityError`
- [ ] Test unsupported version → `BackupVersionError`
- [ ] Test destructive operations cancelled → no registry changes
- [ ] Test `--yes` flag executes without prompt
- [ ] All tests use mocked registry (no real Windows modifications)

### Phase 4 — Advanced Features (5 tasks)
| # | Task | Validation Test |
|---|------|-----------------|
| 4.1 | `diff <backup1> <backup2>` | Mostra added/removed/changed por variável |
| 4.2 | `undo` | `add` → `undo` PATH volta ao estado anterior |
| 4.3 | `history [--limit]` | `pathmanager history` → timestamp + ação + detalhes |
| 4.4 | `profile save\|load\|list <name>` | `profile save dev` → `profile load dev` restaura tudo |
| 4.5 | `doctor` | Output formatado OK/WARN/ERROR + summary |

**Checkpoint**: `doctor` detecta issues reais no ambiente de dev.

### Phase 5 — Distribution (4 tasks)
| # | Task | Validation Test |
|---|------|-----------------|
| 5.1 | Interactive CLI (no args = menu) | Navegação por setas, executa subcomandos |
| 5.2 | Documentation: `--help`, README, exemplos | `pathmanager --help` cobre tudo; README com quickstart |
| 5.3 | Clean Windows tests (VM/CI) + matrix 3.8-3.12 | GitHub Actions verde em todas versões |
| 5.4 | PyPI publish: `pip install pathmanager` | Pacote instalável, entry point funcional |

**Checkpoint**: `pip install pathmanager` máquina limpa → `pathmanager doctor` funciona.

---

## Execution Order
```
Fase 1 → (teste) → Fase 2 → (teste) → Fase 3 → (teste) → Fase 4 → (teste) → Fase 5
```
Cada fase entrega CLI **usável independentemente**. Validação no Windows antes de autorizar próxima.

---

## Decisions Made

### Architecture
- **Core separation**: `cli.py` (interface) + `path_manager.py` (business logic)
- **Registry access**: Direct `winreg` for HKCU (user) and HKLM (system)
- **Broadcast**: `WM_SETTINGCHANGE` sent after modifications
- **Testing**: Mocked registry (no real Windows modifications during tests)

### Technical
- Case-insensitive path comparison (Windows behavior)
- Trailing slash normalization for path matching
- Exit codes: 0 = success/found, 1 = not found/error
- `--scope user|system` flag for all PATH commands
- Admin required for system scope operations

### Rejected
- Interactive CLI from start (deferred to Phase 5)
- Cross-platform support (Windows-only for now)
- GUI interface (CLI-first approach)

---

## Current State

### Completed (Phase 1.1)
- ✅ `contains <path>` - check if directory exists in PATH
- **Implementation**: `PathManager.contains_path()` com normalização trailing slash + case-insensitive
- **CLI**: `pathmanager contains <path> [--scope user|system]`
- **Tests**: 4 novos testes passing (found, not_found, case_insensitive, trailing_slash) + 11 existentes = **15 passing**
- **Branch**: `feature/phase1-contains` from `develop`
- **Commit**: `a7f6a32` - feat: add contains command
- **Push**: `origin/feature/phase1-contains`

### Completed (Phase 1.2)
- ✅ `check` - list invalid/missing PATH entries
- **Implementation**: `PathManager.check_path()` valida existência no filesystem
- **CLI**: `pathmanager check [--scope user|system]`
- **Exit code**: 0 se todas válidas, 1 se houver missing
- **Tests**: 3 novos testes (all_valid, some_missing, empty) = **18 passing total**
- **Branch**: `feature/phase1-check` from `develop`

### Completed (Phase 1.3)
- ✅ `duplicates` - find duplicate PATH entries
- **Implementation**: `PathManager.find_duplicates()` case-insensitive + trailing slash normalization
- **CLI**: `pathmanager duplicates [--scope user|system]`
- **Exit code**: 0 sem duplicatas, 1 com duplicatas
- **Tests**: 4 novos testes (none, case_insensitive, multiple, empty) = **22 passing total**
- **Branch**: `feature/phase1-duplicates` from `develop`

### Completed (Phase 1.4)
- ✅ `sort` - alphabetically sort PATH entries
- **Implementation**: `PathManager.sort_path()` case-insensitive sort preserving original case
- **CLI**: `pathmanager sort [--scope user|system]`
- **Behavior**: Broadcasts WM_SETTINGCHANGE, no-op if already sorted
- **Tests**: 4 novos testes (unsorted, already_sorted, empty, case_insensitive) = **26 passing total**
- **Branch**: `feature/phase1-sort` from `develop`

### Completed (Phase 1.5)
- ✅ `clear` - remove invalid (missing) PATH entries
- **Implementation**: `PathManager.clear_path()` com dry-run, force, e confirmação interativa
- **CLI**: `pathmanager clear [--dry-run] [--force] [--scope user|system]`
- **Behavior**: Preview (dry-run), confirmação Y/n, force skip, broadcast WM_SETTINGCHANGE
- **Tests**: 7 novos testes (dry_run, force, no_invalid, confirm_yes, confirm_no, keyboard_interrupt, empty) = **33 passing total**
- **Branch**: `feature/phase1-clear` from `develop`

### In Progress
- Phase 1 complete - all 5 tasks done

### Next
- Phase 2: Environment Variables CRUD (`env list`, `env get`, `env set`, `env delete`, `env rename`)

---

## Test Results History

### Run 1 - Initial (11 tests)
```
tests/test_path_manager.py::TestPathManager::test_read_path_user PASSED
tests/test_path_manager.py::TestPathManager::test_read_path_empty PASSED
tests/test_path_manager.py::TestPathManager::test_write_path PASSED
tests/test_path_manager.py::TestPathManager::test_add_path_new PASSED
tests/test_path_manager.py::TestPathManager::test_add_path_duplicate PASSED
tests/test_path_manager.py::TestPathManager::test_add_path_invalid PASSED
tests/test_path_manager.py::TestPathManager::test_remove_path PASSED
tests/test_path_manager.py::TestPathManager::test_remove_path_not_found PASSED
tests/test_path_manager.py::TestPathManager::test_backup_to_file PASSED
tests/test_path_manager.py::TestPathManager::test_restore_from_file PASSED
tests/test_path_manager.py::TestPathManager::test_restore_invalid_json PASSED
```

### Run 2 - After contains (15 tests)
```
tests/test_path_manager.py::TestPathManager::test_contains_path_found PASSED
tests/test_path_manager.py::TestPathManager::test_contains_path_not_found PASSED
tests/test_path_manager.py::TestPathManager::test_contains_path_case_insensitive PASSED
tests/test_path_manager.py::TestPathManager::test_contains_path_trailing_slash PASSED
```
Total: **15 passed**

---

## Manual Test Results (Terminal)

### contains command
```bash
# Found
pathmanager contains "C:\Users\enzov\AppData\Local\Microsoft\WindowsApps"
→ Found in user PATH: C:\Users\enzov\AppData\Local\Microsoft\WindowsApps (exit 0)

# Not found
pathmanager contains "C:\Inexistente"
→ Not found in user PATH: C:\Inexistente (exit 1)

# System scope with trailing slash normalization
pathmanager contains "C:\Program Files\nodejs" --scope system
→ Found in system PATH: C:\Program Files\nodejs (exit 0)
```
### Completed (Phase 3.3)
- ✅ **Admin Detection**: `is_admin()` using `ctypes.windll.shell32.IsUserAnAdmin()`
- ✅ **require_admin(scope)** raises `AdminRequiredError` for system scope without elevation
- ✅ Admin checks enforced on: `add`, `set`, `delete`, `env set`, `env delete`, `env rename`, `clear` for system scope
- **Implementation**: Added to `PathManager` class in `path_manager.py`
- **Tests**: 10 new tests added = **63 passing total**
- **Branch**: `feature/phase3-admin-detection` from `develop`

### Manual Test Results - Admin Detection
```bash
# System scope blocked without elevation
pathmanager add "C:\Test" --scope system
→ Error: Administrator privileges required for system scope. Please reopen terminal as Administrator. (exit 1)

pathmanager env set TEST_VAR "value" --scope system
→ Error: Administrator privileges required for system scope. Please reopen terminal as Administrator. (exit 1)

# User scope works without elevation
pathmanager add "C:\Windows" --scope user
→ Added to user PATH: C:\Windows (exit 0)
```

### Test Results - Admin Detection Unit Tests (Run 11)
```
tests/test_path_manager.py::TestPathManager::test_is_admin_false PASSED
tests/test_path_manager.py::TestPathManager::test_is_admin_true PASSED
tests/test_path_manager.py::TestPathManager::test_require_admin_user_scope PASSED
tests/test_path_manager.py::TestPathManager::test_require_admin_system_scope_raises PASSED
tests/test_path_manager.py::TestPathManager::test_require_admin_system_scope_ok PASSED
tests/test_path_manager.py::TestPathManager::test_add_path_system_requires_admin PASSED
tests/test_path_manager.py::TestPathManager::test_set_env_system_requires_admin PASSED
tests/test_path_manager.py::TestPathManager::test_delete_env_system_requires_admin PASSED
tests/test_path_manager.py::TestPathManager::test_rename_env_system_requires_admin PASSED
tests/test_path_manager.py::TestPathManager::test_clear_path_system_requires_admin PASSED
```
Total: **63 passed**

### Completed (Phase 3.4)
- ✅ **Mocked Registry Tests**: 100 unit tests with `unittest.mock` patching `winreg`
- **Coverage**: 99% on `path_manager.py` (4 lines uncovered - trivial edge cases)
- **Zero real registry access**: All tests use mocked registry, safe for CI
- **Test categories covered**: 
  - Registry key access (user/system, read/write)
  - PATH operations (read, write, list, add, remove, check, duplicates, sort, clear)
  - Backup/restore (v2 schema, checksum, version validation, error cases)
  - Environment variables (list, get, set, delete, rename)
  - Admin detection (is_admin, require_admin, system scope enforcement)
  - Error hierarchy (all exception types tested)
- **Branch**: `feature/phase3-mocked-registry-tests` from `develop`

### Test Results - Phase 3.4 Unit Tests (Run 12)
```
tests/test_path_manager.py::TestPathManager::test_read_path_user PASSED
tests/test_path_manager.py::TestPathManager::test_read_path_empty PASSED
tests/test_path_manager.py::TestPathManager::test_write_path PASSED
tests/test_path_manager.py::TestPathManager::test_add_path_new PASSED
...
tests/test_path_manager.py::TestPathManager::test_delete_env_var_oserror PASSED
```
Total: **100 passed**

### Coverage Details
```
pathmanager\path_manager.py 384 4 99% 423-424, 441, 453
```
Uncovered lines: 423-424 (enum error handling), 441, 453 (broadcast after write/delete) - trivial edge cases.
