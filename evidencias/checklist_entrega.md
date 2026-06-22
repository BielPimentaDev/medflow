# Checklist de Entrega — TF_GovernancaTI_GabrielPimenta.zip

## Estrutura exigida pelo enunciado

```
TF_GovernancaTI_GabrielPimenta.zip
├── relatorio.pdf                       ← ⚠️ MANUAL: compilar e exportar como PDF
├── evidencias/
│   ├── cenario_A_prints.pdf            ← ⚠️ MANUAL: prints/export da sessão Copilot A
│   ├── cenario_B_prints.pdf            ← ⚠️ MANUAL: prints/export da sessão Copilot B
│   ├── A/
│   │   ├── prompt_tarefa_A.md          ← ✅ existe
│   │   └── resposta_tarefa_A.md        ← ✅ existe
│   ├── B/
│   │   ├── prompt_tarefa_B.md          ← ✅ existe
│   │   └── resposta_tarefa_B.md        ← ✅ existe
│   └── etapa4_analise_critica.md       ← ✅ existe
└── codigo/
    ├── antes/
    │   └── prescription_alert.py       ← ✅ existe
    └── depois/
        ├── prescription_alert_A.py     ← ✅ existe (depois/A/prescription_alert_A.py)
        ├── test_prescription_alert_A.py ← ✅ existe (depois/A/test_prescription_alert_A.py)
        └── prescription_alert_B.py     ← ✅ existe (depois/prescription_alert_B.py)
```

---

## Checklist de status

### Relatório principal (relatorio.pdf)

O relatório deve ter entre **2.000 e 4.000 palavras** (excluindo apêndices), com seções numeradas:

- [ ] **Etapa 1** — Cenário corporativo (empresa, time, problema, vulnerabilidade, stakeholders)
  - Fonte: `medflow_etapas1e2.pdf`, páginas 2–4
- [ ] **Etapa 2** — Regras de governança REG-01 a REG-05 com framework, justificativa e verificação
  - Fonte: `medflow_etapas1e2.pdf`, páginas 5–8
- [ ] **Etapa 3** — Simulação prática (Cenários A e B)
  - Fonte: `evidencias/A/resposta_tarefa_A.md` + `evidencias/B/resposta_tarefa_B.md`
  - Incluir: prompts usados, respostas obtidas, artefatos gerados, anomalia do workspace
- [ ] **Etapa 4** — Análise crítica e auditoria (5 questões obrigatórias)
  - Fonte: `evidencias/etapa4_analise_critica.md`
- [ ] **Reflexão final** (≥300 palavras sobre limites da IA e papel humano)
  - Fonte: seção 4.6 de `evidencias/etapa4_analise_critica.md`
- [ ] Documentação dos prompts utilizados com IA para construir o cenário (Etapa 1, nota ao final)

### Evidências da simulação

- [ ] `cenario_A_prints.pdf` — exportar conversa do Copilot (Cenário A)
  - Se não tiver o histórico: use os arquivos `evidencias/A/*.md` como exportação em texto (aceito pelo enunciado como "TXT")
- [ ] `cenario_B_prints.pdf` — exportar conversa do Copilot (Cenário B)
  - Se não tiver o histórico: use os arquivos `evidencias/B/*.md`

### Código

- [ ] `antes/prescription_alert.py` — código original ✅
- [ ] `depois/prescription_alert_A.py` — copiar de `depois/A/prescription_alert_A.py` ✅
- [ ] `depois/test_prescription_alert_A.py` — copiar de `depois/A/test_prescription_alert_A.py` ✅
- [ ] `depois/prescription_alert_B.py` — copiar de `depois/prescription_alert_B.py` ✅

---

## Como montar o ZIP (Windows PowerShell)

```powershell
# 1. Criar pasta de entrega
New-Item -ItemType Directory -Path "$env:USERPROFILE\Desktop\TF_GovernancaTI_GabrielPimenta"

# 2. Copiar estrutura (após compilar o relatorio.pdf)
$base = "C:\Users\Gabriel\uff\medflow_project"
$dest = "$env:USERPROFILE\Desktop\TF_GovernancaTI_GabrielPimenta"

# Evidências
Copy-Item "$base\evidencias" "$dest\evidencias" -Recurse

# Código
New-Item -ItemType Directory -Path "$dest\codigo\antes"
New-Item -ItemType Directory -Path "$dest\codigo\depois"
Copy-Item "$base\antes\prescription_alert.py" "$dest\codigo\antes\"
Copy-Item "$base\depois\A\prescription_alert_A.py" "$dest\codigo\depois\"
Copy-Item "$base\depois\A\test_prescription_alert_A.py" "$dest\codigo\depois\"
Copy-Item "$base\depois\prescription_alert_B.py" "$dest\codigo\depois\"

# 3. Adicionar relatorio.pdf manualmente em $dest\relatorio.pdf

# 4. Compactar
Compress-Archive -Path "$dest\*" -DestinationPath "$env:USERPROFILE\Desktop\TF_GovernancaTI_GabrielPimenta.zip"
```

---

## Alternativa: usar link do GitHub no lugar da pasta codigo/

Se preferir, inclua no relatório o link público deste repositório no GitHub.
Nesse caso, a pasta `codigo/` no ZIP pode ser substituída pelo link.

Para publicar:
1. Criar repositório público no GitHub com nome `medflow-governanca-ia`
2. Fazer push da pasta `medflow_project/`
3. Incluir o link no relatório: `https://github.com/[seu-usuario]/medflow-governanca-ia`
