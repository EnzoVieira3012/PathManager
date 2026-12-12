# PathManager - Test Logs

> Registro de todos os testes manuais executados no terminal para rastrear funcionamento, bugs, vulnerabilidades.

---

## Legend
- ✅ **PASS** - Comportamento esperado
- ❌ **FAIL** - Bug ou comportamento inesperado
- ⚠️ **WARN** - Funciona mas com ressalva
- 🔍 **INFO** - Informação relevante

---

## 2026-12-12 - Phase 1.1: `contains` command

### Test 1: Contains - Existing path in user PATH
```bash
pathmanager contains "C:\Users\enzov\AppData\Local\Microsoft\WindowsApps"
```
**Output:**
```
Found in user PATH: C:\Users\enzov\AppData\Local\Microsoft\WindowsApps
```
**Exit code:** 0
**Status:** ✅ PASS

---

### Test 2: Contains - Non-existent path
```bash
pathmanager contains "C:\Inexistente"
```
**Output:**
```
Not found in user PATH: C:\Inexistente
```
**Exit code:** 1
**Status:** ✅ PASS

---

### Test 3: Contains - System PATH with trailing slash
```bash
pathmanager contains "C:\Program Files\nodejs" --scope system
```
**Output (before fix):**
```
Not found in system PATH: C:\Program Files\nodejs
```
**Exit code:** 1
**Status:** ❌ FAIL - Trailing slash mismatch (registry has `C:\Program Files\nodejs\`)

---

### Test 4: Contains - System PATH after trailing slash normalization fix
```bash
pathmanager contains "C:\Program Files\nodejs" --scope system
```
**Output (after fix):**
```
Found in system PATH: C:\Program Files\nodejs
```
**Exit code:** 0
**Status:** ✅ PASS - Normalização `rstrip("\\/")` funcionando

---

### Test 5: Contains - Case insensitive
```bash
pathmanager contains "c:\program files\nodejs" --scope system
```
**Output:**
```
Found in system PATH: C:\Program Files\nodejs
```
**Exit code:** 0
**Status:** ✅ PASS - Case-insensitive comparison funcionando

---

### Test 6: Unit Tests - All 15 tests passing
```bash
python -m pytest tests/ -v
```
**Output:** 15 passed in 0.17s
**Status:** ✅ PASS

---

## Vulnerability / Security Notes

### Test 7: Path Traversal Check
```bash
pathmanager contains "C:\Windows\System32\..\..\Windows\System32"
```
**Output:**
```
Found in user PATH: C:\Windows\System32
```
**Note:** `Path.resolve()` normaliza o path antes da comparação. Não há path traversal vulnerability pois a comparação é feita após resolução.
**Status:** ✅ SECURE

### Test 8: Unicode/Injection Check
```bash
pathmanager contains "C:\Path;rm -rf /"
```
**Output:**
```
Not found in user PATH: C:\Path;rm -rf /
```
**Note:** Input tratado como path literal, não executado. Sem command injection.
**Status:** ✅ SECURE

---

## Pending Tests for Phase 1.2 (`check`)

- [ ] `pathmanager check` - list all missing entries
- [ ] `pathmanager check --scope system` - check system PATH
- [ ] `pathmanager check` with all valid paths (should exit 0)
- [ ] `pathmanager check` with mixed valid/invalid (should exit 1)

---

## Template for Future Logs

### Test X: <command>
```bash
<command executed>
```
**Output:**
```
<output>
```
**Exit code:** <code>
**Status:** ✅ PASS | ❌ FAIL | ⚠️ WARN | 🔍 INFO
**Notes:** <observações, vulnerabilidades, comportamentos inesperados>