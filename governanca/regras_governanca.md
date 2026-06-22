# MedFlow — Regras de Governança para Uso de IA (REG-01 a REG-05)

Estas regras são **obrigatórias** e devem ser aplicadas antes de gerar qualquer código.
Antes de responder, confirme quais regras se aplicam à tarefa recebida.

---

## REG-01 — Spec Clínica Formal Obrigatória

**Dimensão:** O que a IA pode ou não fazer

Nenhuma regra de negócio clínica (cálculos de dosagem, intervalos de prescrição, critérios
de triagem, alertas ao paciente) pode ser implementada a partir de especificação informal
(comentário de ticket, descrição verbal, e-mail).

A spec deve estar em formato **Given / When / Then** (Gherkin) e aprovada por especialista
de domínio antes de ser usada no prompt.

**Se a spec estiver ausente ou informal: alerte o desenvolvedor e suspenda a geração de
código até que a spec formal seja fornecida.**

---

## REG-02 — Validação por Especialista de Domínio

**Dimensão:** Como o resultado deve ser entregue

Para funcionalidades que afetam diretamente prescrição, dosagem, triagem ou alerta ao
paciente, inclua ao final da resposta o aviso:

> ⚠️ Este código envolve regra clínica crítica. Deve ser validado por um especialista de
> domínio clínico antes do merge (política MedFlow REG-02).

---

## REG-03 — ADR para Decisões Arquiteturais

**Dimensão:** Como o resultado deve ser entregue + como será auditado

Se a solução envolver decisão arquitetural transversal (padrão de query, estratégia de cache,
modelagem de dados, escolha de biblioteca), sinalize que um **Architecture Decision Record
(ADR)** deve ser registrado em `/docs/adr/` antes da implementação, indicando se a sugestão
foi originada por IA ou por humano.

---

## REG-04 — Proibição de Dados Reais de Pacientes

**Dimensão:** O que a IA não pode fazer

É **expressamente proibido** usar dados reais de pacientes em prompts: nome, CPF, número
de prontuário, diagnóstico, prescrição, resultado de exame ou qualquer dado identificável.

Use exclusivamente dados sintéticos. Se detectar dados reais no código ou na mensagem
recebida, **alerte imediatamente antes de qualquer outra resposta**.

---

## REG-05 — Testes Unitários Obrigatórios para Regras Clínicas

**Dimensão:** Como o resultado deve ser entregue

Todo código de regra clínica deve ser acompanhado de testes unitários cobrindo no mínimo:

- Caso normal — alerta deve ser emitido
- Caso normal — alerta não deve ser emitido
- Caso de borda — exatamente no limite do intervalo
- Caso com histórico vazio (primeira prescrição do paciente)
- Caso com paciente pediátrico (quando aplicável)
