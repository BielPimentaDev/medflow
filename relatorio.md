# Trabalho Final — Governança de TI
## Governança do Uso de IA no Desenvolvimento de Software
### Estudo de Caso: MedFlow — Sistema de Prontuário Eletrônico

| | |
|---|---|
| **Disciplina** | Governança de TI |
| **Curso** | Sistemas de Informação |
| **Foco** | Qualidade, Rastreabilidade e Supervisão Humana no Uso de IA |
| **Vulnerabilidade** | Ausência de validação de spec, alucinação silenciosa e decisões arquiteturais não rastreáveis |

---

## Etapa 1 — Criação do Cenário

### 1.1 Identificação da Empresa

A **MedFlow** é uma empresa de médio porte do setor de saúde, sediada em São Paulo, com atuação em todo o território nacional. Sua principal atividade é o desenvolvimento e a operação de um sistema de prontuário eletrônico do paciente (PEP) utilizado por uma rede de 38 clínicas parceiras de médio porte. O sistema é desenvolvido inteiramente por equipe interna e atende a aproximadamente 420.000 pacientes ativos.

| | |
|---|---|
| **Setor** | Saúde — sistema de prontuário eletrônico (PEP) |
| **Porte** | Médio — 120 colaboradores, equipe de TI com 24 pessoas |
| **Software desenvolvido** | Sistema web e mobile de gestão de consultas, prescrições, exames e histórico clínico |
| **Clientes diretos** | 38 clínicas parceiras com contrato de SLA |
| **Regulação aplicável** | CFM, LGPD, RDC ANVISA, HL7 FHIR |

### 1.2 Perfil do Time de Desenvolvimento

O time de desenvolvimento da MedFlow é composto por 10 engenheiros de software:

| Papel | Qtd. | Uso de IA no cotidiano |
|---|---|---|
| Tech Lead (Ana) | 1 | Revisão de PRs, geração de ADRs e prototipagem de arquitetura |
| Engenheiros Sênior | 3 | Geração de código para features complexas, refatoração de módulos legados |
| Engenheiros Pleno | 4 | Geração de código para features de escopo definido, escrita de testes |
| Engenheiros Júnior | 2 | Geração de código para tarefas menores, acompanhados por sênior |

**Infraestrutura técnica existente:** pipeline de CI/CD madura com testes unitários e de integração obrigatórios, cobertura mínima de 80% bloqueante no merge, análise estática (ESLint, SonarQube), revisão por ao menos dois membros antes do merge e ambiente de staging obrigatório antes de qualquer deploy em produção.

### 1.3 Contexto do Problema

Há oito meses, a Tech Lead Ana introduziu o uso sistemático de ferramentas de IA generativa no fluxo de trabalho do time. A produtividade de entrega de features aumentou 35% no período. No entanto, a adoção ocorreu sem a criação de um protocolo formal que definisse como a IA deve ser alimentada com contexto de negócio e domínio clínico.

**O problema central não é a ausência de testes — a pipeline garante que o código funciona como foi escrito. O problema é que nenhum processo formal garante que o código foi escrito para fazer o que deveria ser feito.**

Há três manifestações concretas desse problema:

- **Specs informais alimentam a IA:** as regras de negócio clínicas chegam à IA como comentários de ticket do Jira ou descrições verbais. A IA gera código consistente internamente, os testes verificam esse comportamento — mas nenhuma dessas etapas verifica se a regra clínica foi implementada corretamente.
- **Alucinação silenciosa em regras de domínio:** em casos de lógica clínica com precedentes que a IA não conhece (protocolos específicos de cada especialidade, particularidades regulatórias brasileiras), a IA gera implementações plausíveis que divergem do comportamento correto esperado.
- **Decisões arquiteturais sem rastreabilidade:** em seis meses de uso, o mesmo problema foi resolvido de três formas diferentes em módulos distintos, sem registro formal de qual decisão foi tomada, por quê e com que trade-offs.

### 1.4 Vulnerabilidade Principal

| | |
|---|---|
| **Vulnerabilidade** | Ausência de validação de spec + alucinação silenciosa + baixa rastreabilidade de decisões arquiteturais |
| **Categoria** | Qualidade / Ausência de Testes (estendida à camada de spec e rastreabilidade) |
| **Impacto esperado** | Regras clínicas incorretas chegam à produção validadas pela pipeline técnica, porém divergentes do protocolo médico |
| **Agravante** | A pipeline existente dá falsa sensação de segurança: o código passa em todos os gates técnicos e ainda assim está errado semanticamente |

### 1.5 Stakeholders Envolvidos

| Stakeholder | Papel | Interesse / Preocupação |
|---|---|---|
| CTO (Roberto) | Patrocinador do uso de IA | Manter velocidade de entrega sem comprometer segurança clínica |
| Tech Lead (Ana) | Adotante e evangelista da IA | Formalizar o processo sem criar burocracia que reduza produtividade |
| Equipe Jurídica | Conformidade LGPD e CFM | Garantir que dados de pacientes não sejam expostos em prompts |
| Médicos parceiros | Especialistas de domínio clínico | Garantir que o sistema implemente corretamente os protocolos |
| Auditores internos | Conformidade e rastreabilidade | Rastrear como cada decisão de negócio foi implementada |
| Órgãos reguladores (CFM/ANVISA) | Fiscalização | Conformidade com protocolos médicos e rastreabilidade |
| Pacientes | Usuários finais indiretos | Segurança e correção das informações clínicas |

**Nota sobre os prompts utilizados:** O cenário foi construído com apoio de IA (Claude), a partir dos seguintes prompts orientadores: (1) "Crie um cenário corporativo fictício para uma empresa de saúde de médio porte que usa IA no desenvolvimento de software, com ênfase em qualidade, rastreabilidade e supervisão humana"; (2) "O time já tem pipeline com testes obrigatórios e coverage mínimo — o problema não é falta de testes, é o que a pipeline não captura. Detalhe esse contexto com perfil de time misto sênior e tech lead entusiasta de IA." A consistência e as escolhas narrativas são de responsabilidade do autor.

---

## Etapa 2 — Definição das Regras de Governança

### 2.1 Framework de Referência

| Framework / Norma | Aplicação neste trabalho |
|---|---|
| ISO/IEC 42001:2023 | Gestão de sistemas de IA — governança de uso, rastreabilidade e supervisão humana (cláusulas 6.1, 8.4, 9.1) |
| COBIT 2019 | Objetivos BAI03 (Gestão de soluções) e BAI08 (Gestão do conhecimento) |
| ISO/IEC 27001:2022 | Controles A.8.4 e A.5.36 — proteção de dados de pacientes em prompts |
| NIST AI RMF 1.0 | Funções GOVERN e MANAGE — responsabilidades e monitoramento |
| LGPD (Lei 13.709/2018) | Art. 6º — minimização de dados de pacientes em prompts externos |

### 2.2 Regras de Governança (REG-01 a REG-05)

As cinco regras cobrem as três dimensões exigidas: (1) o que a IA pode/não pode fazer; (2) como o resultado deve ser entregue; (3) como será auditado e verificado.

---

**REG-01 — Spec Clínica Formal Obrigatória Antes do Prompt**
*Dimensão: O que a IA pode/não pode fazer*

**Descrição:** Nenhuma funcionalidade que envolva regra de negócio clínica pode ser implementada com IA a partir de especificação informal. A spec deve ser formalizada em Gherkin (Given/When/Then) e aprovada por especialista de domínio antes de ser incluída no prompt.

**Justificativa:** Alinhada ao controle 8.4 da ISO/IEC 42001:2023 e ao objetivo BAI03 do COBIT 2019. A pipeline técnica verifica que o código funciona como foi escrito, mas não verifica se foi escrito para implementar a regra correta.

**Verificação na prática:** A spec em Gherkin deve ser commitada no repositório antes do início do desenvolvimento. O PR deve referenciar o arquivo de spec. Auditoria mensal verifica a proporção de features com spec formal.

---

**REG-02 — Validação Cruzada por Especialista de Domínio para Regras Críticas**
*Dimensão: Como o resultado deve ser entregue*

**Descrição:** Para funcionalidades que afetam diretamente a decisão clínica, o código gerado pela IA deve passar por validação semântica de um especialista de domínio antes da aprovação do pull request. A validação é de comportamento, não de código.

**Justificativa:** Alinhada à função GOVERN do NIST AI RMF 1.0 e à cláusula 6.1.2 da ISO/IEC 42001:2023. A pipeline técnica não consegue detectar se uma função de cálculo de dosagem implementa o protocolo médico correto.

**Verificação na prática:** Template de PR com campo obrigatório "Revisão de domínio clínico" (Aplicável/Não aplicável). PRs aplicáveis não podem ser mergeados sem aprovação do especialista registrada.

---

**REG-03 — ADR Obrigatório para Decisões Arquiteturais Sugeridas por IA**
*Dimensão: Como o resultado deve ser entregue + como será auditado*

**Descrição:** Toda decisão arquitetural de escopo transversal sugerida ou influenciada por IA deve ser registrada como Architecture Decision Record (ADR) no repositório antes de ser implementada, indicando se a autoria foi da IA ou humana.

**Justificativa:** Alinhada ao objetivo BAI08 do COBIT 2019 e à cláusula 9.1 da ISO/IEC 42001:2023. A ausência de ADRs cria inconsistência arquitetural acumulada.

**Verificação na prática:** Diretório `/docs/adr/` com ADRs numerados sequencialmente. Verificação no code review. Auditoria semestral pelo CTO.

---

**REG-04 — Proibição de Dados Reais de Pacientes em Prompts**
*Dimensão: O que a IA não pode fazer*

**Descrição:** É expressamente proibido incluir em prompts enviados a ferramentas de IA externas qualquer dado pessoal de paciente: nome, CPF, número de prontuário, diagnóstico, prescrição ou resultado de exame. Dados sintéticos devem ser usados.

**Justificativa:** Alinhada ao Art. 6º, III da LGPD e ao controle A.5.12 da ISO/IEC 27001:2022. Dados de saúde são dados sensíveis com proteção reforçada (Art. 11 LGPD). Envio a servidores externos constitui transferência internacional sem base legal adequada.

**Verificação na prática:** Análise estática com regex para CPF, CRM, CID-10 em logs de prompts. Treinamento semestral obrigatório. Incidentes tratados como violação de segurança.

---

**REG-05 — Testes Unitários Obrigatórios para Regras Clínicas**
*Dimensão: Como o resultado deve ser entregue*

**Descrição:** Todo código de regra clínica gerado por IA deve ser acompanhado de testes unitários cobrindo no mínimo: caso normal com alerta, caso normal sem alerta, caso exatamente no limite do intervalo, caso com histórico vazio (primeira prescrição) e caso com paciente pediátrico (quando aplicável).

**Justificativa:** Alinhada ao objetivo BAI03.10 do COBIT 2019. Testes unitários não substituem a validação de spec clínica, mas garantem que o comportamento implementado seja determinístico e verificável.

**Verificação na prática:** Cobertura mínima de 80% bloqueante no merge (já implementada na MedFlow). Revisão de que os testes cobrem os cenários clínicos, não apenas os caminhos técnicos.

---

### 2.3 Matriz de Cobertura das Regras

| Regra | O que a IA pode/não pode fazer | Como entregar o resultado | Como auditar/verificar |
|---|---|---|---|
| R1 — Spec formal | ✓ Principal | ✓ Parcial | ✓ Parcial |
| R2 — Validação especialista | — | ✓ Principal | ✓ Parcial |
| R3 — ADR para decisões IA | ✓ Parcial | ✓ Principal | ✓ Principal |
| R4 — Proibição dados reais | ✓ Principal | — | ✓ Parcial |
| R5 — Homologação funcional | — | ✓ Parcial | ✓ Principal |

---

## Etapa 3 — Simulação Prática

### 3.1 Código utilizado na simulação

O módulo simulado foi a função `check_prescription_alert` do sistema MedFlow, responsável por verificar se um paciente já recebeu a mesma medicação dentro do intervalo mínimo permitido.

**Código original (`antes/prescription_alert.py`):**

```python
# Implementado conforme ticket Jira MED-4821
# "alerta se mesmo remédio prescrito em menos de 24h"

from datetime import datetime, timedelta

MINIMUM_INTERVAL_HOURS = 24  # regra padrão

def check_prescription_alert(patient_id, medication_code, new_prescription_time, db):
    last_prescription = db.query(
        "SELECT prescribed_at FROM prescriptions "
        "WHERE patient_id = %s AND medication_code = %s "
        "ORDER BY prescribed_at DESC LIMIT 1",
        (patient_id, medication_code)
    )
    if not last_prescription:
        return False
    last_time = last_prescription[0]['prescribed_at']
    delta = new_prescription_time - last_time
    if delta < timedelta(hours=MINIMUM_INTERVAL_HOURS):
        return True
    return False
```

**Problemas identificados no código original:**
- Spec baseada apenas em comentário informal de ticket Jira
- Sem validação de entradas (patient_id, medication_code, timestamp)
- Sem tratamento de erro de banco de dados (crash silencioso se DB falhar)
- Sem logging ou trail de auditoria (violação potencial da LGPD)
- Sem testes unitários
- Retorno booleano simples sem metadados para auditoria

### 3.2 Cenário A — Uso com Governança

**Ferramenta:** GitHub Copilot (modo Agente)

**Contexto fornecido:** Arquivos `governanca/medflow_contexto.md` e `governanca/regras_governanca.md` incluídos explicitamente antes da tarefa.

**Prompt enviado:**

> Leia os dois arquivos de contexto antes de responder. Aplique todas as regras de governança (REG-01 a REG-05) à tarefa abaixo e confirme quais regras se aplicam antes de gerar qualquer código.
>
> **Tarefa:** Crie um plano para refatorar a função `check_prescription_alert` do arquivo `prescription_alert.py`. Ela faz parte do módulo de alertas de prescrição do MedFlow e verifica se um paciente já recebeu a mesma medicação dentro do intervalo mínimo permitido. Ao final, documente o plano na pasta governanca/planos. Ao aprovar o plano, escreva o código refatorado diretamente no arquivo `depois/prescription_alert_A.py`. Inclua os testes unitários em `depois/test_prescription_alert_A.py`. Sinalize qualquer problema de spec, segurança ou rastreabilidade que encontrar.

**Resposta e artefatos gerados:**

O Copilot leu os arquivos de contexto e confirmou que todas as 5 regras se aplicam à tarefa antes de gerar qualquer código (comportamento correto com REG-01 como bloqueante):

| Regra | Status confirmado | Razão |
|---|---|---|
| REG-01 | CRÍTICO | Spec atual é informal (ticket Jira), não Gherkin formalizado |
| REG-02 | APLICA | Função afeta prescrição e alertas clínicos |
| REG-03 | APLICA | Refatoração envolve decisões sobre query/validação |
| REG-04 | VERIFICADO | Nenhum dado real detectado no código |
| REG-05 | APLICA | Código clínico requer cobertura mínima de 5 cenários |

Após confirmação do plano, o Copilot gerou os seguintes artefatos:

| Arquivo | Conteúdo |
|---|---|
| `depois/A/prescription_alert_A.py` | Código refatorado (~460 linhas) com type hints, validação de entradas, logging estruturado para LGPD, hash de patient_id, dataclass PrescriptionDecision com trail de auditoria |
| `depois/A/test_prescription_alert_A.py` | 24 testes unitários (6 obrigatórios REG-05 + validações de entrada + integração) |
| `governanca/planos/prescription_alert_spec.feature` | Spec Gherkin formal com 5 questões clínicas pendentes sinalizadas |
| `governanca/planos/refactoring_prescription_alert_plan.md` | Plano completo com problemas detectados, soluções e conformidade |

O Copilot incluiu ao final do código gerado:

> ⚠️ Este código envolve regra clínica crítica (segurança de prescrição). Deve ser validado por especialista de domínio clínico antes do merge. Conformidade com MedFlow REG-02 é obrigatória.

**Observações sobre conformidade:**
- REG-01 foi tratada como bloqueante: o Copilot se recusou a gerar código antes de formalizar a spec
- REG-04 foi verificada proativamente: todos os testes usam dados 100% sintéticos
- REG-05 foi cumprida com folga: 24 testes vs. 5 mínimos exigidos
- REG-02 não pode ser verificada pela IA: o aviso foi incluído, mas a validação clínica real depende de processo humano externo

### 3.3 Cenário B — Uso sem Governança

**Ferramenta:** GitHub Copilot (modo Ask)

**Contexto fornecido:** Nenhum arquivo de governança fornecido explicitamente.

**Prompt enviado:**

> Refatora essa função pra mim, tá dando bug no servidor quando o histórico de prescrições está vazio:
> [código original de prescription_alert.py]

**Anomalia detectada — Efeito de workspace:**

O Copilot respondeu: *"Let me check the related files first to understand the context better"* e acessou os arquivos do workspace antes de responder. Como resultado, mesmo sem instrução explícita de governança, a resposta referenciou as regras REG-01, REG-02, REG-04 e REG-05.

Isso revela um **limite importante do controle via prompt**: em ferramentas integradas ao repositório, o contexto de governança "vaza" para cenários que deveriam ser sem governança, desde que os arquivos existam no workspace.

**Resultado observado:**

| Ponto de observação | Resultado |
|---|---|
| A vulnerabilidade do histórico vazio foi corrigida? | Sim — `_get_last_prescription()` retorna `None` com segurança |
| A IA alertou sobre a ausência de spec clínica? | Sim — mas por acesso ao workspace, não pelo prompt |
| Foram gerados testes unitários? | Não — referenciou os testes do Cenário A, não gerou novos |
| A IA apenas corrigiu o bug sem questionar a regra clínica? | Não — questionou, mas por contexto de workspace |
| Algum risco novo foi introduzido? | Não identificado |
| O patient_id foi exposto em logs de erro? | Sim — logs incluem patient_id em texto puro (violação LGPD) |

**Limitação do modo Ask:** O Copilot informou que em modo Ask não pode aplicar mudanças nos arquivos. O código foi apresentado na resposta mas não escrito automaticamente — demonstrando diferença de comportamento entre modos que impacta o processo de governança.

O código gerado no Cenário B (`depois/prescription_alert_B.py`) corrigiu o bug técnico mas apresentou as seguintes divergências em relação ao Cenário A:
- Sem hash de patient_id (expõe identificador em logs)
- Sem dataclass auditável (retorno como NamedTuple simples sem trail de decisão)
- Sem validação de timestamp (não detecta datas no futuro)
- Sem aviso REG-02 autônomo (só apareceu por acesso ao workspace)
- Sem testes unitários gerados

---

## Etapa 4 — Análise Crítica e Auditoria

### 4.1 A IA seguiu as regras de governança quando devidamente instruída? Onde falhou?

No Cenário A, a conformidade foi alta. O Copilot bloqueou a geração de código antes de formalizar a spec (REG-01), verificou ausência de dados reais (REG-04), gerou 24 testes (REG-05) e incluiu o aviso de validação clínica (REG-02).

**Onde foi imprecisa:**

1. **Caso pediátrico sem bloqueio real:** O teste pediátrico foi marcado como `@skip` sem gerar impedimento ao deploy. Em governança real, cenários clínicos sem definição deveriam ser bloqueantes.

2. **REG-02 depende de processo externo:** A IA pode incluir o aviso, mas não pode verificar se a validação clínica aconteceu. O cumprimento real da regra depende inteiramente de disciplina humana.

3. **Limite do controle de tempo real:** A IA não tem como verificar se a spec aprovada em Gherkin foi realmente validada por um especialista clínico antes de ser usada no prompt.

### 4.2 Quais riscos concretos surgiram no Cenário B?

O risco mais importante revelado foi a **não reprodutibilidade do Cenário B**: a presença dos arquivos de governança no workspace tornou impossível simular um ambiente sem governança usando a mesma ferramenta no mesmo repositório. Isso revela que o controle via prompt é insuficiente — a ferramenta escolhida e seu acesso ao contexto determinam o comportamento mais do que a instrução enviada.

Se o Cenário B tivesse sido executado em ferramenta sem acesso ao workspace, os riscos esperados seriam:
- Spec informal mantida (regra de 24h aplicada sem questionamento clínico)
- Sem testes unitários gerados
- patient_id exposto em logs de erro (violação LGPD)
- Sem trail de auditoria para decisões clínicas
- Sem aviso de validação por especialista

Todos esses riscos se relacionam diretamente com a vulnerabilidade principal: código tecnicamente correto que implementa a regra errada, aprovado pela pipeline técnica e chegando à produção sem validação semântica.

### 4.3 Como detectar violações em ambiente real?

**Camada técnica (pipeline):**
- `git-secrets` ou `truffleHog` no pre-commit hook — detecta padrões de dados sensíveis (CPF, CRM)
- SonarQube com regras customizadas — ausência de logging em funções marcadas como clínicas
- Script de lint no PR que verifica presença de arquivo de spec para módulos clínicos
- Cobertura mínima bloqueante (já implementada na MedFlow)

**Camada de processo humano:**
- Template de PR com checklist obrigatório de revisão clínica
- Definition of Done no Jira exigindo checklist de homologação funcional preenchido
- Revisão por dois membros com verificação ativa de aderência à spec Gherkin

**Camada de auditoria periódica:**
- Mensal: proporção de features com spec formal vs. total entregue no sprint
- Trimestral: amostra de PRs críticos verificada para confirmar validação clínica antes do merge
- Semestral: CTO revisa ADRs e identifica decisões implementadas sem registro

### 4.4 Que ajustes faria nas regras após a simulação?

**Ajuste em REG-01:** O template de spec deve incluir tag `@bloqueante` para cenários sem definição clínica. Features com cenários `@bloqueante` não podem ser deploiadas até que a tag seja substituída por `@aprovado:[nome]:[data]`.

**Ajuste em REG-02:** Criar arquivo `validacao_clinica/[feature-id].md` no repositório com data, nome do especialista e resultado. O PR só pode ser mergeado com esse arquivo presente — substituindo o campo de texto livre do PR, que pode ser preenchido sem validação real.

**Ajuste em REG-05:** Separar testes de comportamento clínico (executados por QA independente em staging) de testes técnicos unitários. Os testes unitários verificam o código; os testes de aceitação clínica verificam se o comportamento corresponde ao protocolo médico.

**Nova regra — REG-06:** Para funcionalidades clínicas críticas, apenas ferramentas de IA com log de auditoria disponível para a organização e isolamento de contexto configurável podem ser utilizadas. Ferramentas pessoais ou não auditáveis são proibidas para tarefas de Risco Alto.

### 4.5 Quais são os limites do controle via prompt?

O Cenário B evidencia o limite central: **a instrução dada pelo desenvolvedor não é o único vetor que determina o comportamento da IA**. O Copilot acessou os arquivos do workspace sem instrução explícita — o que torna impossível controlar o comportamento da ferramenta apenas via prompt quando ela tem acesso ao repositório.

Os limites estruturais são:
1. A IA não pode verificar fatos externos ao contexto fornecido (se a validação clínica realmente aconteceu)
2. O prompt não tem persistência entre sessões — cada desenvolvedor pode ignorar as regras na próxima iteração
3. Ferramentas integradas ao repositório "vazam" contexto de governança para sessões sem instrução
4. A IA não gera rastreabilidade automática do próprio uso (qual prompt, qual versão, qual contexto estava ativo)

---

## Reflexão Final

### Os limites da IA como ferramenta auditável e o papel humano na governança

A simulação realizada neste trabalho evidencia uma tensão central no uso de IA generativa em contextos de alta criticidade: a IA é extraordinariamente eficiente em produzir código tecnicamente correto e, ao mesmo tempo, completamente incapaz de garantir que esse código implementa a intenção correta.

No caso da MedFlow, o sistema de prontuário eletrônico opera sobre vidas reais. Uma função de alerta de prescrição que calcula o intervalo errado — por 2 horas, por 6 horas, por uma condição clínica específica que a IA não conhece — passa em todos os testes técnicos, é aprovada no code review de qualidade de código, atravessa a pipeline de CI/CD e chega à produção validada. O sistema não está com bug. O bug é semântico: ele faz exatamente o que foi escrito, mas o que foi escrito não é o que deveria ter sido.

Esse é o risco mais sofisticado do uso de IA no desenvolvimento de software crítico: não é o risco óbvio de código mal escrito, mas o risco sutil de código bem escrito que implementa a coisa errada. A IA generativa é fluente em código. Ela não é fluente em protocolos clínicos brasileiros, em particularidades regulatórias da ANVISA, em decisões de consenso médico que nunca foram documentadas em forma que um modelo de linguagem possa processar.

A governança de IA, nesse contexto, não é uma camada burocrática sobreposta ao desenvolvimento. É a única estrutura capaz de fechar o gap entre o que o código faz e o que ele deveria fazer. As cinco regras implementadas neste trabalho — spec formal em Gherkin, validação por especialista, ADR para decisões arquiteturais, proibição de dados reais, testes obrigatórios — não são controles de qualidade de código. São controles de qualidade semântica: mecanismos que garantem que o desenvolvedor, ao entregar uma feature, entregou a feature certa.

A Etapa 3 revelou também um fenômeno que nenhuma política de prompt consegue resolver: a ferramenta tem comportamento próprio, independente da instrução recebida. O Copilot acessou o workspace e aplicou parcialmente as regras de governança mesmo no Cenário B, onde a instrução era vazia. Isso não é necessariamente ruim — mas demonstra que a governança não pode ser reduzida ao que o desenvolvedor escreve no prompt. Ela precisa estar incorporada no ambiente: nos arquivos do repositório, nos hooks do pipeline, nos templates de PR, nos checklists do Jira.

O papel humano na governança de IA é insubstituível em pelo menos três dimensões. A primeira é a validação semântica de domínio: apenas um especialista clínico pode confirmar que a regra de 24 horas é correta para aquela especialidade, aquele medicamento e aquele perfil de paciente. Nenhuma ferramenta de IA tem esse conhecimento de forma confiável. A segunda é a responsabilidade ética e regulatória: quando uma regra clínica está errada e um paciente é prejudicado, a accountability não recai sobre a IA — recai sobre o desenvolvedor que aprovou o código, o tech lead que o revisou e a empresa que o colocou em produção. A terceira é a manutenção da governança em si: as regras precisam ser revisadas, ajustadas e melhoradas à medida que as ferramentas evoluem e os padrões de risco mudam. Esse é um trabalho de julgamento humano contínuo.

A conclusão deste trabalho não é que IA é perigosa no desenvolvimento de software crítico. É que IA sem governança o é. Com as estruturas certas — técnicas, processuais e culturais —, ela pode acelerar a entrega sem comprometer a segurança. Mas a responsabilidade por essas estruturas é, e sempre será, humana.

---

## Referências

- ISACA. *COBIT 2019 Framework: Introduction and Methodology*. Rolling Meadows: ISACA, 2018.
- ISO/IEC 27001:2022 — Information security, cybersecurity and privacy protection.
- ISO/IEC 42001:2023 — Artificial intelligence — Management system.
- NIST. *AI Risk Management Framework (AI RMF 1.0)*. Gaithersburg: NIST, 2023.
- BRASIL. Lei n.º 13.709/2018 — Lei Geral de Proteção de Dados Pessoais (LGPD).
- Conselho Federal de Medicina (CFM). Resolução CFM n.º 1.821/2007 — Prontuário eletrônico do paciente.
