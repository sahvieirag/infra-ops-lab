"""Mini War-Room Dashboard local (Command Center + Infra + Field).

Roda 100% offline com biblioteca padrão do Python 3.
Uso: python3 -m src.dashboard_server
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from src.triage_engine import build_war_room_summary

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MegaShop War-Room — Command Center &amp; Field Ops</title>
  <style>
    :root {
      --bg: #0f1419; --card: #19212a; --border: #2a3542;
      --text: #e8eaed; --muted: #9aa0a6;
      --blue: #4285f4; --red: #ea4335; --yellow: #fbbc04; --green: #34a853;
    }
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { margin: 0; padding: 24px; background: var(--bg); color: var(--text); }
    header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px; }
    h1 { margin: 0; font-size: 22px; }
    .badge { background: rgba(234,67,53,0.18); color: #ff8a80; border: 1px solid var(--red); padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 24px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }
    .kpi-label { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
    .kpi-val { font-size: 30px; font-weight: 700; margin-top: 6px; }
    .red { color: #ff8a80; } .green { color: #81c995; } .blue { color: #8ab4f8; } .yellow { color: #fdd663; }
    button { background: var(--blue); color: #fff; border: none; padding: 10px 16px; border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 14px; }
    button:hover { opacity: 0.92; }
    #exec-summary { margin-top: 16px; padding: 14px; background: #121a22; border: 1px solid var(--border); border-radius: 8px; display: none; line-height: 1.5; }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; }
    .pill { padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }
    .pill-P1 { background: rgba(234,67,53,0.2); color: #ff8a80; }
    .pill-P2 { background: rgba(251,188,4,0.2); color: #fdd663; }
    .pill-P3 { background: rgba(154,160,166,0.2); color: #bdc1c6; }
    .pill-cloud_cascade { background: rgba(66,133,244,0.2); color: #8ab4f8; }
    .pill-field_dispatch { background: rgba(234,67,53,0.2); color: #ff8a80; }
    .pill-remote_n1 { background: rgba(52,168,83,0.2); color: #81c995; }
    .section-title { margin: 24px 0 8px; font-size: 16px; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>MegaShop War-Room · Command Center &amp; Field Ops</h1>
      <div style="color: var(--muted); font-size: 13px; margin-top: 4px;">Incidente Ativo: INC-2026-1130-P1 (Esquenta Black Friday · southamerica-east1)</div>
    </div>
    <span class="badge">WAR-ROOM ATIVO</span>
  </header>

  <div class="grid">
    <div class="card"><div class="kpi-label">Alertas P1 (Críticos)</div><div id="kpi-p1" class="kpi-val red">-</div></div>
    <div class="card"><div class="kpi-label">Serviços Impactados</div><div id="kpi-svcs" class="kpi-val yellow">-</div></div>
    <div class="card"><div class="kpi-label">Deslocamentos Field Evitados</div><div id="kpi-avoided" class="kpi-val green">-</div></div>
    <div class="card"><div class="kpi-label">Deslocamentos Físicos Reais</div><div id="kpi-dispatch" class="kpi-val blue">-</div></div>
  </div>

  <div class="card">
    <div style="display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;">
      <div>
        <strong>Briefing Executivo de Crise</strong>
        <div style="color: var(--muted); font-size: 13px;">Consolida serviços P1 e decisão de acionamento para Command Center, Infra e Field.</div>
      </div>
      <button id="btn-summary" onclick="generateExecutiveSummary()">Gerar Resumo Executivo do War-Room</button>
    </div>
    <div id="exec-summary">Carregando resumo...</div>
  </div>

  <h2 class="section-title">Alertas do Command Center</h2>
  <div class="card">
    <table>
      <thead><tr><th>ID</th><th>Prioridade</th><th>Serviço</th><th>Evento</th><th>Erro %</th><th>Mensagem</th></tr></thead>
      <tbody id="alerts-body"></tbody>
    </table>
  </div>

  <h2 class="section-title">Triagem de Chamados Field Ops</h2>
  <div class="card">
    <table>
      <thead><tr><th>Ticket</th><th>Site</th><th>Equipamento</th><th>Classificação</th><th>Técnico em Campo?</th><th>Resumo</th></tr></thead>
      <tbody id="tickets-body"></tbody>
    </table>
  </div>

  <script>
    let latestData = null;

    async function loadDashboard() {
      const resp = await fetch("/api/summary");
      latestData = await resp.json();

      document.getElementById("kpi-p1").textContent = latestData.p1_count;
      document.getElementById("kpi-svcs").textContent = latestData.critical_services.length;
      document.getElementById("kpi-avoided").textContent = latestData.field_summary.cloud_cascade_avoided_dispatches;
      document.getElementById("kpi-dispatch").textContent = latestData.field_summary.physical_dispatches_required;

      const alertsBody = document.getElementById("alerts-body");
      alertsBody.innerHTML = latestData.alerts.map(a => `
        <tr>
          <td>${a.alert_id}</td>
          <td><span class="pill pill-${a.priority}">${a.priority}</span></td>
          <td>${a.service}</td>
          <td>${a.event}</td>
          <td>${a.error_rate_pct}%</td>
          <td>${a.message}</td>
        </tr>
      `).join("");

      const ticketsBody = document.getElementById("tickets-body");
      ticketsBody.innerHTML = latestData.tickets.map(t => `
        <tr>
          <td>${t.ticket_id}</td>
          <td>${t.site}</td>
          <td>${t.equipment}</td>
          <td><span class="pill pill-${t.resolution_type}">${t.resolution_type}</span></td>
          <td>${t.dispatch_field_tech ? "SIM (Físico)" : "NÃO"}</td>
          <td>${t.summary}</td>
        </tr>
      `).join("");
    }

    function generateExecutiveSummary() {
      const box = document.getElementById("exec-summary");
      box.style.display = "block";
      box.textContent = "Carregando resumo...";

      const services = latestData.incidentSummary.criticalServices.join(", ");
      const avoided = latestData.incidentSummary.avoidedFieldDispatches;
      const required = latestData.incidentSummary.requiredFieldDispatches;

      box.innerHTML = `
        <strong>Incidente ${latestData.incident_id}:</strong>
        ${latestData.p1_count} alertas P1 ativos nos serviços <strong>${services}</strong>.<br/>
        <strong>Field Ops:</strong> ${avoided} deslocamentos evitados (efeito cascata Cloud) e
        ${required} acionamentos físicos prioritários confirmados.
      `;
    }

    loadDashboard();
  </script>
</body>
</html>
"""


class WarRoomHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/api/summary":
            payload = json.dumps(build_war_room_summary(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path in {"/", "/index.html"}:
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404, "Endpoint nao encontrado")

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def main() -> None:
    port = int(os.environ.get("DASHBOARD_PORT", "8080"))
    server = HTTPServer(("127.0.0.1", port), WarRoomHandler)
    print(f"MegaShop War-Room Dashboard rodando em http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
