#!/usr/bin/env bash
# Exit-0 CI Gate — Workshop Antigravity (Command Center · Infra Cloud · Field)
# Uso:
#   ./scripts/ci_gate.sh                -> roda TODAS as validações (Infra + Ops + Secrets)
#   ./scripts/ci_gate.sh --track infra  -> roda validações da Trilha A (Infraestrutura Cloud)
#   ./scripts/ci_gate.sh --track ops    -> roda validações das Trilhas B/C (Command Center & Field)

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

TRACK="all"
if [[ "${1:-}" == "--track" && -n "${2:-}" ]]; then
  TRACK="$2"
fi

echo "============================================================"
echo "  MegaShop Exit-0 CI Gate  |  Track: ${TRACK}"
echo "============================================================"

# 1. Verificação rápida de sintaxe Python
echo "[1/3] Checando sintaxe Python..."
python3 -m py_compile src/triage_engine.py src/dashboard_server.py tests/test_ops_suite.py

# 2. Scan simples de segredos hardcoded
echo "[2/3] Checando segredos hardcoded no repositório..."
if grep -rn "EXAMPLE_INSECURE_HARDCODED_KEY" infra/ src/ >/dev/null 2>&1; then
  echo "  [FAIL] Chave sensivel hardcoded encontrada em infra/ ou src/!"
  if [[ "$TRACK" == "infra" || "$TRACK" == "all" ]]; then
    SECRET_FAIL=1
  else
    echo "  [INFO] (Aviso informativo no track 'ops' — sera corrigido no track 'infra'.)"
    SECRET_FAIL=0
  fi
else
  echo "  [PASS] Nenhum segredo hardcoded encontrado."
  SECRET_FAIL=0
fi

# 3. Testes unitários & auditoria estática de IaC
echo "[3/3] Executando suite de testes (${TRACK})..."
case "$TRACK" in
  infra)
    python3 -m unittest tests.test_ops_suite.TestInfraSecurityAndResilience -v
    ;;
  ops)
    python3 -m unittest tests.test_ops_suite.TestOpsTriageEngine -v
    ;;
  all)
    python3 -m unittest tests.test_ops_suite -v
    ;;
  *)
    echo "Uso inválido. Use: --track infra | --track ops | (sem argumentos para tudo)"
    exit 2
    ;;
esac

if [[ "${SECRET_FAIL}" -ne 0 ]]; then
  echo "============================================================"
  echo "  CI GATE FALHOU (exit 1) — Corrija os segredos hardcoded!"
  echo "============================================================"
  exit 1
fi

echo "============================================================"
echo "  CI GATE APROVADO (exit 0) — Pronto para o pico das 20h!"
echo "============================================================"
exit 0
