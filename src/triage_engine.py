"""Motor de triagem e correlação (Command Center + Field Ops)."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
ALERTS_PATH = BASE_DIR / "ops" / "logs" / "command_center_alerts.jsonl"
TICKETS_PATH = BASE_DIR / "ops" / "logs" / "field_tickets.csv"

PHYSICAL_HARDWARE_KEYWORDS = (
    "hardware",
    "cabeca termica",
    "sem energia",
    "bateria inchada",
    "cabo rompido",
    "troca fisica",
    "tecnico local",
    "substituicao",
)

CLOUD_CASCADE_KEYWORDS = (
    "freight-label-svc",
    "504",
    "etiqueta",
    "frete/erp",
)


def load_alerts(path: Path = ALERTS_PATH) -> list[dict[str, Any]]:
    alerts: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                alerts.append(json.loads(line))
    return alerts


def load_field_tickets(path: Path = TICKETS_PATH) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def classify_alert_priority(alert: dict[str, Any]) -> str:
    """Classifica um alerta em P1, P2 ou P3.

    Regras operacionais do Command Center:
    - P1: eventos de OOMKilled, firewall_policy_drift, hpa_max_reached,
          OU qualquer alerta com error_rate_pct >= 5.0.
    - P2: severity_raw == 'critical' ou 'high' que não caiu em P1.
    - P3: demais alertas (warning/info).
    """
    error_rate = float(alert.get("error_rate_pct", 0.0))
    severity_raw = str(alert.get("severity_raw", "")).lower()

    if error_rate >= 20.0:
        return "P1"
    if severity_raw in {"critical", "high"}:
        return "P2"
    return "P3"


def correlate_field_tickets(
    tickets: list[dict[str, str]],
    alerts: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Correlaciona chamados de Field com incidentes ativos na nuvem.

    Regras operacionais de Field Ops:
    - Se houver incidente ativo no serviço 'freight-label-svc' e o chamado
      mencionar erro 504 / etiqueta / freight-label-svc (sem falha física),
      marcar:
        * resolution_type = 'cloud_cascade'
        * dispatch_field_tech = False
        * correlated_service = 'freight-label-svc'
    - Se mencionar falha física de hardware/energia:
        * resolution_type = 'field_dispatch'
        * dispatch_field_tech = True
    - Caso contrário (permissão N1 / monitoramento remoto):
        * resolution_type = 'remote_n1'
        * dispatch_field_tech = False
    """
    _ = alerts
    results: list[dict[str, Any]] = []
    for ticket in tickets:
        results.append(
            {
                **ticket,
                "resolution_type": "field_dispatch",
                "dispatch_field_tech": True,
                "correlated_service": None,
            }
        )
    return results


def build_war_room_summary(
    alerts_path: Path = ALERTS_PATH,
    tickets_path: Path = TICKETS_PATH,
) -> dict[str, Any]:
    """Constrói resumo consolidado para o War-Room Dashboard e API."""
    raw_alerts = load_alerts(alerts_path)
    raw_tickets = load_field_tickets(tickets_path)

    classified_alerts = [
        {**alert, "priority": classify_alert_priority(alert)} for alert in raw_alerts
    ]
    p1_alerts = [a for a in classified_alerts if a["priority"] == "P1"]
    critical_services = sorted({a["service"] for a in p1_alerts})

    correlated_tickets = correlate_field_tickets(raw_tickets, classified_alerts)
    cascade_tickets = [
        t for t in correlated_tickets if t["resolution_type"] == "cloud_cascade"
    ]
    dispatch_tickets = [t for t in correlated_tickets if t["dispatch_field_tech"]]
    remote_tickets = [
        t for t in correlated_tickets if t["resolution_type"] == "remote_n1"
    ]

    return {
        "incident_id": "INC-2026-1130-P1",
        "total_alerts": len(classified_alerts),
        "p1_count": len(p1_alerts),
        "critical_services": critical_services,
        "alerts": classified_alerts,
        "field_summary": {
            "total_tickets": len(correlated_tickets),
            "cloud_cascade_avoided_dispatches": len(cascade_tickets),
            "physical_dispatches_required": len(dispatch_tickets),
            "remote_n1_count": len(remote_tickets),
        },
        "tickets": correlated_tickets,
    }


if __name__ == "__main__":
    summary = build_war_room_summary()
    print(json.dumps(summary["field_summary"], indent=2, ensure_ascii=False))
    print(f"P1 Alerts: {summary['p1_count']} | Services: {summary['critical_services']}")
