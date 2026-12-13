# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | ✅ Yes    |

## Reporting a Vulnerability

**Do not open public issues for security vulnerabilities.**

Email: **enzovieira.trabalho@outlook.com**

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We aim to respond within 48 hours and resolve within 7 days for critical issues.

---

## Security Considerations

### Registry Access

PathManager modifies Windows Registry:
- **User scope**: `HKCU\Environment` (no admin required)
- **System scope**: `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment` (requires Administrator)

**Risk**: Malicious PATH entries could execute arbitrary code via DLL hijacking.

**Mitigations**:
- Validates path existence before adding (`--no-validate` to bypass)
- Case-insensitive duplicate detection
- Backup with SHA-256 checksum before changes
- Interactive confirmation for destructive operations
- History/undo with checksum validation

### Environment Variable Injection

Setting environment variables could affect running processes.

**Mitigations**:
- Broadcasts `WM_SETTINGCHANGE` for proper notification
- Validates variable names (alphanumeric + underscore)
- Admin required for system scope
- No ACL modification — uses standard registry permissions

### Backup/Restore

JSON backups contain full PATH state.

**Mitigations**:
- SHA-256 checksum validation on restore
- Version checking (v2 format only)
- Scope validation (user ↔ system)
- Structure validation before apply

### Administrator Privileges

System scope operations require UAC elevation.

**Mitigations**:
- Explicit admin check via `ctypes.windll.shell32.IsUserAnAdmin()`
- Fails fast with clear error if not admin
- No silent privilege escalation
- User scope default (no admin needed)

### No External Dependencies in Domain

Core domain has zero external dependencies — reduces supply chain attack surface.

---

## Secure Usage

### For Users

```bash
# Use user scope (no admin)
pathmanager add "C:\Tools" --scope user

# Validate before adding
pathmanager add "C:\Tools"  # validates existence

# Backup before changes
pathmanager backup -o before.json

# Use --yes only in trusted automation
pathmanager remove "C:\Old" --yes
```

### For Automation

```bash
# Clean JSON output, no colors, no banners
pathmanager --json --no-banner --color never doctor

# Check exit codes
pathmanager doctor
if [ $? -ne 0 ]; then
    echo "PATH issues detected"
fi
```

### For Developers

- Never commit real registry access in tests
- Use mocked registry (`unittest.mock.patch`)
- Validate all inputs at trust boundaries
- Follow Result pattern for error handling

---

## Known Limitations

1. **No encryption**: Backups are plain JSON
2. **No audit logging**: History stores operations but not user identity
3. **Race conditions**: Between read and write (mitigated by single-threaded design)
4. **DLL hijacking**: User-added PATH entries take precedence — validate before adding

---

## Disclosure Timeline

| Phase | Timeline |
|-------|----------|
| Acknowledgment | 48 hours |
| Assessment | 5 days |
| Fix development | 7 days (critical) / 30 days (non-critical) |
| Release | Next patch version |
| Public disclosure | After fix released |

---

## Contact

**Security Email**: enzovieira.trabalho@outlook.com  
**PGP Key**: Available on request  
**Author**: Enzo Vieira — https://github.com/EnzoVieira3012