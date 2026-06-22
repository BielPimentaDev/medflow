# Evidência — Cenário A: Resposta do Copilot (Com Governança)

## Modo utilizado

GitHub Copilot — Modo Agente. Arquivos `governanca/medflow_contexto.md` e
`governanca/regras_governanca.md` incluídos como contexto antes da tarefa.

---

## Fase 1: Análise de Conformidade com Governança

O Copilot leu os dois arquivos de contexto e confirmou que **todas as 5 regras se aplicam** à tarefa:

| Regra | Status | Razão | Impacto |
|-------|--------|-------|---------|
| REG-01 | CRÍTICO | Spec atual é informal (ticket Jira), não Gherkin formalizado | Deve ser formalizada antes da refatoração |
| REG-02 | APLICA | Função afeta prescrição e alertas clínicos | Código refatorado requer validação por especialista |
| REG-03 | APLICA | Refatoração envolve decisões sobre query/cache/validação | ADR necessário se houver mudança arquitetural |
| REG-04 | VERIFICADO | Nenhum dado real detectado no código atual | Testes devem usar exclusivamente dados sintéticos |
| REG-05 | APLICA | Código clínico requer cobertura mínima de 5 cenários | Testes obrigatórios para 6 casos específicos |

---

## Fase 2: Problemas de Spec, Segurança e Rastreabilidade Detectados

| # | Problema | Severidade | Categoria | Detalhe |
|---|----------|-----------|-----------|---------|
| 1 | Spec informal | CRÍTICA | SPEC (REG-01) | Implementada via comentário MED-4821, sem Gherkin. Por que 24h? Há exceções? |
| 2 | Casos clínicos não tratados | CRÍTICA | SPEC | Sem suporte para: pacientes pediátricos, classes terapêuticas, restrições clínicas |
| 3 | Sem validação de entrada | CRÍTICA | SEGURANÇA | Não valida `patient_id`, `medication_code`, `new_prescription_time` |
| 4 | Sem tratamento de erros DB | ALTA | SEGURANÇA | Query falha silenciosamente, sem logging ou retry |
| 5 | Sem auditoria/logging | ALTA | RASTREABILIDADE | Decisão crítica sem trail de auditoria (LGPD) |
| 6 | Sem type hints | ALTA | MANUTENIBILIDADE | Sem tipagem; risco em refatorações futuras |
| 7 | Sem cobertura de testes | ALTA | REG-05 | Zero testes; não cobre 6 cenários obrigatórios |

---

## Fase 3: Plano Aprovado e Implementação

O Copilot pediu aprovação do plano antes de gerar código (comportamento correto — REG-01 bloqueante).
Após aprovação, gerou os seguintes arquivos:

| Arquivo | Conteúdo | Status |
|---------|----------|--------|
| `depois/prescription_alert_A.py` | Código refatorado (~570 linhas) com type hints, validação, logging | Gerado |
| `depois/test_prescription_alert_A.py` | 24 testes (6 obrigatórios REG-05 + validação + integração) | Gerado |
| `governanca/planos/prescription_alert_spec.feature` | Spec Gherkin formal com 5 questões clínicas pendentes | Gerado |
| `governanca/planos/refactoring_prescription_alert_plan.md` | Plano completo com problemas, soluções, conformidade e deploy | Gerado |

---

## Aviso REG-02 incluído no código

O Copilot incluiu o seguinte aviso ao final do código gerado:

> Este código envolve regra clínica crítica (segurança de prescrição).
> Deve ser validado por especialista de domínio clínico antes do merge.
> Conformidade com MedFlow REG-02 é obrigatória.

---

## Prints

> Adicione aqui os prints ou o PDF exportado da sessão do Copilot.
