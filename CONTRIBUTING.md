# Contributing to PathManager

Thank you for contributing! This guide covers our development workflow, standards, and processes.

## Branch Strategy

```
main (protected)      ← Release tags only
  ↑ PR approved
develop (protected)   ← Integration branch
  ↑ PR approved
feature/xxx           ← Feature branches from develop
bugfix/xxx            ← Bug fixes from develop
hotfix/xxx            ← Emergency fixes from main
```

**Rule**: All development branches MUST originate from `develop`.

## Workflow

### 1. Start Work

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

### 2. Develop

- Write code following [Coding Standards](#coding-standards)
- Add tests for new functionality
- Update documentation **before committing**

### 3. Test

```bash
# Run all tests
python -m pytest tests/ -v

# With coverage
python -m pytest tests/ --cov=pathmanager --cov-report=term-missing
```

**Requirement**: All tests must pass (currently 163 tests).

### 4. Manual Testing

Test each command in terminal and document in `.claude/test_logs.md`:

```markdown
### Test N: Description
```bash
command
```
**Output:** ...
**Status:** ✅ PASS / ❌ FAIL
```

### 5. Documentation

Update before committing:
- `README.md` — if user-facing changes
- `CHANGELOG.md` — all significant changes (Keep a Changelog format)
- `docs/` — detailed guides if needed

### 6. Commit

```bash
git add .
git commit -m "feat: description of changes

- Detail 1
- Detail 2

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

**Rules:**
- Conventional Commits format: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`
- Request user permission before committing

### 7. Push

```bash
git push origin feature/your-feature-name
```

**Rule**: Request user permission before pushing.

### 8. Pull Request

Create PR to `develop`:
- Title: Conventional commit format
- Description: Changes, testing, screenshots if UI
- Link related issues

**Rule**: Request user permission before opening PR.

---

## Coding Standards

### Python

- **Type hints**: Required on all public functions
- **Docstrings**: Google style for classes/public methods
- **Immutability**: Prefer `frozen=True` dataclasses, tuples over lists
- **Error handling**: Result pattern (no exceptions for normal flow)

```python
# Good: Result pattern
@dataclass(frozen=True)
class Result:
    success: bool
    data: Any = None
    error: str = None

result = service.add_path(path, scope)
if not result.success:
    return result.error
```

### Architecture

- **Hexagonal (Ports & Adapters)**: Domain → Ports ← Adapters
- **Domain**: Zero external dependencies (`winreg`, `rich`, `Path`)
- **Adapters**: Implement Port interfaces
- **Application**: Orchestrates Use Cases

### Testing

- **Mocked registry**: NEVER touch real Windows registry in tests
- **Unit tests**: Domain services (100% coverage target)
- **Integration tests**: Adapters with mocks
- **Contract tests**: Port interfaces

```python
# Test example with mocked registry
@patch("pathmanager.adapters.registry.path_registry_repository.winreg")
def test_add_path(mock_winreg):
    mock_key = MagicMock()
    mock_winreg.OpenKey.return_value.__enter__.return_value = mock_key
    # ... test
```

### Documentation

- Update README.md for new commands/flags
- Update CHANGELOG.md in Keep a Changelog format
- Add examples for new features
- Verify all code blocks execute correctly

---

## Project Structure

```
pathmanager/
├── cli.py                 # CLI Adapter
├── path_manager.py        # Application Service
├── domain/                # CORE - Zero deps
│   ├── models.py
│   ├── ports/
│   └── services/
├── adapters/              # Concrete implementations
│   ├── registry/
│   ├── filesystem/
│   └── cli/
├── application/           # Use Cases
└── utils/
```

---

## Code Review Checklist

Before requesting review:

- [ ] Tests pass (163+)
- [ ] New tests added for new functionality
- [ ] Documentation updated
- [ ] Manual tests logged in `.claude/test_logs.md`
- [ ] No real registry access in tests
- [ ] Type hints on public functions
- [ ] Google docstrings on public classes/methods
- [ ] Result pattern for errors
- [ ] Hexagonal architecture respected
- [ ] Conventional commit message

---

## Release Process

1. Merge `develop` → `main` via PR
2. Tag release: `git tag v1.x.x`
3. GitHub Actions builds PyPI package
4. Publish to PyPI (manual approval)

---

## Questions?

- **Issues**: https://github.com/EnzoVieira3012/PathManager/issues
- **Discussions**: https://github.com/EnzoVieira3012/PathManager/discussions
- **Author**: Enzo Vieira — enzovieira.trabalho@outlook.com