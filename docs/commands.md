# Commands Reference

Complete reference for all PathManager CLI commands.

## Global Options

Available for all commands:

| Flag | Short | Description | Default |
|------|-------|-------------|---------|
| `--scope` | `-s` | Target scope: `user` or `system` | `user` |
| `--json` | | Machine-readable JSON output | off |
| `--color` | | Color mode: `auto`, `always`, `never` | `auto` |
| `--no-banner` | | Suppress welcome banner | off |
| `--yes` | `-y` | Skip confirmations | off |
| `--help` | `-h` | Show help | |

> **Important**: `--scope system` requires Administrator privileges.

---

## PATH Commands

### `pathmanager list`

List PATH entries with filesystem validation.

```bash
pathmanager list [--scope user|system] [--json] [--color auto|always|never]
```

**Output (default):**
```
┌──────────────────────────────────────────────────────────────────────────────┐
│ USER PATH Entries  │  Showing 3 entries                                     │
├──────┬──────────────────────────────┬───────────────────────────────────────┤
│  #   │ Directory                    │ Status                                │
├──────┼──────────────────────────────┼───────────────────────────────────────┤
│  1   │ C:\Windows                   │ ✓ VALID                               │
│  2   │ C:\Python312\Scripts         │ ✓ VALID                               │
│  3   │ C:\NonExistent               │ ✗ MISSING                             │
└──────┴──────────────────────────────┴───────────────────────────────────────┘
TOTAL: 3  |  VALID: 2  |  INVALID: 1
```

**Output (`--json`):**
```json
{
  "scope": "user",
  "paths": [
    "C:\\Windows",
    "C:\\Python312\\Scripts",
    "C:\\NonExistent"
  ]
}
```

---

### `pathmanager add`

Add a directory to PATH.

```bash
pathmanager add <path> [--scope user|system] [--no-validate] [--yes] [--json]
```

| Option | Description |
|--------|-------------|
| `<path>` | Directory path to add (required) |
| `--no-validate` | Skip filesystem existence check |
| `--yes` | Skip confirmation if already exists |

**Examples:**
```bash
pathmanager add "C:\MyTools"
pathmanager add "C:\Tools" --scope system --yes
pathmanager add "C:\NewPath" --no-validate
```

**Output (success):**
```
╭──────────────────────────────────────────────────────────────────────────────╮
│ PATH UPDATED SUCCESSFULLY                                                    │
├──────────────────────────────────────────────────────────────────────────────┤
│ Scope:    user                                                               │
│ Path:     C:\MyTools                                                         │
│ Status:   Added to PATH                                                      │
│                                                                              │
│ Restart terminals to see changes.                                            │
╰──────────────────────────────────────────────────────────────────────────────╯
```

**Output (already exists):**
```
╭──────────────────────────────────────────────────────────────────────────────╮
│ DIRECTORY ALREADY EXISTS                                                     │
├──────────────────────────────────────────────────────────────────────────────┤
│ Path:     C:\Windows                                                         │
│ Scope:    user                                                               │
│ Status:   Already in PATH — no changes made                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

### `pathmanager remove`

Remove a directory from PATH.

```bash
pathmanager remove <path> [--scope user|system] [--yes] [--json]
```

| Option | Description |
|--------|-------------|
| `<path>` | Directory path to remove (required) |
| `--yes` | Skip interactive confirmation |

**Examples:**
```bash
pathmanager remove "C:\OldPath"
pathmanager remove "C:\OldPath" --scope system --yes
```

**Output (with confirmation):**
```
╭──────────────────────────────────────────────────────────────────────────────╮
│ CONFIRM REMOVAL                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│ Path:     C:\OldPath                                                         │
│ Scope:    user                                                               │
│                                                                              │
│ Remove this directory from PATH? [y/n] (n): y                                │
╰──────────────────────────────────────────────────────────────────────────────╯
Removed from user PATH: C:\OldPath
```

---

### `pathmanager contains`

Check if a directory exists in PATH (case-insensitive, normalized).

```bash
pathmanager contains <path> [--scope user|system] [--json]
```

**Examples:**
```bash
pathmanager contains "C:\Windows"
pathmanager contains "c:\windows"  # Case-insensitive
pathmanager contains "C:\Windows\"  # Trailing slash ignored
```

**Exit codes:**
- `0` = Found
- `1` = Not found

---

### `pathmanager check`

Validate all PATH entries against filesystem.

```bash
pathmanager check [--scope user|system] [--json]
```

**Output:**
```
Validating user PATH entries...
✓ C:\Windows
✓ C:\Python312\Scripts
✗ C:\NonExistent (MISSING)

Summary: 2 valid, 1 missing
```

---

### `pathmanager duplicates`

Find case-insensitive duplicate entries.

```bash
pathmanager duplicates [--scope user|system] [--json]
```

**Output:**
```
Duplicates found in user PATH:
  C:\Tools (also as c:\tools)
  C:\Python (also as C:\PYTHON)

Total duplicates: 2
```

---

### `pathmanager sort`

Sort PATH entries alphabetically (case-insensitive).

```bash
pathmanager sort [--scope user|system] [--json]
```

---

### `pathmanager clear`

Remove invalid (missing) directories from PATH.

```bash
pathmanager clear [--scope user|system] [--dry-run] [--force] [--yes] [--json]
```

| Option | Description |
|--------|-------------|
| `--dry-run` | Show what would be removed without changes |
| `--force` | Skip confirmation |
| `--yes` | Alias for `--force` |

**Examples:**
```bash
pathmanager clear --dry-run
pathmanager clear --force
pathmanager clear --scope system --yes
```

---

## Environment Variable Commands

### `pathmanager env list`

List all environment variables in scope.

```bash
pathmanager env list [--scope user|system] [--json]
```

---

### `pathmanager env get`

Get a variable value.

```bash
pathmanager env get <name> [--scope user|system] [--json]
```

---

### `pathmanager env set`

Set or update a variable.

```bash
pathmanager env set <name> <value> [--scope user|system] [--json]
```

---

### `pathmanager env delete`

Delete a variable.

```bash
pathmanager env delete <name> [--scope user|system] [--force] [--yes] [--json]
```

---

### `pathmanager env rename`

Rename a variable (preserves value).

```bash
pathmanager env rename <old> <new> [--scope user|system] [--json]
```

---

## Backup & Restore

### `pathmanager backup`

Backup PATH to JSON file (v2 format with SHA-256).

```bash
pathmanager backup [-o FILE] [--scope user|system] [--json]
```

**Output (`-o backup.json`):**
```json
{
  "version": 2,
  "scope": "user",
  "created_at": "2026-12-12T23:00:00Z",
  "paths": ["C:\\Windows", "C:\\Python312\\Scripts"],
  "checksum": "sha256:abc123..."
}
```

---

### `pathmanager restore`

Restore PATH from validated backup.

```bash
pathmanager restore <file> [--scope user|system] [--json]
```

Validates: version, checksum, scope, structure before applying.

---

### `pathmanager diff`

Compare two backup files.

```bash
pathmanager diff <file1> <file2> [--json]
```

**Output:**
```
Comparing backup1.json → backup2.json

ADDED:
  C:\NewTool

REMOVED:
  C:\OldTool

CHANGED:
  (none)

Summary: 1 added, 1 removed, 0 changed
```

---

## History & Undo

### `pathmanager undo`

Restore last PATH state from history.

```bash
pathmanager undo [--scope user|system] [--json]
```

Validates checksum before restore.

---

### `pathmanager history`

Show modification history.

```bash
pathmanager history [--limit N] [--scope user|system] [--json]
```

**Output:**
```
┌──────────────────────────────────────────────────────────────────────────────┐
│ USER History (last 10)                                                       │
├────────┬─────────────────────┬──────────┬─────────┬─────────────────────────┤
│ Scope  │ Timestamp           │ Action   │ Entries │ Preview                 │
├────────┼─────────────────────┼──────────┼─────────┼─────────────────────────┤
│ user   │ 2026-12-12 22:30:15 │ add      │ 1       │ C:\NewTool              │
│ user   │ 2026-12-12 22:15:00 │ remove   │ 1       │ C:\OldTool              │
│ user   │ 2026-12-12 21:00:00 │ sort     │ 5       │ C:\A, C:\B, C:\C...     │
└────────┴─────────────────────┴──────────┴─────────┴─────────────────────────┘
```

---

## Profiles

### `pathmanager profile save`

Save current PATH as named profile.

```bash
pathmanager profile save <name> [--scope user|system] [--json]
```

---

### `pathmanager profile load`

Load profile into PATH.

```bash
pathmanager profile load <name> [--scope user|system] [--json]
```

---

### `pathmanager profile list`

List saved profiles.

```bash
pathmanager profile list [--json]
```

---

### `pathmanager profile delete`

Delete a profile.

```bash
pathmanager profile delete <name> [--json]
```

---

## Diagnostics

### `pathmanager doctor`

Run comprehensive health checks.

```bash
pathmanager doctor [--scope user|system|both] [--max-length N] [--json]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--scope` | `both` | Check scope |
| `--max-length` | 2048 | PATH length warning threshold |

**Checks performed:**
1. `path_length` — Total vs threshold
2. `missing_directories` — Non-existent dirs
3. `duplicates` — Case-insensitive duplicates
4. `empty_entries` — Empty PATH segments
5. `trailing_semicolon` — Trailing `;`
6. `relative_paths` — Non-absolute entries
7. `unexpanded_variables` — `%VAR%` not expanded
8. `long_entries` — Entries > 260 chars

**Exit codes:**
- `0` = All OK
- `1` = Warnings or errors found

### `pathmanager doctor --fix`

Auto-repair fixable PATH issues.

```bash
pathmanager doctor --fix [--scope user|system|both] [--max-length N] [--json]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--scope` | `both` | Fix scope |
| `--max-length` | 2048 | PATH length warning threshold |

**Fixes applied:**
1. Remove empty PATH entries
2. Remove duplicate entries (case-insensitive, keeps first)
3. Remove missing directories
4. Remove trailing semicolon

**Output (success):**
```
✓ Fixed 3 issue(s) in user scope
✓ Fixed 1 issue(s) in system scope
Total fixed: 4
```

**Exit codes:**
- `0` = Fixes applied or no issues found
- `1` = Error (e.g., admin required for system)

---

## Advanced Windows Features

### `pathmanager app-paths list`

List App Paths (per-application PATH overrides).

```bash
pathmanager app-paths list [--scope user|system] [--json]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--scope` | `user` | Registry scope |

**Output (default):**
```
 App Paths (user scope):
  myapp.exe -> C:\Tools\myapp.exe
  another.exe -> C:\Program Files\Another\another.exe
```

---

### `pathmanager app-paths add`

Add App Path for an application.

```bash
pathmanager app-paths add <name> <path> [--scope user|system] [--yes] [--json]
```

| Argument | Description |
|----------|-------------|
| `<name>` | Application name (e.g., `myapp.exe`) |
| `<path>` | Full path to executable |
| `--scope` | `user` or `system` (default: `user`) |

**Examples:**
```bash
pathmanager app-paths add myapp.exe "C:\Tools\myapp.exe"
pathmanager app-paths add code.exe "C:\Program Files\VS Code\Code.exe" --scope system
```

**Output:**
```
✓ Added App Path: myapp.exe -> C:\Tools\myapp.exe
```

> **Note**: `--scope system` requires Administrator privileges.

---

### `pathmanager app-paths delete`

Delete an App Path.

```bash
pathmanager app-paths delete <name> [--scope user|system] [--yes] [--json]
```

| Argument | Description |
|----------|-------------|
| `<name>` | Application name to remove |
| `--scope` | `user` or `system` (default: `user`) |

**Output:**
```
✓ Deleted App Path: myapp.exe
```

---

### `pathmanager known-folders`

List Windows Known Folders (SHGetKnownFolderPath).

```bash
pathmanager known-folders [--scope user|system|all] [--json]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--scope` | `all` | Filter: `user`, `system`, or `all` |

**Output (default):**
```
 Known Folders:
  Desktop: C:\Users\user\Desktop
  Documents: C:\Users\user\Documents
  Downloads: C:\Users\user\Downloads
  AppData: C:\Users\user\AppData\Roaming
  LocalAppData: C:\Users\user\AppData\Local
  ProgramFiles: C:\Program Files
  ProgramFilesX86: C:\Program Files (x86)
  System32: C:\Windows\System32
  Windows: C:\Windows
```

**JSON Output:**
```json
{
  "known_folders": {
    "Desktop": "C:\\Users\\user\\Desktop",
    "Documents": "C:\\Users\\user\\Documents",
    ...
  }
}
```

---

## Interactive Mode

## Interactive Mode

```bash
pathmanager --interactive
pathmanager -i
```

Launches menu-driven TUI. Also available by double-clicking `pathmanager.bat`.

**Menu options:**
1. List PATH entries (user)
2. List PATH entries (system)
3. Add directory to PATH
4. Remove directory from PATH
5. Run doctor diagnostics
6. Show history
7. Manage profiles
8. Exit

---

## Shell Completions

Generate shell completion scripts for tab completion.

```bash
pathmanager completions bash|zsh|powershell|fish
```

**Examples:**
```bash
# Bash
pathmanager completions bash > ~/.local/share/bash-completion/completions/pathmanager

# Zsh
pathmanager completions zsh > ~/.zsh/completions/_pathmanager

# PowerShell
pathmanager completions powershell > pathmanager.ps1
# Then: . ./pathmanager.ps1

# Fish
pathmanager completions fish > ~/.config/fish/completions/pathmanager.fish
```

**Installation per shell:**
- **bash**: Source the script in `.bashrc` or place in `/etc/bash_completion.d/`
- **zsh**: Add to `$fpath` and run `compinit`
- **PowerShell**: Dot-source the script or add to profile
- **fish**: Place in `~/.config/fish/completions/`

---

## Standalone EXE (Distribution)

Build a standalone Windows executable (~32 MB, no Python required).

**Requirements:**
```bash
pip install "pathmanager[build]"  # Installs pyinstaller
```

**Build:**
```bash
python build_exe.py
```

**Output:** `dist/pathmanager.exe`

**Features:**
- Single-file executable (no dependencies)
- Runs on clean Windows without Python
- All CLI commands available
- Shell completions work when EXE in PATH

**Package Managers:**
```bash
# winget (Windows Package Manager)
winget install EnzoVieira3012.PathManager

# Scoop
scoop install pathmanager
```

---

## Configuration Import/Export

### `pathmanager config export`

Export full configuration (PATH, environment variables, profiles, App Paths, known folders) to JSON or TOML file.

```bash
pathmanager config export <output> [--scope user|system|both] [--format json|toml]
```

| Option | Description | Default |
|--------|-------------|---------|
| `<output>` | Output file path (.json or .toml) | required |
| `--scope` | Scope to export: `user`, `system`, or `both` | `both` |
| `--format` | Output format: `json` or `toml` | `json` |

**Examples:**
```bash
# Export user scope as JSON
pathmanager config export user_config.json --scope user --format json

# Export both scopes as TOML
pathmanager config export full_config.toml --scope both --format toml
```

**Exported data includes:**
- PATH entries (per scope)
- Environment variables (per scope)
- Profiles (per scope)
- App Paths (per scope)
- Known Folders (system-wide)

**Output (JSON):**
```json
{
  "version": "1.0",
  "scope": "both",
  "exported_at": "2026-12-13T00:52:19.735140",
  "user": {
    "path": [],
    "env_vars": {
      "TEMP": "%USERPROFILE%\\AppData\\Local\\Temp",
      "TEST_VAR": "test_value"
    },
    "app_paths": {
      "code.exe": "C:\\Users\\enzov\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"
    },
    "profiles": {
      "dev": { "scope": "user", "paths": ["C:\\Dev\\Tools"] }
    }
  },
  "known_folders": {
    "Desktop": "C:\\Users\\enzov\\Desktop",
    "Documents": "C:\\Users\\enzov\\Documents",
    ...
  }
}
```

### `pathmanager config import`

Import configuration from JSON or TOML file into the registry.

```bash
pathmanager config import <input> [--scope user|system|both] [--dry-run] [--force]
```

| Option | Description | Default |
|--------|-------------|---------|
| `<input>` | Input file path (.json or .toml) | required |
| `--scope` | Scope to import into: `user`, `system`, or `both` | `both` |
| `--dry-run` | Show what would be imported without applying | off |
| `--force`, `-y`, `--yes` | Skip confirmation prompt | off |

**Examples:**
```bash
# Dry-run import to see what would change
pathmanager config import config.json --dry-run

# Import with confirmation skipped
pathmanager config import config.json --force

# Import only user scope
pathmanager config import config.json --scope user
```

**Dry-run output:**
```
╭──────────────────────────────────────────────────────────────────────────────╮
│ Dry run - would perform:                                                     │
├──────────────────────────────────────────────────────────────────────────────┤
│ PATH (user): add 3 entries                                                   │
│ Env vars (user): add 2 variables                                             │
│ App Paths (user): add 5 entries                                              │
│ Profiles (user): add 2 profiles                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

## Code Signing

SignTool wrapper for Authenticode signing with timestamping.

```powershell
.\packaging\signtool.ps1 -Path dist\pathmanager.exe -CertThumbprint <THUMBPRINT> -TimestampUrl "http://timestamp.digicert.com"
```

**Options:**
- `-Path` - Executable to sign
- `-CertThumbprint` - SHA-1 thumbprint of code signing certificate
- `-TimestampUrl` - RFC 3161 timestamp server (default: DigiCert)
- `-HashAlgorithm` - SHA-256 (default)
- `-Description` - "PathManager" (default)
- `-DescriptionUrl` - Project URL (default: GitHub repo)

The release workflow (`.github/workflows/release.yml`) automates signing on tagged releases.