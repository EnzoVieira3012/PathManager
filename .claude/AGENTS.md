# PathManager - Agent Development Rules

> Regras obrigatórias para qualquer agente (humano ou IA) trabalhando neste projeto.

---

## 🚫 Git Rules - NÃO NEGOCIÁVEIS

| Regra | Descrição |
|-------|-----------|
| **NUNCA** push direto na `main` | Branch protegida - apenas via PR aprovado |
| **NUNCA** push direto na `develop` | Branch de integração - apenas via PR aprovado |
| **SEMPRE** pedir permissão antes de `git commit` | Usuário aprova mensagem e escopo |
| **SEMPRE** pedir permissão antes de `git push` | Usuário autoriza envio ao remote |
| **NUNCA** abrir PR sem permissão explícita | Usuário decide quando e para onde |

---

## 🌿 Branch Strategy

```
main (protegida)
  ↑ PR approved
develop (protegida)
  ↑ PR approved
feature/phase1-contains    ← branch de feature a partir de develop
feature/phase1-check       ← branch de feature a partir de develop
bugfix/issue-123           ← bugfix a partir de develop
hotfix/critical-fix        ← hotfix a partir de main (apenas emergência)
```

**Regra:** Toda branch de desenvolvimento/correção **DEVE** ser criada a partir de `develop`.

**Fluxo:**
1. `git checkout develop && git pull origin develop`
2. `git checkout -b feature/xxx-feature-name`
3. Desenvolver + testar
4. **Pedir permissão** para commit
5. **Pedir permissão** para push
6. **Pedir permissão** para abrir PR `feature/xxx → develop`
6. Após merge na develop → **Pedir permissão** para PR `develop → main`

---

## 🏗️ Architecture: Hexagonal (Ports & Adapters)

### Structure
```
pathmanager/
├── __init__.py
├── cli.py                    # Adapter: CLI (entry point)
├── path_manager.py           # Application Service (orchestration)
│
├── domain/                   # CORE - Zero dependencies externas
│   ├── models.py             # Entities, Value Objects
│   ├── ports/                # Interfaces (Ports)
│   │   ├── path_repository.py
│   │   ├── env_repository.py
│   │   ├── backup_repository.py
│   │   └── notifier.py
│   └── services/             # Domain Services (business logic)
│       ├── path_service.py
│       ├── env_service.py
│       ├── diagnostic_service.py
│       └── history_service.py
│
├── adapters/                 # ADAPTERS - Implementações concretas
│   ├── registry/             # Windows Registry Adapter
│   │   ├── path_registry_repository.py
│   │   ├── env_registry_repository.py
│   │   └── windows_notifier.py
│   ├── filesystem/           # File System Adapter
│   │   └── json_backup_repository.py
│   └── cli/                  # CLI Presentation
│       ├── formatters.py
│       └── prompts.py
│
├── application/              # APPLICATION - Use Cases
│   ├── use_cases/
│   │   ├── path_use_cases.py
│   │   ├── env_use_cases.py
│   │   └── backup_use_cases.py
│   └── dto.py                # Data Transfer Objects
│
└── utils/                    # Shared utilities
    ├── permissions.py
    └── validation.py
```

### Dependency Rule (INVERSÃO DE CONTROLE)
```
CLI (adapter) → Application Use Cases → Domain Services → Domain Ports (interfaces)
                                                    ↑
                              Registry Adapter ─────┘ (implementa Port)
                              FileSystem Adapter ───┘ (implementa Port)
```
- **Domain** não conhece adapters
- **Adapters** implementam **Ports** do Domain
- **Application** orquestra Use Cases usando Domain Services + Ports

---

## 📝 Coding Standards

### Python
- **Type hints** obrigatórios em funções públicas
- **Docstrings** Google style para classes/métodos públicos
- **Imutabilidade** preferida (dataclasses frozen, tuples over lists)
- **Result pattern** para operações que podem falhar (não exceptions para fluxo normal)

### Error Handling
```python
# Result pattern
@dataclass(frozen=True)
class Result:
    success: bool
    data: Any = None
    error: str = None

# Uso
result = path_service.add_path(path, scope)
if not result.success:
    return result.error
```

### Testing
- **Mocked registry** - NUNCA tocar registry real nos testes
- **Unit tests** para domain services (100% coverage target)
- **Integration tests** para adapters (com mock)
- **Contract tests** para Ports

---

## ✅ Definition of Done (por task)

Antes de considerar task completa:
- [ ] Código implementado seguindo hexagonal
- [ ] Testes unitários passando (domain)
- [ ] Testes integração passando (adapters)
- [ ] Testes manuais no terminal documentados em `.claude/test_logs.md`
- [ ] **Executar `/documentation` skill** para analisar e atualizar docs
- [ ] `README.md` atualizado **ANTES** de commit/push se novo comando
- [ ] `CHANGELOG.md` atualizado para mudanças significativas
- [ ] **Executar validador de fase** (`.claude/validate_phase.py`) - PASS
- [ ] **Code review** (4 agents: quality, security, testing, docs) - PASS
- [ ] **Permissão do usuário** para commit
- [ ] **Permissão do usuário** para push
- [ ] **Permissão do usuário** para PR

---

## 🔄 Workflow de Desenvolvimento

```mermaid
graph TD
    A[Iniciar task] --> B{Criar branch de develop?}
    B -->|Sim| C[git checkout -b feature/xxx]
    C --> D[Desenvolver + Testes]
    D --> E[Testes manuais no terminal]
    E --> F{Logar em test_logs.md}
    F --> G[Pedir permissão commit]
    G --> H[Pedir permissão push]
    H --> I[Pedir permissão PR → develop]
    I --> J[Merge na develop]
    J --> K{Próxima task?}
```

---

## 📋 Checklist por Fase

### Phase 1 - PATH Management
- [ ] 1.1 `contains` ✅
- [ ] 1.2 `check`
- [ ] 1.3 `duplicates`
- [ ] 1.4 `sort`
- [ ] 1.5 `clear`

### Phase 2 - Environment Variables
- [ ] 2.1 `env list`
- [ ] 2.2 `env get`
- [ ] 2.3 `env set`
- [ ] 2.4 `env delete`
- [ ] 2.5 `env rename`

### Phase 3 - Security & Tests
- [ ] 3.1 Backup validation
- [ ] 3.2 Confirmation prompts
- [ ] 3.3 Admin detection
- [ ] 3.4 Mocked registry tests

### Phase 4 - Advanced
- [ ] 4.1 `diff`
- [ ] 4.2 `undo`
- [ ] 4.3 `history`
- [ ] 4.4 `profile`
- [ ] 4.5 `doctor`

### Phase 5 - Distribution
- [ ] 5.1 Interactive CLI
- [ ] 5.2 Documentation
- [ ] 5.3 CI/CD Windows matrix
- [ ] 5.4 PyPI publish

---

## ⚠️ Lembretes Críticos

1. **SEMPRE pergunte antes de commit/push/PR** - Não assuma permissão
2. **Branch SEMPRE de develop** - Nunca de main
3. **Testes reais no Windows** - Validar cada comando no terminal
4. **Log tudo em test_logs.md** - Sucesso, falha, vulnerabilidades
5. **Hexagonal desde o início** - Refatorar gradualmente, não big bang
6. **Domain puro** - Zero `winreg`, `ctypes`, `Path` no domain

---

*Este documento é lei. Qualquer desvio requer permissão explícita do usuário.*