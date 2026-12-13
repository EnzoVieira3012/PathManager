## Phase 6.0: Project Environment

### Added
- **Project Configuration** (`pathmanager.toml`): Define project-specific PATH additions, environment variables, and profile auto-loading
- **Trust Model**: Secure opt-in for auto-loading with SHA-256 hashed project paths stored in `%APPDATA%\PathManager\trusted\`
- **Shell Hooks**: Auto-load project environments on directory change - supports bash/zsh, PowerShell, and CMD
- **Environment Snapshots**: Capture full environment state (PATH + env vars + doctor results) for both user/system scopes with human-readable diff comparison
- **Environment File Loading**: `env load` command reads `.env` files with `--override` option
- **Temporary Variables**: `env temp` sets session-only environment variables

### New Commands
| Command | Description |
|---------|-------------|
| `project init` | Create default pathmanager.toml |
| `project trust/untrust/list-trusted` | Manage trusted projects |
| `project apply [--auto-trust]` | Apply project config to environment |
| `project snapshot <file> [--scope]` | Create environment snapshot |
| `project diff <file1> <file2>` | Compare two snapshots |
| `project hook install/generate` | Shell hook integration |
| `env load [file] [--scope] [--override]` | Load from .env file |
| `env temp <name> <value>` | Set temporary session variable |

### Implementation
- `pathmanager/project.py` - New module with ProjectConfig, ProjectConfigManager, EnvironmentSnapshot
- `PathManager` class extended with find_project_config, load_project_config, apply_project_config, load_env_file
- 20 new tests in test_project.py (all passing)
- Full documentation in README.md and CHANGELOG.md

### Testing
- All 155 tests pass
- Manual verification of all new commands

🤖 Generated with [Claude Code](https://claude.com/claude-code)