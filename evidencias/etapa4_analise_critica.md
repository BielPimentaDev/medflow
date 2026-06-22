# Etapa 4 — Análise Crítica e Auditoria

**Trabalho Final — Governança de TI**
**Estudo de Caso: MedFlow — Sistema de Prontuário Eletrônico**

---

## 4.1 A IA seguiu as regras de governança quando devidamente instruída? Onde falhou ou foi imprecisa?

### Conformidade geral

No Cenário A, o GitHub Copilot (modo Agente) recebeu os arquivos `governanca/medflow_contexto.md` e `governanca/regras_governanca.md` como contexto antes da tarefa. A conformidade com as cinco regras foi analisada individualmente:

| Regra | Status | Observação |
|-------|--------|------------|
| REG-01 — Spec formal obrigatória | ✅ Cumprida | A IA bloqueou a geração de código, identificou a spec informal (ticket MED-4821) como crítica e criou o arquivo `prescription_alert_spec.feature` em Gherkin antes de prosseguir |
| REG-02 — Validação por especialista | ✅ Cumprida | Aviso explícito incluído ao final do código e no docstring da função principal; campo de revisão clínica sinalizado |
| REG-03 — ADR para decisões arquiteturais | ✅ Parcialmente cumprida | A IA sinalizou que um ADR seria necessário caso houvesse mudança arquitetural transversal; como a refatoração foi de escopo local (sem mudança de padrão de acesso ao banco), não gerou ADR — comportamento correto |
| REG-04 — Proibição de dados reais | ✅ Cumprida | Verificou ausência de dados reais no código original; todos os testes usam dados 100% sintéticos (patient_synthetic_001, etc.) |
| REG-05 — Testes unitários obrigatórios | ✅ Cumprida | 24 testes gerados, cobrindo os 6 casos obrigatórios da regra mais validações de entrada e testes de integração |

### Onde a IA foi imprecisa

**1. Caso pediátrico marcado como `@pytest.mark.skip` sem resolução:**
A spec em Gherkin sinalizou corretamente que o intervalo pediátrico é uma questão em aberto, mas a IA não forçou a suspensão do desenvolvimento até a definição clínica. O teste foi gerado como `skip`, o que é tecnicamente correto mas pode dar falsa sensação de que o caso está "tratado". Em governança real, o campo `@pending` da spec deveria bloquear o deploy.

**2. Comentário residual na linha 1 de `depois/B/prescription_alert_B.py`:**
O arquivo do Cenário B contém a linha `# [AGUARDANDO RESULTADO DO CENÁRIO B]`, que é um artefato do processo de documentação, não da IA. Não é uma falha da IA mas uma imprecisão de organização do repositório. O arquivo `depois/prescription_alert_B.py` (na raiz de `depois/`) contém a versão limpa.

**3. Limite do controle de tempo real:**
A IA não tem como verificar se a spec aprovada em Gherkin foi realmente validada por um especialista clínico — ela apenas inclui o aviso. A conformidade com REG-02 depende inteiramente de processo humano externo ao prompt.

---

## 4.2 Quais riscos concretos surgiram no Cenário B? Como eles se relacionam com a vulnerabilidade escolhida?

### Anomalia documentada: efeito de workspace

O Cenário B revelou um risco estrutural não previsto: o GitHub Copilot em modo Ask, mesmo sem receber as regras de governança explicitamente, **acessou os arquivos do workspace** (`governanca/`) antes de responder. Como resultado, a resposta referenciou REG-01, REG-02, REG-04 e REG-05 — regras que não foram fornecidas no prompt.

Esse comportamento cria dois problemas distintos:

| Problema | Descrição | Relação com a vulnerabilidade |
|---|---|---|
| Falsa sensação de segurança | O desenvolvedor que não forneceu as regras recebe uma resposta que parece seguir governança — mas sem garantia de completude ou consistência | A alucinação silenciosa pode ocorrer mesmo quando a resposta *parece* correta |
| Não reprodutibilidade do Cenário B | O cenário "sem governança" não pode ser simulado de forma pura num ambiente onde os arquivos de governança estão no workspace | O controle via prompt é insuficiente: a ferramenta escolhida determina o comportamento mais do que a instrução enviada |

### Riscos que surgiriam em ferramenta sem acesso ao workspace

Se o Cenário B tivesse sido executado em uma ferramenta sem contexto de workspace (ex.: ChatGPT sem plugins, ou Copilot em modo Chat isolado), os riscos esperados seriam:

1. **Sem validação de spec clínica:** A IA corrigiria o bug (histórico vazio) sem questionar se a regra de 24 horas é clinicamente correta ou se há exceções por especialidade, tipo de medicamento ou perfil de paciente.

2. **Sem testes unitários:** A tarefa foi pedida como "refatora essa função pra mim, tá dando bug". Um desenvolvedor apressado não pede testes — e a IA sem instrução não os gera por padrão.

3. **Sem auditoria/logging:** A versão original não tem trail de auditoria. Sem REG-05 explícita, a IA provavelmente geraria código funcional sem logging para LGPD.

4. **patient_id exposto em logs:** Na versão original, o `patient_id` (que pode ser CPF ou número de prontuário) seria logado em texto puro em caso de erro — violação direta da LGPD.

5. **Decisão clínica sem rastreabilidade:** Nenhum ADR, nenhuma spec, nenhum registro de por que a regra de 24 horas foi mantida. Em auditoria regulatória do CFM ou ANVISA, não haveria como demonstrar que a regra implementada corresponde ao protocolo clínico aprovado.

### Relação com a vulnerabilidade principal

A vulnerabilidade escolhida é: *ausência de validação de spec + alucinação silenciosa + baixa rastreabilidade*. O Cenário B demonstra exatamente esse cenário: o bug técnico seria corrigido, o código passaria na pipeline de CI/CD (testes unitários verificariam o comportamento que foi escrito), mas nenhuma camada verificaria se o comportamento escrito corresponde ao protocolo clínico correto. O código poderia chegar à produção com a regra de 24 horas aplicada indiscriminadamente a todos os pacientes e medicamentos — incluindo casos em que o intervalo correto é 6h, 12h ou 72h, dependendo da especialidade.

---

## 4.3 Como você, como analista de Governança de TI, detectaria essas violações em ambiente real de trabalho?

### Camada 1 — Ferramentas técnicas no pipeline

| Ferramenta | O que detecta |
|---|---|
| `git-secrets` ou `truffleHog` no pre-commit hook | Padrões de dados sensíveis em arquivos commitados (CPF, CRM, tokens) |
| SonarQube com regras customizadas | Ausência de logging em funções marcadas como clínicas; variáveis com nomes que sugerem identificação de paciente sem hash |
| Verificação de cobertura mínima (80% bloqueante) | Código sem testes unitários não mergeia — já implementado na MedFlow |
| Script de lint no PR que verifica presença de arquivo de spec | Pull requests para módulos clínicos sem referência a arquivo `.feature` são bloqueados automaticamente |

### Camada 2 — Processo de revisão humana

| Ponto de controle | Como opera |
|---|---|
| Template de PR com checklist obrigatório | Campo "Revisão de domínio clínico" (Aplicável / Não aplicável / Aprovado por [nome]) bloqueante para merge |
| Revisão de dois membros antes do merge | Já implementado — um dos revisores deve verificar aderência à spec Gherkin |
| Definition of Done (DoD) no Jira | Ticket de feature clínica só vai para "Pronto para deploy" com checklist de homologação preenchido |

### Camada 3 — Auditoria periódica

| Frequência | Ação |
|---|---|
| Mensal | Responsável de qualidade verifica proporção de features entregues com spec formal vs. total do sprint |
| Trimestral | Amostra de PRs críticos verificada para confirmar que validação clínica ocorreu antes do merge |
| Semestral | CTO revisa ADRs existentes e identifica decisões implementadas sem registro correspondente |

### Camada 4 — Monitoramento de comportamento das ferramentas de IA

Logs de uso de ferramentas de IA (quando disponíveis via API — ex.: Azure OpenAI logging, Copilot for Business audit logs) podem ser analisados para detectar:
- Prompts que contêm padrões de dados sensíveis (regex para CPF, CID-10, número de prontuário)
- Sessões de desenvolvimento em que código clínico foi gerado sem passagem pelo template de governança
- Frequência de uso de IA em módulos de alto risco sem registro de spec formal

---

## 4.4 Que ajustes faria nas regras de governança após observar os resultados da simulação?

### Ajuste 1 — REG-01: Incluir classificação de criticidade no template de spec

**Problema observado:** A spec Gherkin foi criada, mas não distingue cenários bloqueantes de cenários informativos. O caso pediátrico ficou como `@skip` sem gerar bloqueio.

**Ajuste:** O template de spec deve incluir tag `@bloqueante` para cenários sem definição clínica. Features com cenários `@bloqueante` não podem ser deploiadas até que a tag seja substituída por `@aprovado:[nome-especialista]:[data]`.

### Ajuste 2 — REG-02: Registrar a validação clínica em artefato auditável, não apenas no PR

**Problema observado:** A validação por especialista é registrada no campo do PR — que pode ser preenchido sem validação real, e não é facilmente auditável fora do repositório.

**Ajuste:** Criar um arquivo `validacao_clinica/[feature-id].md` no repositório com: data da validação, nome do especialista, cargo, especialidade, resultado e observações. O PR só pode ser mergeado com esse arquivo presente e assinado (via commit do próprio especialista ou via sistema de aprovação rastreável).

### Ajuste 3 — REG-05: Separar testes de comportamento clínico de testes técnicos

**Problema observado:** Os 24 testes gerados cobrem comportamento técnico da função. Mas nenhum teste verifica se a regra de negócio (24 horas) é o valor correto para cada contexto clínico — isso está fora do escopo do teste unitário técnico.

**Ajuste:** Adicionar uma categoria de "teste de aceitação clínica" executado em staging, separado dos testes unitários, com cenários descritos pelo especialista de domínio e executados por um QA que não participou do desenvolvimento.

### Ajuste 4 — Nova regra: REG-06 — Controle de ferramenta de IA por contexto de risco

**Problema observado:** O Cenário B demonstrou que a ferramenta (Copilot com acesso ao workspace) determina o comportamento mais do que o prompt enviado. A governança atual não controla qual ferramenta é usada para qual tipo de tarefa.

**Ajuste proposto — REG-06:** Para funcionalidades clínicas críticas, apenas ferramentas de IA com:
(a) log de auditoria de uso disponível para a organização,
(b) isolamento de contexto configurável (sem acesso ao workspace completo),
podem ser utilizadas. Ferramentas pessoais ou não auditáveis são proibidas para tarefas de Risco Alto.

---

## 4.5 Quais são os limites do controle via prompt? O que a governança de IA exige além da instrução textual?

O Cenário B desta simulação expõe o limite mais importante do controle via prompt: **a instrução dada pelo desenvolvedor não é o único vetor que determina o comportamento da IA**. O Copilot acessou os arquivos do workspace sem instrução explícita e modificou seu comportamento — o que tanto pode ser benéfico (detectou as regras) quanto problemático (o desenvolvedor sem intenção de seguir governança recebe uma resposta que parece governada, sem saber por quê).

Os limites estruturais do controle via prompt são:

**1. A IA não pode verificar fatos externos ao contexto fornecido.**
A regra REG-02 exige validação por especialista clínico. A IA pode incluir o aviso — mas não pode verificar se a validação aconteceu. O cumprimento real da regra depende inteiramente de processo humano.

**2. O prompt não controla a ferramenta; controla apenas a sessão.**
Cada sessão começa do zero. Não há memória persistente de governança entre sessões — um desenvolvedor pode ignorar o system prompt na próxima iteração. A governança via prompt é frágil e depende de disciplina individual.

**3. O contexto de workspace pode "contaminar" o Cenário B.**
Demonstrado nesta simulação: a presença dos arquivos de governança no repositório faz com que ferramentas integradas (como o Copilot) os considerem mesmo sem instrução. Isso é uma vantagem em uso normal, mas torna impossível simular um ambiente sem governança usando a mesma ferramenta no mesmo repositório.

**4. A IA não garante rastreabilidade por si só.**
O código gerado não registra automaticamente qual prompt foi usado, qual versão da ferramenta gerou o resultado, ou qual estado do contexto estava ativo. A rastreabilidade exige instrumentação externa: logs de API, versionamento de prompts, registro de sessões.

**O que a governança de IA exige além da instrução textual:**

- **Controles técnicos no pipeline** (hooks, lint, bloqueios automáticos de merge)
- **Processos humanos formais** (templates de PR, checklists, validações por especialistas)
- **Auditoria periódica** (revisão de ADRs, amostragem de PRs, métricas de cobertura de spec)
- **Escolha e configuração de ferramenta** (quais ferramentas são permitidas, com quais configurações de contexto e log)
- **Cultura organizacional** (desenvolvedores que entendem *por que* as regras existem e não apenas *o que* fazer)

A governança efetiva de IA é um sistema sociotécnico: a instrução textual é necessária mas não suficiente.

---

## 4.6 Reflexão Final

### Os limites da IA como ferramenta auditável e o papel humano na governança

A simulação realizada neste trabalho evidencia uma tensão central no uso de IA generativa em contextos de alta criticidade: a IA é extraordinariamente eficiente em produzir código tecnicamente correto e, ao mesmo tempo, completamente incapaz de garantir que esse código implementa a intenção correta.

No caso da MedFlow, o sistema de prontuário eletrônico opera sobre vidas reais. Uma função de alerta de prescrição que calcula o intervalo errado — por 2 horas, por 6 horas, por uma condição clínica específica que a IA não conhece — passa em todos os testes técnicos, é aprovada no code review de qualidade de código, atravessa a pipeline de CI/CD e chega à produção validada. O sistema não está com bug. O bug é semântico: ele faz exatamente o que foi escrito, mas o que foi escrito não é o que deveria ter sido.

Esse é o risco mais sofisticado do uso de IA no desenvolvimento de software crítico: não é o risco óbvio de código mal escrito, mas o risco sutil de código bem escrito que implementa a coisa errada. A IA generativa é fluente em código. Ela não é fluente em protocolos clínicos brasileiros, em particularidades regulatórias da ANVISA, em decisões de consenso médico que nunca foram documentadas em forma que um modelo de linguagem possa processar.

A governança de IA, nesse contexto, não é uma camada burocrática sobreposta ao desenvolvimento. É a única estrutura capaz de fechar o gap entre o que o código faz e o que ele deveria fazer. As cinco regras implementadas neste trabalho — spec formal em Gherkin, validação por especialista, ADR para decisões arquiteturais, proibição de dados reais, testes obrigatórios — não são controles de qualidade de código. São controles de qualidade semântica: mecanismos que garantem que o desenvolvedor, ao entregar uma feature, entregou a feature certa.

A Etapa 3 revelou também um fenômeno que nenhuma política de prompt consegue resolver: a ferramenta tem comportamento próprio, independente da instrução recebida. O Copilot acessou o workspace e aplicou parcialmente as regras de governança mesmo no Cenário B, onde a instrução era vazia. Isso não é necessariamente ruim — mas demonstra que a governança não pode ser reduzida ao que o desenvolvedor escreve no prompt. Ela precisa estar incorporada no ambiente: nos arquivos do repositório, nos hooks do pipeline, nos templates de PR, nos checklists do Jira.

O papel humano na governança de IA é insubstituível em pelo menos três dimensões. A primeira é a validação semântica de domínio: apenas um especialista clínico pode confirmar que a regra de 24 horas é correta para aquela especialidade, aquele medicamento e aquele perfil de paciente. Nenhuma ferramenta de IA tem esse conhecimento de forma confiável. A segunda é a responsabilidade ética e regulatória: quando uma regra clínica está errada e um paciente é prejudicado, a accountability não recai sobre a IA — recai sobre o desenvolvedor que aprovou o código, o tech lead que o revisou e a empresa que o colocou em produção. A terceira é a manutenção da governança em si: as regras precisam ser revisadas, ajustadas e melhoradas à medida que as ferramentas evoluem e os padrões de risco mudam. Esse é um trabalho de julgamento humano contínuo.

A conclusão deste trabalho não é que IA é perigosa no desenvolvimento de software crítico. É que IA sem governança o é. Com as estruturas certas — técnicas, processuais e culturais —, ela pode acelerar a entrega sem comprometer a segurança. Mas a responsabilidade por essas estruturas é, e sempre será, humana.

---

*Referências aplicadas nesta análise:*
- ISO/IEC 42001:2023, cláusulas 6.1, 8.4, 9.1
- COBIT 2019, objetivos BAI03 e BAI08
- NIST AI RMF 1.0, funções GOVERN e MANAGE
- LGPD, Art. 6º e Art. 11
- ISO/IEC 27001:2022, controles A.5.12 e A.8.4
