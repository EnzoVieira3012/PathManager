# PathManager

Python CLI tool to manage Windows PATH environment variables. Evolving into a complete **Windows Environment Manager**.

## Features

- **PATH Management**: List, add, remove, check, find duplicates, sort, clear invalid entries
- **Environment Variables**: Full CRUD for user/system variables
- **Diagnostics**: `doctor` command for comprehensive environment health checks
- **Backup/Restore**: JSON-based backup with SHA-256 validation
- **Profiles**: Named configuration profiles (save, load, list, delete)
- **History**: Modification log with timestamps and checksums
- **Diff**: Compare two backups
- **Undo**: Restore last PATH state
- **Interactive CLI**: Welcome screen, formatted tables, confirmation dialogs, Rich-based visual identity

## Quick Start (No Arguments)

Run `pathmanager` with no arguments to see the welcome screen:

```bash
pathmanager
```

Output:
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
│  Quick Start                                                                 │
│  pathmanager list --scope user                                               │
│  pathmanager add "C:\Python312\Scripts"                                      │
│  pathmanager doctor                                                          │
├──────────────────────────────────────────────────────────────────────────────┤
│  Documentation: github.com/EnzoVieira3012/PathManager                        │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Double-Click Support

Use `pathmanager.bat` to launch PathManager by double-clicking in Windows Explorer - no terminal needed! The BAT file launches **Interactive Mode** automatically, presenting a menu-driven interface where you can navigate with numbers instead of typing commands.

## Interactive Mode

Launch an interactive menu-driven interface for non-technical users:

```bash
# Explicit interactive mode
pathmanager --interactive
pathmanager -i

# Or simply double-click pathmanager.bat in Explorer
```

**Features:**
- **Welcome screen** with quick stats (PATH entries, env variables)
- **Numbered menu** - Navigate with 1-8 keys, no commands to memorize
- **Visual feedback** - Rich tables, panels, confirmation dialogs
- **Full PATH management** - List, add, remove, doctor, history, profiles
- **Returns to menu** after each action until you choose Exit

**Interactive Menu Options:**
```
1. List PATH entries (user)     - View user PATH with VALID/MISSING status
2. List PATH entries (system)   - View system PATH (requires admin)
3. Add directory to PATH        - Prompt for path and scope, add with validation
4. Remove directory from PATH   - Select from list or type path, confirm removal
5. Run doctor diagnostics       - Full health check with formatted report
6. Show history                 - Last 10 modifications per scope
7. Manage profiles              - Save/load/delete named PATH profiles
8. Exit                         - Quit interactive mode
```

**Double-click workflow:**
1. Double-click `pathmanager.bat` in Windows Explorer
2. CMD window opens with interactive menu
3. Press number key (1-8) to select action
4. Follow prompts (type paths, confirm with y/n)
5. Press Enter to return to menu
6. Press 8 to exit

## Installation

```bash
pip install pathmanager
```

Or install with Rich UI support:
```bash
pip install "pathmanager[ui]"
```

Or install from source:
```bash
git clone https://github.com/EnzoVieira3012/PathManager.git
cd PathManager
pip install -e ".[ui]"
```

## Requirements

- Python 3.8+
- Windows (uses `winreg` for registry access)
- Administrator privileges for system-scope operations
- **Optional**: `rich>=13.0` for enhanced UI (colors, tables, banners)

---

## Enhanced UI (Rich)

When `rich` is installed (`pip install "pathmanager[ui]"`), PathManager uses a beautiful Rich-based interface with:

- **Aurora theme** - Consistent color palette (cyan, green, yellow, red)
- **Styled tables** - PATH entries, environment variables with status indicators
- **Banner** - Application header on startup
- **Progress spinners** - For long-running operations
- **Smart color detection** - Respects terminal capabilities

### Color Control

| Flag | Description |
|------|-------------|
| `--color auto` | Auto-detect (default): colors in TTY, none in CI/pipes |
| `--color always` | Force colors even in non-TTY (logs, CI) |
| `--color never` | Disable all colors |

### Environment Variables

| Variable | Effect |
|----------|--------|
| `NO_COLOR` | Disable colors (standard) |
| `FORCE_COLOR` | Force enable colors |
| `TERM=dumb` | Disable colors |

### JSON Output

Use `--json` for machine-readable output (stdout only, no styling):

```bash
# JSON output for scripting
pathmanager --json list --scope user
{"scope":"user","paths":["C:\\Windows","C:\\Python312"]}

pathmanager --json check --scope user
{"scope":"user","total":2,"missing":0,"valid":2,"entries":[{"path":"C:\\Windows","exists":true},{"path":"C:\\Python312","exists":true}]}
```

### Suppress Banner

Use `--no-banner` to skip the startup banner:

```bash
pathmanager --no-banner list
```

### Visual Examples (Rich UI)

With `pip install "pathmanager[ui]"`, commands display beautiful formatted output:

**List PATH entries:**
```
┌─────────────────────────────────────────────────────────────┐
│ PathManager                                                 │
│ Windows PATH Environment Manager                            │
└─────────────────────────────────────────────────────────────┘
User PATH entries (3):
+-----+---------+------------------+
|  #  | Status  | Path             |
+-----+---------+------------------+
|   1 |   ✓ OK  | C:\Windows       |
|   2 |   ✓ OK  | C:\Python312     |
|   3 |   ✗ MISS| C:\OldPath       |
+-----+---------+------------------+
```

**Check PATH validity:**
```
User PATH validation:
+-----+---------+------------------+
|  #  | Status  | Path             |
+-----+---------+------------------+
|   1 |   ✓ OK  | C:\Windows       |
|   2 |   ✓ OK  | C:\Python312     |
|   3 |   ✗ MISS| C:\OldPath       |
+-----+---------+------------------+

Summary: 3 total, 1 missing, 2 valid
```

**Environment variables:**
```
User environment variables:
+-------------------+------------------------------------------+
| Name              | Value                                    |
+-------------------+------------------------------------------+
| Path              | C:\Windows;C:\Python312                  |
| TEMP              | %USERPROFILE%\AppData\Local\Temp         |
| MY_VAR            | custom_value                             |
+-------------------+------------------------------------------+

Total: 3 variables
```

**Success/Warning/Error messages:**
```
✓ Added to user PATH: C:\NewPath
⚠ Path already in user PATH: C:\Windows
✗ Error: Administrator privileges required
ℹ Backed up user PATH to backup.json
```

---

## Commands Reference

### Global Options

All PATH commands support:
```bash
--scope [user|system]   # Target scope (default: user)
```

> **Note**: `--scope system` requires Administrator privileges (UAC elevation).

---

### `pathmanager list`

List all PATH entries with filesystem validation status.

```bash
# List user PATH (default)
pathmanager list

# List system PATH (requires admin)
pathmanager list --scope system
```

**Output (Rich formatted table):**
```
┌──────────────────────── USER PATH Entries  •  Showing 3 entries ────────────────────────┐
│ # │ Directory              │ Status  │
├───┼────────────────────────┼─────────┤
│ 1 │ C:\Windows\System32    │ VALID   │
│ 2 │ C:\Python312           │ VALID   │
│ 3 │ C:\OldPath\NotExists   │ MISSING │
└─────────────────────────────────────────────────────────────────────────────────────────┘
TOTAL: 3  |  INVALID: 1
```

**Exit codes:**
- `0` - Success

---

### `pathmanager add`

Add a directory to PATH.

```bash
# Add to user PATH (validates path exists by default)
pathmanager add "C:\MyTools"

# Add without filesystem validation
pathmanager add "C:\FuturePath" --no-validate

# Add to system PATH (requires admin)
pathmanager add "C:\SystemTools" --scope system
```

**Options:**
- `--validate` (default) - Check path exists before adding
- `--no-validate` - Skip validation (for paths not yet created)

**Behavior:**
- Case-insensitive duplicate detection (won't add if already present)
- Trailing slash normalization (`C:\Path\` == `C:\Path`)
- Broadcasts `WM_SETTINGCHANGE` to notify running processes

**Output (success):**
```
┌─────────────────────────── PATH UPDATED SUCCESSFULLY ───────────────────────────┐
│                                                                                 │
│  Operation completed                                                            │
│                                                                                 │
│  C:\MyTools                                                                     │
│                                                                                 │
│  Directory successfully added to PATH.                                          │
│                                                                                 │
│  You may need to restart existing terminals.                                    │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

**Output (already exists):**
```
┌───────────────────────── DIRECTORY ALREADY EXISTS ────────────────────────────┐
│                                                                                 │
│  Directory already exists                                                       │
│                                                                                 │
│  C:\MyTools                                                                     │
│                                                                                 │
│  already registered in PATH.                                                    │
│                                                                                 │
│  No changes made                                                                │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

**Exit codes:**
- `0` - Added or already present
- `1` - Path doesn't exist (with `--validate`) or error

---

### `pathmanager remove`

Remove a directory from PATH.

```bash
# Remove from user PATH
pathmanager remove "C:\MyTools"

# Remove from system PATH (requires admin)
pathmanager remove "C:\SystemTools" --scope system

# Skip confirmation (for scripts)
pathmanager remove "C:\MyTools" --yes
```

**Behavior:**
- Case-insensitive matching
- Trailing slash normalization
- Interactive confirmation (unless `--yes` flag)

**Output (confirmation):**
```
┌──────────────────────────── CONFIRM REMOVAL ───────────────────────────────────┐
│                                                                                 │
│  Are you sure you want to remove this directory from PATH?                      │
│                                                                                 │
│  C:\MyTools                                                                     │
│                                                                                 │
│  Scope: USER                                                                    │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
Remove? [y/n] (n):
```

**Exit codes:**
- `0` - Removed successfully
- `1` - Path not found in PATH

---

### `pathmanager contains`

Check if a directory exists in PATH.

```bash
# Check user PATH
pathmanager contains "C:\Python312"

# Check system PATH
pathmanager contains "C:\Program Files\nodejs" --scope system
```

**Output (found):**
```
Found in user PATH: C:\Python312
```
**Output (not found):**
```
Not found in user PATH: C:\NonExistent
```

**Exit codes:**
- `0` - Found in PATH
- `1` - Not found in PATH

---

### `pathmanager check`

Validate all PATH entries against filesystem existence.

```bash
# Check user PATH
pathmanager check

# Check system PATH
pathmanager check --scope system
```

**Output:**
```
User PATH validation:
    1. [[OK]] C:\Windows\System32
    2. [[OK]] C:\Python312
    3. [[MISSING]] C:\OldPath\NotExists

Summary: 3 total, 1 missing, 4 valid
```

**Exit codes:**
- `0` - All entries valid (exist on filesystem)
- `1` - One or more entries missing

**Note:** Entries with unexpanded environment variables (e.g., `%SystemRoot%`) will show as `[[MISSING]]` because `Path.exists()` doesn't expand them. This is a known limitation.

---

### `pathmanager duplicates`

Find duplicate PATH entries (case-insensitive).

```bash
# Check user PATH
pathmanager duplicates

# Check system PATH
pathmanager duplicates --scope system
```

**Output (no duplicates):**
```
No duplicates found in user PATH
```

**Output (with duplicates):**
```
Duplicates in user PATH:
  Path: C:\Python312
    Entry 1: C:\Python312
    Entry 2: C:\Python312\

  Path: C:\Tools
    Entry 1: C:\Tools
    Entry 2: c:\tools

Total: 2 duplicate paths, 2 extra entries
```

**Exit codes:**
- `0` - No duplicates found
- `1` - Duplicates found

---

### `pathmanager sort`

Sort PATH entries alphabetically (case-insensitive).

```bash
# Sort user PATH
pathmanager sort

# Sort system PATH (requires admin)
pathmanager sort --scope system
```

**Output (unsorted):**
```
User PATH sorted alphabetically
Entries: 9
```

**Output (already sorted):**
```
User PATH is already sorted
```

**Behavior:**
- Case-insensitive sort (preserves original case)
- Broadcasts `WM_SETTINGCHANGE` to notify running processes
- No-op if already sorted

**Exit codes:**
- `0` - Success (sorted or already sorted)
- `1` - Error

---

### `pathmanager clear`

Remove invalid (missing) PATH entries.

```bash
# Dry run - show what would be removed
pathmanager clear --dry-run

# Remove invalid entries with confirmation
pathmanager clear

# Remove without confirmation (CI automation)
pathmanager clear --force
pathmanager clear -y
pathmanager clear --yes

# Target system PATH (requires admin)
pathmanager clear --scope system --force
```

**Options:**
- `--dry-run` - Show invalid entries without removing them
- `--force`, `-y`, `--yes` - Skip confirmation prompt (CI automation)
- `--scope [user|system]` - Target scope (default: user)

**Output (dry run):**
```
Invalid entries in user PATH:
  1. [2] C:\OldPath\NotExists
  2. [5] C:\Another\MissingPath

[DRY RUN] Would remove 2 invalid entries
```

**Output (with confirmation):**
```
Invalid entries in user PATH:
  1. [2] C:\OldPath\NotExists
  2. [5] C:\Another\MissingPath

Remove 2 invalid entries? [y/N]: y
Removed 2 invalid entries from user PATH
```

**Behavior:**
- Validates each entry against filesystem
- Case-insensitive, trailing-slash normalized comparison
- Dry-run mode for safe preview
- Interactive confirmation (unless `--force`)
- Broadcasts `WM_SETTINGCHANGE` after removal

**Exit codes:**
- `0` - Success (removed or nothing to remove)
- `1` - Cancelled or error

---

## Environment Variable Commands

### `pathmanager env list`

List all environment variables (name=value) for a scope.

```bash
# List user environment variables (default)
pathmanager env list

# List system environment variables (requires admin)
pathmanager env list --scope system
```

**Output:**
```
User environment variables:
  IntelliJ IDEA=C:\Program Files\JetBrains\IntelliJ IDEA 2026.2.4\bin
  NOTION_TOKEN=***REDACTED***
  OneDrive=C:\Users\enzov\OneDrive
  Path=C:\Users\enzov\AppData\Local\Microsoft\WindowsApps;C:\Users\enzov\AppData\Loc...
  TEMP=%USERPROFILE%\AppData\Local\Temp
  TMP=%USERPROFILE%\AppData\Local\Temp

Total: 6 variables
```

**Options:**
- `--scope [user|system]` - Target scope (default: user)

**Exit codes:**
- `0` - Success
- `1` - Error

---

### `pathmanager env get`

Get a specific environment variable value.

```bash
# Get user environment variable
pathmanager env get PATH

# Get system environment variable (case-insensitive)
pathmanager env get path --scope system
```

**Output (found):**
```
Path=C:\Users\enzov\AppData\Local\Microsoft\WindowsApps;C:\Users\enzov\AppData\Local\Programs;C:\Users\enzov\AppData\Local\Programs\Microsoft VS Code\bin;C:\Users\enzov\AppData\Local\Programs\Ollama
```

**Output (not found):**
```
Environment variable not found: NONEXISTENT
```

**Behavior:**
- Case-insensitive lookup
- Returns exact registry key casing

**Exit codes:**
- `0` - Found
- `1` - Not found

---

### `pathmanager env set`

Set or update an environment variable.

```bash
# Set new user variable
pathmanager env set MY_VAR "C:\MyPath"

# Update existing variable (case-insensitive)
pathmanager env set my_var "C:\NewPath"

# Set system variable (requires admin)
pathmanager env set SYSTEM_VAR "value" --scope system
```

**Behavior:**
- Creates new or updates existing (case-insensitive match)
- Uses `REG_EXPAND_SZ` type (supports `%VAR%` expansion)
- Broadcasts `WM_SETTINGCHANGE` after modification

**Exit codes:**
- `0` - Success
- `1` - Error

---

### `pathmanager env delete`

Delete an environment variable.

```bash
# Delete with confirmation
pathmanager env delete MY_VAR

# Delete without confirmation (CI automation)
pathmanager env delete MY_VAR --force
pathmanager env delete MY_VAR -y
pathmanager env delete MY_VAR --yes

# Delete system variable (requires admin)
pathmanager env delete SYSTEM_VAR --scope system --force
```

**Options:**
- `--force`, `-y`, `--yes` - Skip confirmation prompt (CI automation)
- `--scope [user|system]` - Target scope (default: user)

**Output (with confirmation):**
```
Delete user environment variable 'MY_VAR'? [y/N]: y
Deleted user environment variable: MY_VAR
```

**Exit codes:**
- `0` - Deleted or cancelled
- `1` - Not found or error

---

### `pathmanager env rename`

Rename an environment variable (preserves value).

```bash
# Rename user variable
pathmanager env rename OLD_NAME NEW_NAME

# Rename system variable (requires admin)
pathmanager env rename OLD_NAME NEW_NAME --scope system
```

**Behavior:**
- Case-insensitive source lookup
- Fails if target name already exists (case-insensitive)
- Preserves original value
- Broadcasts `WM_SETTINGCHANGE`

**Exit codes:**
- `0` - Success
- `1` - Source not found, target exists, or error

---

### `pathmanager backup`

Backup current PATH to JSON file (v2 format with SHA-256 checksum).

```bash
# Backup user PATH to stdout
pathmanager backup

# Backup to file
pathmanager backup -o path_backup.json

# Backup system PATH
pathmanager backup --scope system -o system_path_backup.json
```

**Output (stdout):**
```json
{
  "version": 2,
  "scope": "user",
  "paths": [
    "C:\\Windows\\System32",
    "C:\\Python312"
  ],
  "created_at": "2026-12-12T12:00:00Z",
  "checksum": "sha256:abc123..."
}
```

**Backup Format v2:**
- `version` - Backup format version (current: 2)
- `scope` - "user" or "system"
- `paths` - Array of PATH entries
- `created_at` - ISO8601 UTC timestamp
- `checksum` - SHA-256 hash of content (integrity verification)

**Exit codes:**
- `0` - Success
- `1` - Error writing file

---

### `pathmanager restore`

Restore PATH from backup file with full validation.

```bash
# Restore user PATH
pathmanager restore path_backup.json

# Restore system PATH (requires admin)
pathmanager restore system_backup.json --scope system
```

**Output:**
```
Restored 5 entries to user PATH
```

**Validation performed:**
- JSON schema (required fields: version, scope, paths, created_at, checksum)
- Version compatibility (only v2 supported)
- SHA-256 checksum integrity check
- Scope mismatch warning (backup scope vs target scope)

**Exit codes:**
- `0` - Success
- `1` - Invalid backup file, checksum mismatch, unsupported version, scope mismatch, or error

**Safety:** Validates JSON schema, version, and checksum before restore. Warns if backup scope differs from target. Rejects corrupted/tampered backups.

---

### `pathmanager diff`

Compare two backup files and show differences (added, removed, unchanged paths).

```bash
# Compare two backup files
pathmanager diff backup1.json backup2.json

# Compare with JSON output
pathmanager --json diff backup1.json backup2.json
```

**Output (differences found):**
```
Comparing backups:
  Backup 1: backup1.json (scope: user, 5 entries)
  Backup 2: backup2.json (scope: user, 7 entries)

Added (2):
  + C:\NewTool\bin
  + C:\Another\Path

Removed (1):
  - C:\OldPath

Unchanged (4):
    C:\Windows\System32
    C:\Program Files\Git\bin
    C:\Users\user\AppData\Local\Microsoft\WindowsApps
    C:\Users\user\.cargo\bin

Summary: 2 added, 1 removed, 4 unchanged
```

**Output (identical backups):**
```
Comparing backups:
  Backup 1: backup1.json (scope: user, 5 entries)
  Backup 2: backup2.json (scope: user, 5 entries)

Unchanged (5):
    C:\Windows\System32
    C:\Program Files\Git\bin
    C:\Users\user\AppData\Local\Microsoft\WindowsApps
    C:\Users\user\.cargo\bin
    C:\Tools

Summary: 0 added, 0 removed, 5 unchanged
```

**Validation performed:**
- JSON syntax validation
- Backup format version (must be v2)
- SHA-256 checksum integrity check
- Required fields: version, scope, paths, created_at, checksum

**Exit codes:**
- `0` - Backups are identical
- `1` - Differences found, invalid JSON, checksum mismatch, unsupported version, or file not found

**Behavior:**
- Compares PATH entries by normalized path (case-insensitive, trailing slash ignored)
- Shows added, removed, and unchanged entries
- Works with backups from different scopes (shows scope in output)
- Validates both backups before comparison

---

### `pathmanager undo`

Undo the last PATH modification by restoring from history stack.

```bash
# Undo last change to user PATH
pathmanager undo

# Undo last change to system PATH (requires admin)
pathmanager undo --scope system
```

**Output:**
```
Undone last change to user PATH (3 entries restored)
```

**History Behavior:**
- Automatically saves PATH state before each modifying operation (`add`, `remove`, `sort`, `clear`)
- Stores up to 50 history entries per scope (user/system)
- History persisted in `%APPDATA%\PathManager\history\`
- Each entry contains timestamp, scope, paths, and checksum

**Exit codes:**
- `0` - Successfully undone
- `1` - No history found, empty history, or restore failed

**Safety:**
- Validates checksum before restore
- Only undoes PATH modifications, not environment variable changes
- Requires admin for system scope undo

---

### `pathmanager history`

Show history of PATH modifications with timestamps and details.

```bash
# Show user PATH history (last 20 entries)
pathmanager history

# Show system PATH history (requires admin)
pathmanager history --scope system

# Show more entries
pathmanager history --limit 50

# Show all entries
pathmanager history --limit 0
```

**Output:**
```
PATH History (user scope, showing 20 entries):

  1. [2024-01-15 14:30:22 UTC]
      Entries: 5
      Checksum: sha256:a1b2c3d4...
      C:\Windows\System32
      C:\Program Files\Git\bin
      C:\Tools
      ... and 2 more

  2. [2024-01-15 14:25:10 UTC]
      Entries: 4
      Checksum: sha256:e5f6g7h8...
      C:\Windows\System32
      C:\Program Files\Git\bin
      C:\Tools
      C:\Users\user\.cargo\bin
```

**Features:**
- Shows timestamp, entry count, checksum, and path preview (first 3 paths)
- Most recent entries shown first
- Configurable limit (default: 20, use 0 for all)
- Separate history per scope (user/system)
- Works without admin for user scope

**Exit codes:**
- `0` - Success (even if no history found)
- `1` - Error reading history file

**History Storage:**
- Persisted in `%APPDATA%\PathManager\history\`
- Files: `user_history.json`, `system_history.json`
- Auto-saved before each modifying operation (`add`, `remove`, `sort`, `clear`)
- Up to 50 entries per scope (oldest discarded)
- Survives process restart and system reboot

---

### `pathmanager profile`

Manage named PATH configuration profiles (save, load, list, delete).

```bash
# Save current user PATH as profile "dev"
pathmanager profile save dev

# Save current system PATH as profile "prod" (requires admin)
pathmanager profile save prod --scope system

# List all saved profiles
pathmanager profile list

# Load profile "dev" to user PATH
pathmanager profile load dev

# Load profile "prod" to system PATH (requires admin)
pathmanager profile load prod --scope system

# Delete a profile
pathmanager profile delete dev

# JSON output for scripting
pathmanager --json profile list
```

**Subcommands:**
- `save <name>` - Save current PATH as named profile
- `load <name>` - Load PATH from named profile
- `list` - List all saved profiles
- `delete <name>` - Delete a saved profile

**Options:**
- `--scope [user|system]` - Target scope (default: user)

**Output (list):**
```
Saved Profiles (2):
  dev (user scope, 3 entries)
      Created: 2026-12-12 22:49:44 UTC
  prod (system scope, 15 entries)
      Created: 2026-12-12 22:49:54 UTC
```

**Output (save):**
```
Saved profile 'dev' (user scope, 3 entries)
```

**Output (load):**
```
Loaded profile 'dev' (3 entries restored to user PATH)
```

**Output (delete):**
```
Deleted profile 'dev'
```

**JSON Output (list):**
```json
{"profiles":[{"name":"dev","scope":"user","entries":3,"created_at":"2026-12-12T22:49:44.123456Z"},{"name":"prod","scope":"system","entries":15,"created_at":"2026-12-12T22:49:54.789012Z"}]}
```

**Features:**
- Named profiles for different environments (dev, prod, testing, etc.)
- Per-scope storage (user/system) - profiles saved with scope metadata
- SHA-256 checksum validation on load (detects corruption/tampering)
- Profiles persisted in `%APPDATA%\PathManager\history\profiles\`
- JSON format with metadata (name, scope, paths, timestamp, checksum)
- Cross-scope loading with warning (user profile → system PATH)

**Exit codes:**
- `0` - Success
- `1` - Profile not found, checksum mismatch, scope requires admin, or error

**Safety:**
- Validates SHA-256 checksum before loading
- Warns on cross-scope load (user→system or system→user)
- Requires admin for system scope operations
- Profiles stored separately from backup/history

---

### `pathmanager doctor`

Run comprehensive diagnostics on PATH configuration. Checks 8 health indicators per scope.

```bash
# Check both user and system PATH (default)
pathmanager doctor

# Check only user PATH
pathmanager doctor --scope user

# Check only system PATH (requires admin)
pathmanager doctor --scope system

# Custom PATH length threshold (default: 2048)
pathmanager doctor --max-length 4096

# JSON output for scripting
pathmanager --json doctor
```

**Options:**
- `--scope [user|system|both]` - Target scope (default: both)
- `--max-length N` - PATH length warning threshold (default: 2048)

**Checks Performed (per scope):**

| Check | Description | Severity |
|-------|-------------|----------|
| `path_length` | Total PATH length vs threshold | ERROR if > max, WARN if > 80% |
| `missing_directories` | Directories in PATH that don't exist | WARN |
| `duplicates` | Case-insensitive duplicate entries | WARN |
| `empty_entries` | Empty PATH entries | WARN |
| `trailing_semicolon` | PATH ends with semicolon | WARN |
| `relative_paths` | Non-absolute PATH entries | WARN |
| `unexpanded_variables` | Unresolved `%VAR%` references | WARN |
| `long_entries` | Individual entries > 260 chars (MAX_PATH) | WARN |

**Output (Rich formatted):**
```
┌──────────────────────────────── ENVIRONMENT DIAGNOSTICS ────────────────────────────────┐
│                                                                                          │
│  Running system checks...                                                                 │
│                                                                                          │
│  ┌──────────────────────────────────── PATH Configuration ────────────────────────────┐ │
│  │ Check                    │ Status   │ Details                                      │ │
│  ├──────────────────────────┼──────────┼──────────────────────────────────────────────┤ │
│  │ Path Length              │ PASS     │ PATH length (26) within limits               │ │
│  │ Missing Directories      │ WARNING  │ 3 directory(s) in PATH do not exist          │ │
│  │ Duplicates               │ PASS     │ No duplicate PATH entries                    │ │
│  │ ...                                                                              │ │
│  └────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                                               │
│  │ PASSED   │  │ WARNING  │  │ ERROR    │                                               │
│  │ 12       │  │ 4        │  │ 0        │                                               │
│  └──────────┘  └──────────┘  └──────────┘                                               │
│                                                                                          │
│  ⚠ 4 warnings found. Review recommended.                                                 │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

**JSON Output:**
```json
{"scope":"both","checks":[{"scope":"user","check":"path_length","status":"OK","message":"PATH length (26) within limits","value":26},{"scope":"user","check":"missing_directories","status":"WARN","message":"3 directory(s) in PATH do not exist","details":["C:\\Apath","C:\\bpath","C:\\zpath"]},...],"summary":{"ok":12,"warn":4,"error":0}}
```

**Exit codes:**
- `0` - All checks passed (OK only)
- `1` - Any WARN or ERROR found

**Use cases:**
- Pre-deployment validation
- CI/CD pipeline health checks
- Troubleshooting PATH-related issues
- Regular maintenance audits

---

## Testing Guide

## Testing Guide

### Manual Testing Checklist

| Command | Test Case | Expected Result |
|---------|-----------|-----------------|
| `list` | User PATH has entries | Lists all with [[OK]]/[[MISSING]] |
| `list --scope system` | System PATH (admin) | Lists system entries |
| `add "C:\NewPath"` | Path exists | Added, exit 0 |
| `add "C:\NonExistent"` | Path missing, `--validate` | Error, exit 1 |
| `add "C:\Future" --no-validate` | Path missing, no validate | Added, exit 0 |
| `add "C:\Existing" --no-validate` | Already in PATH | "Already in PATH", exit 0 |
| `remove "C:\Existing"` | In PATH | Removed, exit 0 |
| `remove "C:\Missing"` | Not in PATH | "Not found", exit 1 |
| `contains "C:\Existing"` | In PATH | "Found", exit 0 |
| `contains "C:\Missing"` | Not in PATH | "Not found", exit 1 |
| `check` | Mixed valid/missing | Lists all, exit 1 if any missing |
| `check` | All valid | Lists all, exit 0 |
| `duplicates` | No duplicates | "No duplicates", exit 0 |
| `duplicates` | Has duplicates | Lists dupes, exit 1 |
| `sort` | Unsorted PATH | Sorted alphabetically, exit 0 |
| `sort` | Already sorted | "Already sorted", exit 0 |
| `backup -o file.json` | Valid output | JSON file created |
| `restore file.json` | Valid backup | Restored, exit 0 |
| `diff backup1.json backup2.json` | Identical backups | "Summary: 0 added, 0 removed", exit 0 |
| `diff backup1.json backup2.json` | Different backups | Lists added/removed, exit 1 |
| `undo` | After add/remove/sort/clear | "Undone last change", exit 0 |
| `undo --scope system` | No history (admin) | "No history found", exit 1 |
| `history` | After modifications | Shows timestamps, entry counts, paths |
| `history --limit 5` | Limit output | Shows only 5 most recent entries |
| `history --scope system` | No history (admin) | "No history found" |

### Running Unit Tests

```bash
# All tests
python -m pytest tests/ -v

# Specific test class
python -m pytest tests/test_path_manager.py -v

# With coverage
python -m pytest tests/ --cov=pathmanager --cov-report=term-missing
```

**Current test coverage:** 100 tests passing (99% core coverage)

---

## Architecture

PathManager follows **Hexagonal Architecture (Ports & Adapters)**:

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

**Dependency Rule:** Domain → Ports ← Adapters (inversion of control)

---

## Development

### Branch Strategy
```
main (protected)
  ↑ PR
develop (protected)
  ↑ PR
feature/phase1-xxx       # From develop
bugfix/issue-xxx         # From develop
```

### Workflow
1. Create branch from `develop`: `git checkout -b feature/xxx develop`
2. Implement + tests
3. Update README.md **before commit**
4. Document manual tests in `.claude/test_logs.md`
4. Request permission: commit → push → PR to develop

### Coding Standards
- Type hints on all public functions
- Google-style docstrings
- Result pattern for errors (no exceptions for flow)
- Mocked registry in tests (no real Windows modifications)

---

## License

MIT License - see LICENSE file.

## Contributing

1. Fork the repository
2. Create feature branch from `develop`
3. Implement changes with tests
4. Update documentation
5. Open PR to `develop`