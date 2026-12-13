# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Phase 6.0 Project Environment**: Project configurations with `pathmanager.toml`, trust model, shell hooks, environment snapshots
- `project init` command - Create project configuration file with defaults
- `project trust/untrust/list-trusted` commands - Manage trusted project directories
- `project apply` command - Apply project config (env vars, PATH additions, profiles) with `--auto-trust` option
- `project snapshot/diff` commands - Create and compare full environment snapshots (PATH + env vars + doctor)
- `project hook install/generate` commands - Shell hook generation for auto-loading on directory change (bash/zsh/PowerShell/CMD)
- `env load` command - Load environment variables from `.env` files with `--override` option
- `env temp` command - Set temporary environment variables for current session
- `ProjectConfigManager` class - Manage project configs, trust files (SHA-256 hashed paths), auto-discovery in parent directories
- `EnvironmentSnapshot` class - Capture/compare full environment state (user + system scopes) with human-readable diff formatting
- Integration: `PathManager.find_project_config()`, `load_project_config()`, `apply_project_config()` for programmatic use
- 20 new tests for project config, snapshot, and env load functionality

## [1.0.0] - 2026-12-13

### Added
- `contains` command - Check if directory exists in PATH (Phase 1.1)
- `check` command - Validate PATH entries against filesystem (Phase 1.2)
- `duplicates` command - Find duplicate PATH entries case-insensitive (Phase 1.3)
- `sort` command - Sort PATH entries alphabetically (Phase 1.4)
- `clear` command - Remove invalid (missing) PATH entries with dry-run and confirmation (Phase 1.5)
- `env list` command - List all environment variables (Phase 2.1)
- `env get` command - Get environment variable value (Phase 2.2)
- `env set` command - Set/update environment variable (Phase 2.3)
- `env delete` command - Delete environment variable (Phase 2.4)
- `env rename` command - Rename environment variable (Phase 2.5)
- **Phase 4.1 `diff` command**: Compare two backup files showing added/removed/unchanged PATH entries with full validation (JSON syntax, v2 version, SHA-256 checksum)
- **Phase 4.2 `undo` command**: Undo last PATH modification using history stack (auto-saved before add/remove/sort/clear), up to 50 entries per scope, persisted in `%APPDATA%\PathManager\history\`
- **Phase 4.3 `history` command**: Show PATH modification history with timestamps, entry counts, checksums, and path previews; configurable limit (default 20, 0 for all), separate per scope
- **Phase 4.4 `profile` command**: Named PATH profiles (save, load, list, delete) with per-scope storage, SHA-256 checksum validation, cross-scope loading with warning; persisted in `%APPDATA%\PathManager\history\profiles\`
- **Phase 4.5 `doctor` command**: Comprehensive PATH diagnostics (8 checks per scope: length, missing dirs, duplicates, empty entries, trailing semicolon, relative paths, unexpanded vars, long entries); formatted OK/WARN/ERROR output with summary; `--scope` and `--max-length` options; JSON output for CI/CD integration
- **Phase 3.1 Backup validation**: JSON schema v2 with SHA-256 checksum, version field, created_at timestamp
- **Phase 3.1 Error hierarchy**: PermissionDeniedError, RegistryKeyNotFoundError, BackupValidationError, BackupIntegrityError, BackupVersionError, ConfirmationCancelledError, AdminRequiredError
- **Phase 3.2 Interactive confirmation**: `--yes` / `-y` / `--force` flags for `clear`, `delete`, `env delete` (CI automation)
- **Phase 3.3 Admin detection**: `is_admin()` using `ctypes.windll.shell32.IsUserAnAdmin()`, `require_admin(scope)` raising `AdminRequiredError` for system scope operations without elevation
- Admin checks enforced on: `add`, `set`, `delete`, `env set`, `env delete`, `env rename`, `clear` for system scope
- **Phase 3.4 Mocked registry tests**: 100 unit tests with mocked registry (unittest.mock), 99% core coverage, zero real Windows registry access
- **CLI Visual Upgrade (Rich)**: Vendorable `pathmanager/ui.py` module with Aurora theme, TTY/CI detection, styled tables, banner, progress spinners, success/warn/error messages, confirm prompts
- **Phase 5 Interactive CLI**: Welcome screen on no-args launch, formatted Rich tables for `list`, beautiful panels for `add`/`remove`/`doctor` results, interactive confirmation dialogs, double-click `pathmanager.bat` support
- **Phase 5.1 Interactive Menu Mode**: Full menu-driven TUI (`--interactive` / `-i`) with numbered options for all PATH operations; `pathmanager.bat` launches interactive mode by default for double-click Explorer support; no CLI knowledge required
- **Phase 5.2 Documentation completion**: Professional README.md with hero, badges, tables, Mermaid diagrams; `docs/` folder with installation.md, commands.md, architecture.md, api.md, troubleshooting.md, examples.md; CONTRIBUTING.md, SECURITY.md, GitHub issue/PR templates
- **Phase 5.3 CI/CD Windows matrix**: GitHub Actions workflow testing Python 3.8-3.12 on windows-latest; stress tests (10 consecutive runs, 5 coverage runs, random order) all 163 tests passing; 58% total coverage (core logic 75%, UI 60%); removed fragile Linux compatibility job
- `--color {auto,always,never}` flag with NO_COLOR/FORCE_COLOR/TERM=dumb support
- `--json` flag for machine-readable stdout output (clean separation from visual stderr)
- `--no-banner` flag to suppress startup banner
- Optional `rich` dependency via `pip install "pathmanager[ui]"`
- 32 new UI tests covering color detection, TTY, JSON output, banner suppression

### Changed
- Comprehensive README.md with full command reference and testing guide
- Added `/documentation` skill for automated doc updates
- Added AGENTS.md with development rules and hexagonal architecture

### Fixed
- Trailing slash normalization in path comparisons
- Case-insensitive path matching for Windows

### Changed
- Comprehensive README.md with full command reference and testing guide
- Added `/documentation` skill for automated doc updates
- Added AGENTS.md with development rules and hexagonal architecture

### Fixed
- Trailing slash normalization in path comparisons
- Case-insensitive path matching for Windows

## [0.1.0] - 2026-12-12

### Added
- Initial project structure
- `list` command - List PATH entries with validation status
- `add` command - Add directory to PATH with validation
- `remove` command - Remove directory from PATH
- `backup` command - Backup PATH to JSON
- `restore` command - Restore PATH from JSON backup
- Unit tests with mocked registry (11 tests)
- Basic README.md

---

## Release Process

1. Update version in `pyproject.toml` and `pathmanager/__init__.py`
2. Update CHANGELOG.md with release notes
3. Commit: `git commit -am "chore: release vX.Y.Z"`
4. Tag: `git tag vX.Y.Z`
5. Push: `git push origin main --tags`
6. GitHub Actions builds and publishes to PyPI