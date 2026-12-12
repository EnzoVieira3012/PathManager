# PathManager

Python CLI tool to manage Windows PATH environment variables.

## Features
- Add/remove directories from user or system PATH
- List current PATH entries
- Check if directory exists in PATH (`contains`)
- Validate paths before adding
- Backup/restore PATH state

## Usage
```bash
# List PATH entries
pathmanager list

# Add directory to PATH
pathmanager add "C:\MyTools"

# Remove directory from PATH
pathmanager remove "C:\MyTools"

# Check if directory exists in PATH
pathmanager contains "C:\Python312"

# Validate PATH entries (check filesystem existence)
pathmanager check

# Find duplicate PATH entries
pathmanager duplicates

# Backup PATH to file
pathmanager backup -o path_backup.json

# Restore PATH from backup
pathmanager restore path_backup.json

# Use --scope system for system PATH (requires admin)
pathmanager list --scope system
```

## Requirements
- Python 3.8+
- Windows (uses winreg for registry access)