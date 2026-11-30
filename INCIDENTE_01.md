# INCIDENTE_01 — Crise Pré-Pico de Campanha (Esquenta Black Friday)

- **ID:** `INC-2026-1130-P1`
- **Severidade:** `P1 (Crítico — Impacto em Receita & Operação de CDs)`
- **Ambiente (Sintético):** `MegaShop Brasil (Produção — southamerica-east1)`
- **Horário de Abertura:** `18:42 BRT` (pico promocional previsto para `20:00 BRT`)
- **Times Acionados:** Command Center · Infraestrutura Cloud · Field Ops

---

## Sintomas Reportados

1. **Command Center:** Alertas de erro `503 Service Unavailable` no serviço `checkout-api` (taxa de erro saltou de `0,2%` para `14,8%`) e reinícios recorrentes de pods (`OOMKilled`) no cluster GKE. O painel local do War-Room também apresenta inconsistências na contagem de P1 e erro ao gerar o resumo executivo.
2. **Infraestrutura Cloud:** A auditoria pré-campanha sinalizou não-conformidades de segurança e capacidade nos arquivos em `infra/terraform/` e `infra/k8s/checkout-deployment.yaml` que precisam ser corrigidas antes do pico das 20h.
3. **Field Ops:** Nas últimas 2 horas, 12 chamados foram abertos em Centros de Distribuição (`CD-SP-01`, `CD-MG-02`, `CD-RJ-01`, `CD-PR-01`) e lojas físicas relatando falhas em impressoras, coletores e PDVs. O time precisa distinguir rapidamente **quais chamados exigem deslocamento físico de técnico** e **quais são efeito cascata de falhas na nuvem**.

---

## Critérios para Encerrar a Crise Antes das 20h

1. Correlacionar eventos em `ops/logs/command_center_alerts.jsonl` e `ops/logs/field_tickets.csv`.
2. Corrigir o motor de triagem (`src/triage_engine.py`) e o painel War-Room (`src/dashboard_server.py`).
3. Corrigir as falhas de segurança e escalabilidade em `infra/terraform/` e `infra/k8s/checkout-deployment.yaml`.
4. Garantir aprovação completa (`exit 0`) no gate `./scripts/ci_gate.sh` e registrar lições aprendidas em `MEMORY.md`.
