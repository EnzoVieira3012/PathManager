# Code Review & Development Phase Validator Plan

> Quality gates para garantir que cada fase seja validada antes de avançar.

---

## 1. Code Review System (4 Agents Paralelos)

### Agents
| Agent | Responsabilidade | Trigger |
|-------|------------------|---------|
| **code-quality** | SOLID, DRY, complexidade, organização | `/code-review quality` |
| **security** | OWASP, injeções, exposição dados | `/code-review security` |
| **testing** | Cobertura, qualidade testes | `/code-review testing` |
| **documentation** | README, CHANGELOG, exemplos | `/code-review docs` |

### Tool: review-toolkit (Recomendado)
```bash
# Instalar
gh extension install ExtractableMedia/review-toolkit

# Usar
/local-review <files>
/doc-review
/triage
```

---

## 2. Development Phase Validator (7 Gates)

### Lifecycle Gates
```
Phase 1: Requirements    → Gate: requisitos aprovados
Phase 2: Architecture    → Gate: arquitetura validada (hexagonal)
Phase 3: Implementation  → Gate: implementação concluída
Phase 4: Testing         → Gate: testes aprovados (33 passing)
Phase 5: Code Review     → Gate: nenhum bloqueio crítico
Phase 6: Documentation   → Gate: docs sincronizadas
Phase 7: Release         → Gate: release aprovado
```

### Validator Script
```bash
# .claude/validate_phase.sh
#!/bin/bash
PHASE=$1

case $PHASE in
  1) # Requirements
     check_requirements_met ;;
  2) # Architecture
     check_hexagonal_structure ;;
  3) # Implementation
     check_feature_complete ;;
  4) # Testing
     run_tests_and_check_coverage ;;
  5) # Code Review
     run_code_review_agents ;;
  6) # Documentation
     run_documentation_skill ;;
  7) # Release
     check_release_ready ;;
esac
```

### Report Format
| Critério | Resultado |
|----------|-----------|
| Requisitos atendidos | PASS/FAIL |
| Arquitetura respeitada | PASS/FAIL |
| Testes automatizados | PASS/FAIL |
| Segurança | PASS/FAIL |
| Documentação | PASS/PENDING |

**Regra:** Não avançar enquanto houver FAIL em critérios obrigatórios.

---

## 3. Tool Stack

| Responsabilidade | Ferramenta |
|------------------|------------|
| Regras gerais | CLAUDE.md (AGENTS.md) |
| Documentação | `/documentation` skill |
| Code Review | review-toolkit |
| Segurança | security-guidance plugin |
| Validação fases | Spec-first + Gherkin |
| Testes | TDD + verification loops |
| Bloqueio avanço | Hooks + scripts determinísticos |

---

## 4. Behavior Mode: Híbrido

- **Bloqueia:** Falhas críticas (testes falhando, security issues, arquitetura quebrada)
- **Permite exceções:** Documentação pendente, warnings não-críticos (com justificativa)
- **Multiplataforma:** Funciona Python/Java/qualquer linguagem

---

## 5. Implementation Checklist

- [ ] Criar `.claude/validate_phase.py` - script validador principal
- [ ] Criar `.claude/hooks/pre-phase-advance.json` - hook bloqueio
- [ ] Instalar `review-toolkit` plugin
- [ ] Instalar `security-guidance` plugin
- [ ] Definir Gherkin specs para cada fase
- [ ] Integrar com `/documentation` skill
- [ ] Testar fluxo completo Phase 1 → 2

---

## 6. Usage

```bash
# Antes de avançar fase
/validate-phase 1    # Valida Requirements
/validate-phase 2    # Valida Architecture
# ...

# Code review manual
/code-review quality
/code-review security
/code-review testing
/code-review docs

# Tudo junto
/validate-phase all
```

---

*Este sistema será implementado antes de iniciar Phase 2.*