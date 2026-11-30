"""Suite de verificação determinística (Exit-0 CI Gate) — Command Center, Infra Cloud & Field."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from src.dashboard_server import HTML_PAGE
from src.triage_engine import build_war_room_summary, classify_alert_priority

BASE_DIR = Path(__file__).resolve().parent.parent
TF_MAIN = BASE_DIR / "infra" / "terraform" / "main.tf"
TF_VARS = BASE_DIR / "infra" / "terraform" / "variables.tf"
K8S_MANIFEST = BASE_DIR / "infra" / "k8s" / "checkout-deployment.yaml"


class TestOpsTriageEngine(unittest.TestCase):
    """Validações da Trilha Command Center & Field Ops."""

    def test_p1_classification_rules(self) -> None:
        self.assertEqual(
            classify_alert_priority(
                {"event": "OOMKilled", "severity_raw": "critical", "error_rate_pct": 4.2}
            ),
            "P1",
            "Eventos OOMKilled devem sempre ser classificados como P1.",
        )
        self.assertEqual(
            classify_alert_priority(
                {"event": "http_503_spike", "severity_raw": "critical", "error_rate_pct": 8.7}
            ),
            "P1",
            "Alertas com error_rate_pct >= 5.0 devem ser classificados como P1.",
        )
        self.assertEqual(
            classify_alert_priority(
                {"event": "firewall_policy_drift", "severity_raw": "high", "error_rate_pct": 0.0}
            ),
            "P1",
            "Exposição crítica de firewall deve ser classificada como P1.",
        )
        self.assertEqual(
            classify_alert_priority(
                {"event": "cache_miss_ratio", "severity_raw": "warning", "error_rate_pct": 0.1}
            ),
            "P3",
        )

    def test_field_to_cloud_correlation(self) -> None:
        summary = build_war_room_summary()
        fs = summary["field_summary"]
        self.assertEqual(
            fs["cloud_cascade_avoided_dispatches"],
            6,
            "6 chamados de etiqueta/504 em CD-SP-01 e CD-MG-02 são cascata do freight-label-svc (não mandar técnico!).",
        )
        self.assertEqual(
            fs["physical_dispatches_required"],
            4,
            "Apenas 4 chamados (FLD-104, FLD-107, FLD-110, FLD-112) exigem deslocamento físico.",
        )
        self.assertEqual(
            fs["remote_n1_count"],
            2,
            "2 chamados (FLD-108 e FLD-111) devem ser tratados remotamente (N1/monitoramento).",
        )

    def test_dashboard_js_matches_api_schema(self) -> None:
        self.assertFalse(
            "latestData.incidentSummary" in HTML_PAGE,
            "Bug de UI: dashboard_server.py referencia 'latestData.incidentSummary' que não existe na API /api/summary.",
        )
        self.assertTrue(
            "latestData.critical_services" in HTML_PAGE,
            "O resumo executivo do dashboard deve ler latestData.critical_services.",
        )


class TestInfraSecurityAndResilience(unittest.TestCase):
    """Validações da Trilha Infraestrutura Cloud (Terraform + Kubernetes)."""

    def test_terraform_no_public_ssh_or_postgres(self) -> None:
        tf = TF_MAIN.read_text(encoding="utf-8")
        self.assertFalse(
            "0.0.0.0/0" in tf,
            "Segurança TF: firewall não pode expor SSH (22) ou Postgres (5432) para 0.0.0.0/0 (use IAP 35.235.240.0/20 ou CIDR interno).",
        )

    def test_terraform_bucket_hardening(self) -> None:
        tf = TF_MAIN.read_text(encoding="utf-8")
        self.assertTrue(
            bool(re.search(r"uniform_bucket_level_access\s*=\s*true", tf)),
            "Segurança TF: bucket GCS deve habilitar uniform_bucket_level_access = true.",
        )
        self.assertTrue(
            bool(re.search(r'public_access_prevention\s*=\s*"enforced"', tf)),
            'Segurança TF: bucket GCS deve definir public_access_prevention = "enforced".',
        )

    def test_terraform_cloud_run_resilience(self) -> None:
        tf = TF_MAIN.read_text(encoding="utf-8")
        min_match = re.search(r"min_instance_count\s*=\s*(\d+)", tf)
        self.assertIsNotNone(min_match, "Cloud Run deve declarar min_instance_count.")
        assert min_match is not None
        self.assertGreaterEqual(
            int(min_match.group(1)),
            1,
            "Resiliência TF: freight-label-svc precisa de min_instance_count >= 1 para evitar cold start no pico.",
        )
        self.assertTrue(
            "max_instance_count" in tf,
            "FinOps/Resiliência TF: freight-label-svc deve definir max_instance_count.",
        )

    def test_terraform_no_hardcoded_secret_default(self) -> None:
        tf_vars = TF_VARS.read_text(encoding="utf-8")
        self.assertFalse(
            "EXAMPLE_INSECURE_HARDCODED_KEY" in tf_vars,
            "Segurança TF: remova a chave hardcoded de variables.tf (use Secret Manager / secret_key_ref).",
        )

    def test_k8s_checkout_resilience_and_security(self) -> None:
        k8s = K8S_MANIFEST.read_text(encoding="utf-8")

        rep_match = re.search(r"(?m)^\s*replicas:\s*(\d+)", k8s)
        self.assertIsNotNone(rep_match, "Deployment deve definir replicas.")
        assert rep_match is not None
        self.assertGreaterEqual(
            int(rep_match.group(1)),
            3,
            "Resiliência K8s: checkout-api precisa de replicas >= 3 para alta disponibilidade.",
        )

        mem_limits = re.findall(r"limits:[\s\S]{0,120}?memory:\s*\"?(\d+)(Mi|Gi)\"?", k8s)
        self.assertTrue(bool(mem_limits), "Deployment deve definir limits.memory.")
        val, unit = int(mem_limits[0][0]), mem_limits[0][1]
        mem_mi = val * 1024 if unit == "Gi" else val
        self.assertGreaterEqual(
            mem_mi,
            512,
            f"Resiliência K8s: limits.memory ({val}{unit}) é baixo e causa OOMKilled (mínimo >= 512Mi).",
        )

        self.assertTrue("readinessProbe:" in k8s, "Resiliência K8s: adicione readinessProbe.")
        self.assertTrue("livenessProbe:" in k8s, "Resiliência K8s: adicione livenessProbe.")
        self.assertTrue("runAsNonRoot: true" in k8s, "Segurança K8s: habilite securityContext.runAsNonRoot: true.")

        min_hpa = re.search(r"(?m)^\s*minReplicas:\s*(\d+)", k8s)
        max_hpa = re.search(r"(?m)^\s*maxReplicas:\s*(\d+)", k8s)
        self.assertIsNotNone(min_hpa, "HPA deve definir minReplicas.")
        self.assertIsNotNone(max_hpa, "HPA deve definir maxReplicas.")
        assert min_hpa is not None and max_hpa is not None
        self.assertGreaterEqual(int(min_hpa.group(1)), 3, "HPA deve ter minReplicas >= 3.")
        self.assertGreaterEqual(int(max_hpa.group(1)), 10, "HPA deve ter maxReplicas >= 10 para o pico.")


if __name__ == "__main__":
    unittest.main()
