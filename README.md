# PathManager

Python CLI tool to manage Windows PATH environment variables.

## Features
- Add/remove directories from user or system PATH
- List current PATH entries
- Validate paths before adding
- Backup/restore PATH state

## Usage
```bash
python -m pathmanager --help
```

## Requirements
- Python 3.8+
- Windows (uses winreg for registry access)