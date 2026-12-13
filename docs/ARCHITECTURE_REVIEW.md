# PathManager — Architecture & Product Strategy Review

**Date:** 2026-12-12  
**Version Analyzed:** 0.1.0 (Phase 5.3 complete)  
**Based on:** Actual codebase inspection + ANALYSIS_REFERENCE_REPOS.md critique

---

## 1. Technical Diagnostic (Validated Against Code)

### 1.1 Features That Exist & Are Complete

| Feature | Module | Tests | Status |
|---------|--------|-------|--------|
| PATH list/add/remove/contains/check/duplicates/sort/clear | path_manager.py | 62 tests | ✅ Complete |
| Backup/Restore (v2 + SHA-256 checksum) | path_manager.py | 8 tests | ✅ Complete |
| History (50 entries, JSON) | path_manager.py | 6 tests | ✅ Complete |
| Undo (pop last history) | path_manager.py | 5 tests | ✅ Complete |
| Diff (two backups) | path_manager.py | 5 tests | ✅ Complete |
| Profiles (save/load/list/delete + checksum) | path_manager.py | 0 tests* | ✅ Code complete |
| Environment Variables CRUD | path_manager.py | 14 tests | ✅ Complete |
| Doctor (8 diagnostic checks) | path_manager.py | 15 tests | ✅ Complete |
| Interactive TUI (8-menu) | cli.py | 0 tests* | ✅ Code complete |
| JSON output / --color / --no-banner | cli.py | 3 tests | ✅ Complete |
| Admin detection / require_admin | path_manager.py | 7 tests | ✅ Complete |
| Mocked registry (cross-platform tests) | path_manager.py:12-59 | All tests | ✅ Complete |

*Profiles and Interactive TUI have no dedicated tests but are exercised via CLI integration.

### 1.2 Features With Limitations

| Feature | Limitation | Risk |
|---------|------------|------|
| **Profiles** | No tests; no auto-load; global only (not project-scoped) | Medium |
| **Interactive TUI** | Blocks on `input()` - not scriptable; no keyboard nav | Low |
| **Backup** | No encryption; stores plaintext paths | Medium |
| **History** | 50-entry limit hardcoded; no rotation config | Low |
| **Doctor** | Read-only; no `--fix` auto-remediation | Medium |
| **Env Vars** | No schema/validation; no secret references | Medium |
| **Diff** | No 3-way merge; no visual diff output | Low |
| **TUI** | `pathmanager.bat` double-click issues on some systems | High (UX) |

### 1.3 Test Coverage Reality (Measured)

```
TOTAL:        54% (1473 statements, 671 missed)
path_manager: 67% (core logic well-tested)
cli.py:       27% (interactive mode, error paths untested)
ui.py:        60% (theme, color detection partial)
__init__.py:  100% (trivial)
```

**Core logic (path_manager.py) = 67% coverage** — NOT 45% as reported. The 45% threshold in CI applies only to `pathmanager.path_manager` module, which passes.

**Gaps:** CLI interactive mode (200+ lines), error handling paths, TUI flows, profile operations.

### 1.4 Security Issues Found

| Issue | Location | Severity |
|-------|----------|----------|
| `datetime.utcnow()` deprecated | path_manager.py:821 | Low |
| No backup encryption | path_manager.py:814-831 | Medium |
| `input()` in clear_path blocks automation | path_manager.py:982-989 | Medium |
| No path traversal validation on restore | path_manager.py:860 | Low |
| History stores full paths (potential PII) | path_manager.py:171-196 | Low |
| No integrity check on profile load (checksum only) | path_manager.py:336-341 | Medium |
| Shell hook execution (future) — arbitrary code risk | N/A (planned) | High |

---

## 2. Product Positioning Decision

### Option A: Specialized Windows PATH/Env Manager (RECOMMENDED)
**Scope:** Professional-grade PATH + environment variable management for Windows developers.
**Philosophy:** "Do one thing exceptionally well."

| Pros | Cons |
|------|------|
| Clear value proposition | Niche market |
| Achievable with current architecture | No cross-platform appeal |
| Differentiates from mise/direnv | Limited ecosystem |
| Enterprise Windows shops need this | |

### Option B: Environment Manager Platform (mise/direnv clone)
**Scope:** Project config, shell hooks, tool versioning, tasks, secrets.
**Philosophy:** "Unified developer environment."

| Pros | Cons |
|------|------|
| Larger TAM | Massive scope creep |
| Ecosystem lock-in | Competing with Rust/Go tools |
| Viral potential | Python performance ceiling |
| | Loses Windows-specific advantage |

### **Decision: Option A — Specialized Windows PATH/Env Manager**

**Rationale:**
1. PathManager already has unique features no competitor offers (backup/restore/diff/history/undo/doctor)
2. Windows PATH management is genuinely painful (registry, UAC, broadcast, length limits)
3. Python is adequate for registry operations; no performance bottleneck
4. "Professional Windows environment tool" is a defensible niche
5. Can add project config + shell hooks WITHOUT becoming mise

---

## 3. Feature Proposals (Validated & Deduplicated)

### 3.1 MUST HAVE (Phase 6.0 — Project Environment)

| Feature | Spec | Replaces | New Code |
|---------|------|----------|----------|
| **pathmanager.toml** | Project config file (TOML) | Global profiles | ~200 lines |
| **Shell Integration** | `pathmanager hook install` (pwsh/cmd) | Manual profile load | ~300 lines |
| **Project Authorization** | `pathmanager trust <dir>` (like `direnv allow`) | — | ~100 lines |
| **.env Support** | `pathmanager env load .env --scope user` | — | ~150 lines |
| **Temp Env** | `pathmanager env temp KEY=val` (session-only) | — | ~100 lines |

**Redundant with existing:** Profiles → becomes project-scoped profiles in toml.

### 3.2 HIGH VALUE (Phase 6.1 — Windows Advanced)

| Feature | Spec | Unique Value |
|---------|------|--------------|
| **App Paths** | Manage `HKLM\...\App Paths\<exe>` | Per-exe PATH without global pollution |
| **Known Folders** | Resolve `FOLDERID_*` tokens in paths | Correct `%LOCALAPPDATA%` expansion |
| **Doctor --fix** | Auto-remediate warnings (duplicates, missing, trailing ;) | Actionable diagnostics |
| **Environment Snapshot** | `pathmanager snapshot create/compare` | **NEW** - Full env state capture |

### 3.3 NICE TO HAVE (Phase 6.2 — Distribution)

| Feature | Effort | Priority |
|---------|--------|----------|
| Standalone EXE (PyInstaller) | Medium | High |
| Shell completions (pwsh/cmd/bash/zsh/fish) | Low | High |
| winget/Scoop manifests | Low | Medium |
| Code signing (Authenticode) | High | Medium (enterprise) |

### 3.4 DISCARD (Not in Scope)

| Feature | Reason |
|---------|--------|
| Secret management (1Password, etc.) | Out of scope; use dedicated tools |
| Plugin architecture | YAGNI; no extension points needed |
| Hexagonal refactor v2.0 | Current architecture supports roadmap |
| WSL PATH sync | Niche; complex; low demand |
| Tool versioning (mise) | Different problem domain |
| Task runner (mise) | Different problem domain |
| Cross-platform (Linux/macOS) | Windows-only is a feature |

---

## 4. Security Analysis

### 4.1 Project Config Execution Risk
**Threat:** `pathmanager.toml` with `hooks.pre_load = "rm -rf /"` or malicious commands.

**Mitigation (REQUIRED):**
```toml
# pathmanager.toml - ONLY declarative config, NO executable hooks
[profile]
name = "dev"
auto_load = true

[env]
# Static key-value only
MY_VAR = "value"
PATH_ADD = ["./venv/Scripts"]  # Expanded at load time, not executed
```

**No `pre_load`/`post_load` hooks.** Declarative only. If users need scripts, they use their shell profile.

### 4.2 Authorization Model (direnv-inspired)
```
pathmanager trust <project-dir>    # Creates ~/.pathmanager/trusted/<hash>
pathmanager untrust <project-dir>  # Removes trust
pathmanager trust list             # Shows trusted projects
```
- Trust stored per-project (hash of absolute path)
- Auto-load ONLY if trusted
- First run in untrusted dir → warning + manual `pathmanager load`

### 4.3 Secret Handling
- **No secret storage** in PathManager
- **No secret references** in v6.0
- `.env` files loaded as-is (user responsibility)
- Future: Document pattern for `op://` / `bw://` references (no code support)

### 4.4 Backup Integrity
- Current: SHA-256 checksum ✅
- Add: Optional AES-256 encryption (phase 6.1)
- Add: Backup versioning (v3 with encryption flag)

---

## 5. Architecture Assessment

### 5.1 Current Architecture Supports Roadmap

```
pathmanager/
├── cli.py                 # Entry point, argument parsing, TUI
├── path_manager.py        # ALL business logic (registry, backup, history, profiles, env, doctor)
├── ui.py                  # Rich-based presentation
└── __init__.py            # Version
```

**This modular monolith is sufficient for Phases 5.4–6.2.**

No hexagonal refactor needed because:
- Single platform (Windows)
- Single storage backend (registry + JSON files)
- No plugin system
- Clear separation: CLI → PathManager → Registry/Files
- Tests mock at `path_manager` method level (not ports)

### 5.2 Required Internal Changes (Minimal)

| Change | File | Effort |
|--------|------|--------|
| Extract `ProjectConfig` class | New `pathmanager/project.py` | Low |
| Add `ShellHook` generator | New `pathmanager/shell.py` | Medium |
| Add `Snapshot` class | New `pathmanager/snapshot.py` | Low |
| Add `AppPaths` manager | New `pathmanager/windows/app_paths.py` | Medium |
| Add `KnownFolders` resolver | New `pathmanager/windows/known_folders.py` | Low |
| Doctor `--fix` methods | Extend `path_manager.py` | Low |

**Total new code: ~1,500 lines across 6 new modules.** No existing code rewrite.

---

## 6. Revised Roadmap

### Phase 5.4 — PyPI Publish (1 week) ✅ IN PROGRESS
- [ ] Trusted Publishing (OIDC) workflow
- [ ] Release workflow (tag → build → publish)
- [ ] Version bump to 1.0.0
- [ ] GitHub Release with changelog

### Phase 6.0 — Project Environment (3 weeks)
| Week | Deliverable | Tests |
|------|-------------|-------|
| 1 | `pathmanager.toml` parser + `ProjectConfig` class | 15 unit |
| 1 | `pathmanager init` (create toml) | 5 integration |
| 2 | `pathmanager hook install` (pwsh + cmd) | 10 unit + manual |
| 2 | `pathmanager trust/untrust/list` | 8 unit |
| 3 | `pathmanager env load .env` + temp env | 10 unit |
| 3 | Auto-load on cd (when trusted) | 5 integration |

**Acceptance Criteria:**
- `pathmanager init` creates valid toml
- `pathmanager hook install` modifies `$PROFILE` / cmd autorun
- Untrusted project → warning, no auto-load
- Trusted project → auto-loads profile + .env
- `pathmanager env temp FOO=bar` sets for current session only

### Phase 6.1 — Windows Advanced (2 weeks)
| Week | Deliverable | Tests |
|------|-------------|-------|
| 1 | App Paths CRUD (`pathmanager app-path add python.exe C:\Python\python.exe`) | 10 unit |
| 1 | Known Folders resolver (expand `%FOLDERID_*%` in paths) | 8 unit |
| 2 | `pathmanager doctor --fix` (auto-remediate) | 12 unit |
| 2 | `pathmanager snapshot create/compare` | 10 unit |

**Acceptance Criteria:**
- App Paths visible in `pathmanager app-path list`
- Known folders resolve correctly in add/check
- `doctor --fix` removes duplicates, trailing ;, empty entries
- Snapshot captures: user PATH, system PATH, user env, system env, doctor results
- `snapshot compare` shows diff with same format as `diff`

### Phase 6.2 — Distribution (2 weeks)
| Week | Deliverable |
|------|-------------|
| 1 | PyInstaller spec → standalone `pathmanager.exe` |
| 1 | Shell completions (pwsh, cmd, bash, zsh, fish) |
| 2 | winget manifest PR |
| 2 | Scoop bucket PR |
| 2 | Code signing setup (deferred to 1.1.0) |

**Acceptance Criteria:**
- `pathmanager.exe` runs on clean Windows (no Python)
- `pathmanager --completion pwsh` outputs valid completion script
- winget install works
- Scoop install works

### Phase 7.0 — Architecture Evolution (Deferred)
**Only if:** Plugin requests > 3, or team grows > 2 developers.

---

## 7. Acceptance Criteria by Phase

### Phase 5.4 (PyPI)
- [ ] `pip install pathmanager` works on Windows
- [ ] `pathmanager --version` shows 1.0.0
- [ ] GitHub Release exists with artifacts
- [ ] Trusted Publishing verified (no PyPI token in repo)

### Phase 6.0 (Project Environment)
- [ ] New project: `pathmanager init` → `pathmanager.toml` created
- [ ] `pathmanager hook install` → shell reload → auto-load works
- [ ] Untrusted dir → `pathmanager` shows warning, no auto-load
- [ ] `pathmanager trust .` → subsequent `cd` → auto-loads
- [ ] `pathmanager env load .env` → vars in user scope
- [ ] `pathmanager env temp FOO=bar` → `echo $env:FOO` works in session
- [ ] All 48 new tests pass
- [ ] Coverage maintained > 60% core

### Phase 6.1 (Windows Advanced)
- [ ] `pathmanager app-path add/remove/list` functional
- [ ] Known folders (%LOCALAPPDATA%, %USERPROFILE%, etc.) expand in paths
- [ ] `pathmanager doctor --fix` removes all WARN-level issues (opt-in per check)
- [ ] `pathmanager snapshot create` → JSON file with full env state
- [ ] `pathmanager snapshot compare` → human-readable diff
- [ ] All 40 new tests pass

### Phase 6.2 (Distribution)
- [ ] `pathmanager.exe` (PyInstaller) runs on Windows without Python
- [ ] Shell completions work in pwsh/cmd/bash/zsh/fish
- [ ] winget manifest accepted
- [ ] Scoop manifest accepted

---

## 8. Summary

| Aspect | Verdict |
|--------|---------|
| **Current State** | Solid 0.1.0 with unique Windows-specific features |
| **Architecture** | Modular monolith — sufficient for roadmap |
| **Test Coverage** | 67% core (not 45%); CLI/TUI need more tests |
| **Product Direction** | Specialized Windows PATH/Env Manager (Option A) |
| **Next Phase** | 5.4 PyPI → 6.0 Project Environment → 6.1 Windows Advanced → 6.2 Distribution |
| **Security** | Declarative config only; explicit trust model; no secret storage |
| **Effort to 1.0** | ~8 weeks (5.4: 1w, 6.0: 3w, 6.1: 2w, 6.2: 2w) |

**Key Principle:** Build for Windows developers who manage complex PATH/env setups. Don't become mise/direnv. Own the Windows niche completely.