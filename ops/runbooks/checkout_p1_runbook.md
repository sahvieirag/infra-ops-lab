# Runbook Operacional — Incidente P1 Checkout (v1.0)

> **Última revisão:** 2024-06-15

## Procedimento Atual
1. Conferir alertas no painel e verificar se há ocorrência de erro HTTP 503.
2. Notificar o time de infraestrutura no grupo de operações.
3. Solicitar checagem manual de consumo de memória dos pods no Kubernetes.
4. Responder cada chamado de Field perguntando se a rede local do CD está operando.
5. Enviar um resumo ao final do turno.

## Pontos de Atenção
- Ainda não existe correlação automática entre alertas de `freight-label-svc`/ERP e chamados de expedição nos CDs.
- Critérios para acionamento físico de técnico em campo dependem de triagem manual.
- Validações de probes, limites de memória e HPA não fazem parte do checklist de encerramento.
