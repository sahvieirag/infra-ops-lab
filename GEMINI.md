# GEMINI.md — Memória Compartilhada de Operações & Infraestrutura

> Este arquivo versiona aprendizados operacionais do time (Memória Semântica & Episódica) para que humanos e agentes não repitam incidentes anteriores.

## Memória Semântica (Arquitetura & Padrões)
- Região padrão de produção: `southamerica-east1` (São Paulo).
- Serviço crítico de receita: `checkout-api` (GKE) integrado ao gateway de frete/etiquetas (`freight-label-svc`).
- Política de segurança: zero exposição pública (`0.0.0.0/0`) em portas administrativas (`22`, `3389`, `5432`) e zero segredos hardcoded em código ou Terraform.

## Memória Episódica (Incidentes & Lições Aprendidas)
- *(Adicione aqui causas raiz, decisões arquiteturais e prevenções após resolver incidentes.)*
