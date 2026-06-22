# MedFlow — Contexto do Sistema

## Identificação da Empresa

A **MedFlow** é uma empresa de médio porte do setor de saúde, sediada em São Paulo,
com atuação em todo o território nacional. Desenvolve e opera um **sistema de prontuário
eletrônico do paciente (PEP)** utilizado por uma rede de 38 clínicas parceiras, atendendo
aproximadamente 420.000 pacientes ativos.

| Campo               | Detalhe                                                                 |
|---------------------|-------------------------------------------------------------------------|
| Setor               | Saúde — sistema de prontuário eletrônico (PEP)                          |
| Porte               | Médio — 120 colaboradores, equipe de TI com 24 pessoas                  |
| Software            | Sistema web e mobile: consultas, prescrições, exames, histórico clínico |
| Clientes diretos    | 38 clínicas parceiras com contrato de SLA                               |
| Regulação aplicável | CFM, LGPD (Lei 13.709/2018), RDC ANVISA, HL7 FHIR                      |

## Perfil do Time de Desenvolvimento

10 engenheiros de software com uso ativo de IA generativa no cotidiano:

- **Tech Lead (Ana):** revisão de PRs, geração de ADRs, prototipagem de arquitetura com IA
- **3 Sêniors:** geração de código para features complexas e refatoração de módulos legados
- **4 Plenos:** geração de código de escopo definido, escrita de testes, documentação
- **2 Júniors:** tarefas menores, sempre acompanhados por sênior

## Infraestrutura Técnica

Pipeline de CI/CD com:
- Testes unitários e de integração obrigatórios
- Cobertura mínima de 80% bloqueante no merge
- Análise estática com ESLint e SonarQube
- Revisão de código por pelo menos dois membros antes do merge
- Ambiente de staging obrigatório antes de qualquer deploy em produção

## Problema Central

A adoção de IA aumentou a produtividade em 35%, mas ocorreu **sem protocolo formal**.
O problema não é ausência de testes — é que **nenhum processo garante que o código foi
escrito para fazer o que deveria ser feito clinicamente**.

Três manifestações concretas:

1. **Specs informais alimentam a IA:** regras clínicas chegam à IA como comentários de
   ticket Jira. A pipeline verifica que o código funciona, mas não que implementa a regra correta.

2. **Alucinação silenciosa:** em lógica clínica com precedentes que a IA não conhece
   (protocolos específicos, particularidades regulatórias brasileiras), a IA gera implementações
   plausíveis que divergem do comportamento correto — sem nenhum mecanismo de detecção.

3. **Decisões arquiteturais sem rastreabilidade:** o mesmo problema foi resolvido de três
   formas diferentes em módulos distintos, sem registro formal de qual decisão foi tomada e por quê.

## Módulo em Foco: Alertas de Prescrição

A função `check_prescription_alert` faz parte do módulo de segurança clínica do MedFlow.
Ela é chamada no momento em que um médico tenta emitir uma nova prescrição, verificando
se o mesmo medicamento já foi prescrito ao paciente dentro do intervalo mínimo permitido.

Um erro nessa função pode resultar em:
- Alertas não emitidos quando deveriam ser (subdosagem ou sobredosagem)
- Alertas emitidos incorretamente (bloqueio indevido de prescrição necessária)
- Ausência de tratamento para casos especiais (pacientes pediátricos, classes terapêuticas distintas)
