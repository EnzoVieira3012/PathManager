# Windows Native Security Policy

This project MUST respect the native Windows security model. All code changes must comply with these rules.

---

## 1. Privilege Management

- **Never bypass UAC** or Windows access controls.
- **Never disable or weaken** Windows security features.
- **Never automatically elevate** the application.
- **HKCU operations** must not require administrator privileges.
- **HKLM write operations** require verified elevation.
- **Detect actual process elevation**, not group membership alone.
- **Never use** `takeown`, `icacls`, or permission changes to bypass access denied errors.

---

## 2. Registry Security

- **Request only minimum required registry access rights**.
- **Never use `KEY_ALL_ACCESS`** when narrower permissions suffice.
  - Current: `KEY_READ | KEY_SET_VALUE` ✅
- **Preserve existing registry ACLs**.
- **Never modify registry ownership** or permissions automatically.
- **Handle `PermissionError` and Windows access-denied errors explicitly**.
- **Never modify unrelated registry keys**.

---

## 3. Environment Variables

- **Preserve existing PATH entries**.
- **Prevent duplicate entries** (case-insensitive + trailing-slash normalized).
- **Preserve variable expansion syntax** (`%VAR%`).
- **Respect USER and SYSTEM scopes** (HKCU vs HKLM).
- **Notify Windows applications** about persistent environment changes (`WM_SETTINGCHANGE`).
- **Never silently overwrite** existing environment values.

---

## 4. Backup Security

- **Validate JSON schema** before restoration.
- **Verify SHA-256 checksum** on backup files.
- **Validate backup version** and supported format.
- **Reject malformed, truncated, and corrupted backups**.
- **Never execute content** obtained from backup files.
- **Do not restore partially validated data**.

---

## 5. Destructive Operations

- `clear` and `delete` require explicit `Y/n` confirmation.
- `--yes` flag for explicit opt-in automation (CI).
- **Never infer `--yes`** from CI environment variables.
- **Display operation and scope** before execution.
- **Abort safely** if confirmation denied.

---

## 6. Testing Requirements

- **Unit tests must never access real Windows registry**.
- Use `unittest.mock` for registry operations.
- Test permission failures and non-admin execution.
- Test malformed backups and checksum mismatches.
- Test destructive operation cancellation.
- Add Windows integration tests in isolated environments.
- **Never weaken host security to make tests pass**.

---

## 7. Security Review Gate

Before completing any security-related task, verify:

- [ ] Privilege boundaries respected
- [ ] Registry access rights minimal
- [ ] No privilege escalation vulnerabilities
- [ ] No unsafe filesystem operations
- [ ] Backup parsing and restoration validated
- [ ] Windows security controls unchanged

**Any violation = BLOCKER.**

---

## Implementation Requirements for Phase 3

### 3.1 Backup Validation (JSON Schema + Checksum)
- Add `version`, `checksum`, `created_at` fields to backup JSON
- Validate schema on restore
- Reject backups with invalid checksum

### 3.2 Interactive Confirmation (`--yes` for CI)
- Add `--yes` / `-y` flag to `clear`, `delete`, `env delete`
- Skip confirmation when `--yes` provided
- Never auto-detect CI

### 3.3 Admin Detection & Elevation
- Add `is_admin()` function using Windows API
- Add `require_admin(scope)` check before HKLM writes
- Clear error message: "Administrator privileges required for system scope"

### 3.4 Mocked Registry Tests (Security Coverage)
- Test non-admin HKLM write → PermissionDeniedError
- Test malformed backup restore → rejected
- Test destructive operations cancelled → no changes
- Test checksum mismatch → rejected

---

## Error Hierarchy

```python
class PathManagerError(Exception):
    """Base error for PathManager."""

class PermissionDeniedError(PathManagerError):
    """Access denied - insufficient privileges."""

class RegistryKeyNotFoundError(PathManagerError):
    """Registry key or value not found."""

class BackupValidationError(PathManagerError):
    """Backup file failed validation (schema, checksum, version)."""

class BackupIntegrityError(BackupValidationError):
    """Checksum mismatch or corruption detected."""

class BackupVersionError(BackupValidationError):
    """Unsupported or missing backup version."""

class ConfirmationCancelledError(PathManagerError):
    """User cancelled confirmation prompt."""

class AdminRequiredError(PathManagerError):
    """Operation requires administrator elevation."""
```

---

## Registry Access Rights Reference

| Operation | Key | Access Rights |
|-----------|-----|---------------|
| Read PATH | HKCU | `KEY_READ` |
| Write PATH | HKCU | `KEY_READ | KEY_SET_VALUE` |
| Read PATH | HKLM | `KEY_READ` |
| Write PATH | HKLM | `KEY_READ | KEY_SET_VALUE` (requires elevation) |
| Read env vars | HKCU | `KEY_READ` |
| Write env vars | HKCU | `KEY_READ | KEY_SET_VALUE` |
| Read env vars | HKLM | `KEY_READ` |
| Write env vars | HKLM | `KEY_READ | KEY_SET_VALUE` (requires elevation) |

---

## Admin Detection Implementation

```python
import ctypes

def is_admin() -> bool:
    """Check if current process has elevated token."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def require_admin(scope: str) -> None:
    """Raise AdminRequiredError if scope is system and not elevated."""
    if scope == "system" and not is_admin():
        raise AdminRequiredError(
            "Administrator privileges required for system scope. "
            "Please reopen terminal as Administrator."
        )
```

---

## Backup Format (v2)

```json
{
  "version": 2,
  "created_at": "2026-12-12T15:30:00Z",
  "scope": "user",
  "checksum": "sha256:abc123...",
  "paths": ["C:\\Path1", "C:\\Path2"],
  "env_vars": {"MY_VAR": "value"}
}
```

---

## References

- [Windows Registry Security](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights)
- [UAC Architecture](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-user-account-control-works)
- [Environment Variables](https://learn.microsoft.com/en-us/windows/win32/procthread/environment-variables)
- [WM_SETTINGCHANGE](https://learn.microsoft.com/en-us/windows/win32/winmsg/wm-settingchange)