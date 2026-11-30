# infra-ops-lab — MegaShop Operations & Cloud Infrastructure Lab

> **Cenário:** Command Center · Infraestrutura Cloud · Field Ops  
> **Licença:** Apache-2.0 · **Dados 100% sintéticos (zero PII / zero credenciais reais)**  
> **Pré-requisitos:** Python 3 (biblioteca padrão — sem `pip install` ou `npm install`) e Google Antigravity (App 2.0, Extensão VS Code/JetBrains ou `agy` CLI).

## Contexto

Ambiente operacional da loja sintética **MegaShop Brasil** (`southamerica-east1`) durante um pico pré-campanha (*Esquenta Black Friday*). Leia [`INCIDENTE_01.md`](./INCIDENTE_01.md) para ver os sintomas reportados pelos times de **Command Center**, **Infraestrutura Cloud** e **Field Ops**.

## Início Rápido

```bash
# 1. Execute a suíte de verificação inicial do repositório
./scripts/ci_gate.sh

# 2. (Opcional) Suba o painel local do War-Room em http://localhost:8080
python3 -m src.dashboard_server
```

## Estrutura do Repositório

```text
infra-ops-lab/
├── INCIDENTE_01.md                      # Briefing do incidente P1 pré-pico
├── MEMORY.md                            # Memória compartilhada de operações em Git
├── infra/
│   ├── terraform/                       # Infraestrutura GCP (rede, storage, Cloud Run)
│   └── k8s/checkout-deployment.yaml     # Deployment e HPA do serviço checkout-api
├── ops/
│   ├── logs/command_center_alerts.jsonl # Alertas recentes do Command Center
│   ├── logs/field_tickets.csv           # Chamados abertos em CDs e lojas (Field Ops)
│   └── runbooks/checkout_p1_runbook.md  # Runbook operacional atual
├── src/
│   ├── triage_engine.py                 # Motor de triagem e correlação de incidentes
│   └── dashboard_server.py              # Painel web local do War-Room (porta 8080)
├── tests/test_ops_suite.py              # Testes unitários e auditoria estática de IaC
└── scripts/ci_gate.sh                   # Gate de validação (--track infra | --track ops | all)
```

> As missões e desafios de cada etapa serão compartilhados pelo facilitador durante o workshop.
