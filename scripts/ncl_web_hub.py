#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
NCL Laboratory — Panel web local unificado (cero dependencias externas, 100 % offline).

Secciones:
- ``/``          Resumen general, Métricas y Gráficas SVG, Mesa de Expertos,
                 Probar NCL en vivo (slots, negación, modalidad), Estado/Poda y
                 enlace directo a Revisión Humana.
- ``/revision``  Revisor humano tipo cómic con 2 cajas de arrastre, iconos,
                 guía estática lateral y perfiles Hombre (A) / Mujer (B) / Niño (C).
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

HUB_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_web_app as rev  # noqa: E402

from ncl.linguistics import analyze_negation_scope, assess_modal_ambiguity, extract_slots  # noqa: E402

DB_PATH = HUB_REPO_ROOT / "datos" / "resultados_hibridos.db"
EXP_DIR = HUB_REPO_ROOT / "experiments"
MANIFEST_V03 = HUB_REPO_ROOT / "data" / "manifests" / "semantic_v0.3.manifest.json"


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _sqlite_overview() -> dict[str, Any]:
    if not DB_PATH.exists():
        return {"total_runs": 0, "top_test": [], "top_transfer": [], "by_experiment": []}
    with sqlite3.connect(DB_PATH) as con:
        total = int(con.execute("SELECT COUNT(*) FROM runs").fetchone()[0])
        top_test = [
            {
                "experiment_id": r[0],
                "system_id": r[1],
                "dataset_id": r[2],
                "acc": round(float(r[3] or 0.0), 4),
                "f1": round(float(r[4] or 0.0), 4),
                "mcc": round(float(r[5] or 0.0), 4),
                "ece": round(float(r[6] or 0.0), 4),
                "aurc": round(float(r[7] or 0.0), 4),
            }
            for r in con.execute(
                "SELECT experiment_id, system_id, dataset_id, accuracy, macro_f1, mcc, ece, aurc "
                "FROM runs WHERE split='test' ORDER BY macro_f1 DESC LIMIT 12"
            ).fetchall()
        ]
        top_transfer = [
            {
                "experiment_id": r[0],
                "system_id": r[1],
                "dataset_id": r[2],
                "acc": round(float(r[3] or 0.0), 4),
                "f1": round(float(r[4] or 0.0), 4),
                "mcc": round(float(r[5] or 0.0), 4),
                "ece": round(float(r[6] or 0.0), 4),
            }
            for r in con.execute(
                "SELECT experiment_id, system_id, dataset_id, accuracy, macro_f1, mcc, ece "
                "FROM runs WHERE split='transfer' ORDER BY macro_f1 DESC LIMIT 8"
            ).fetchall()
        ]
        by_exp = [
            {"experiment_id": str(r[0]), "runs": int(r[1]), "best_f1": round(float(r[2] or 0.0), 4)}
            for r in con.execute(
                "SELECT experiment_id, COUNT(*), MAX(macro_f1) FROM runs GROUP BY experiment_id ORDER BY COUNT(*) DESC"
            ).fetchall()
        ]
    return {
        "total_runs": total,
        "top_test": top_test,
        "top_transfer": top_transfer,
        "by_experiment": by_exp,
    }


def build_hub_payload() -> dict[str, Any]:
    """Recopila el estado completo de NCL para el panel web (sin textos crudos)."""
    return {
        "sqlite": _sqlite_overview(),
        "board_v12": _load_json(EXP_DIR / "FRK_V12_BOARD" / "summary.json"),
        "sample_weights": _load_json(EXP_DIR / "V03_SAMPLE_WEIGHTS" / "summary.json"),
        "board_e2e": _load_json(EXP_DIR / "BOARD_E2E" / "summary.json"),
        "micro_e2e": _load_json(EXP_DIR / "MICRO_ENGINE_E2E" / "summary.json"),
        "human_agreement": _load_json(EXP_DIR / "HUMAN_AGREEMENT_V03" / "summary.json"),
        "pruned": _load_json(EXP_DIR / "PRUNED_PATTERNS.json"),
        "manifest_v03": _load_json(MANIFEST_V03),
    }


def analyze_live_text(text: str) -> dict[str, Any]:
    """Analiza en tiempo real una frase con las capas lingüísticas locales de NCL."""
    slots = [
        {"slot_type": s.slot_type, "value": s.value, "start": s.start, "end": s.end}
        for s in extract_slots(text)
    ]
    negs = [
        {"type": sp.negation_type.value, "trigger": sp.trigger, "scope": sp.scope_text}
        for sp in analyze_negation_scope(text)
    ]
    modal = assess_modal_ambiguity(text)
    return {
        "text": text,
        "slots": slots,
        "negations": negs,
        "modal_ambiguous": bool(modal.is_ambiguous),
    }


HUB_HTML = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NCL Laboratory — Panel Principal</title>
<style>
  :root {
    --bg:#eef2f9; --card:#ffffff; --text:#1e293b; --muted:#64748b;
    --border:#dbe3ef; --navy:#0f172a; --blue:#2563eb; --green:#16a34a; --purple:#7c3aed; --amber:#d97706;
  }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); }
  .shell { display:grid; grid-template-columns:230px 1fr; min-height:100vh; }
  @media (max-width:860px) { .shell { grid-template-columns:1fr; } }
  aside { background:var(--navy); color:#e2e8f0; padding:18px 14px; display:flex; flex-direction:column; gap:6px; }
  .brand { font-size:1.15rem; font-weight:800; color:#fff; padding:4px 10px 12px; border-bottom:1px solid #334155; margin-bottom:8px; }
  .brand small { display:block; font-size:0.75rem; font-weight:500; color:#94a3b8; margin-top:2px; }
  .nav-btn, .nav-link { display:flex; align-items:center; gap:8px; width:100%; text-align:left; border:none; background:transparent; color:#cbd5e1; padding:10px 12px; border-radius:10px; cursor:pointer; font-size:0.92rem; font-weight:600; text-decoration:none; }
  .nav-btn:hover, .nav-link:hover { background:#1e293b; color:#fff; }
  .nav-btn.active { background:var(--blue); color:#fff; }
  .nav-cta { margin-top:10px; background:#16a34a; color:#fff; }
  .nav-cta:hover { background:#15803d; }

  main { padding:20px 24px 40px; max-width:1240px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit, minmax(190px, 1fr)); gap:12px; margin-bottom:16px; }
  .kpi { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:14px 16px; box-shadow:0 2px 8px rgba(15,23,42,.04); }
  .kpi .k-lbl { font-size:0.78rem; text-transform:uppercase; font-weight:700; color:var(--muted); }
  .kpi .k-val { font-size:1.65rem; font-weight:800; margin-top:4px; color:var(--navy); }
  .kpi .k-sub { font-size:0.8rem; color:var(--muted); margin-top:2px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:16px; padding:18px 20px; box-shadow:0 2px 10px rgba(15,23,42,.04); margin-bottom:14px; }
  .card h2 { margin:0 0 12px; font-size:1.08rem; }
  table { width:100%; border-collapse:collapse; font-size:0.86rem; }
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--border); }
  th { font-size:0.78rem; text-transform:uppercase; color:var(--muted); background:#f8fafc; }
  code { background:#f1f5f9; padding:2px 6px; border-radius:6px; font-size:0.82rem; }
  .section { display:none; }
  .section.active { display:block; }
  .two { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  @media (max-width:900px) { .two { grid-template-columns:1fr; } }
  .sandbox-in { width:100%; padding:12px 14px; border:2px solid var(--border); border-radius:12px; font-size:1rem; }
  .btn-go { margin-top:10px; border:none; background:var(--blue); color:#fff; font-weight:700; padding:10px 18px; border-radius:10px; cursor:pointer; }
  .pill { display:inline-block; padding:4px 10px; border-radius:999px; font-size:0.82rem; font-weight:700; margin:3px 4px 3px 0; background:#e0e7ff; color:#3730a3; }
</style>
</head>
<body>
<div class="shell">
  <aside>
    <div class="brand">NCL Laboratory<small>CPU-first · Local · Offline</small></div>
    <button class="nav-btn active" data-sec="resumen">📊 Resumen</button>
    <button class="nav-btn" data-sec="graficas">📈 Métricas y Gráficas</button>
    <button class="nav-btn" data-sec="mesa">🧠 Mesa de Expertos</button>
    <button class="nav-btn" data-sec="probar">🧪 Probar NCL en vivo</button>
    <button class="nav-btn" data-sec="estado">🛡️ Poda y Datos</button>
    <a class="nav-link nav-cta" href="/revision">✍️ Revisión Humana</a>
  </aside>

  <main>
    <section id="sec-resumen" class="section active">
      <div class="kpis" id="kpi-grid"></div>
      <div class="card">
        <h2>Top modelos registrados en SQLite (`test`)</h2>
        <div id="top-test-table"></div>
      </div>
      <div class="card">
        <h2>Resumen por experimento</h2>
        <div id="by-exp-table"></div>
      </div>
    </section>

    <section id="sec-graficas" class="section">
      <div class="two">
        <div class="card"><h2>Curva de aprendizaje (`semantic_v0.2`)</h2><div id="chart-lc"></div></div>
        <div class="card"><h2>Ablación `sample_weight` plata (`v0.3`)</h2><div id="chart-sw"></div></div>
      </div>
      <div class="card"><h2>AUROC del Crítico / Validador de Errores</h2><div id="chart-critic"></div></div>
    </section>

    <section id="sec-mesa" class="section">
      <div class="card"><h2>¿En qué es mejor cada experto? (por clase)</h2><div id="table-winners"></div></div>
      <div class="two">
        <div class="card"><h2>Mejores parejas complementarias (*double-fault*)</h2><div id="table-df"></div></div>
        <div class="card"><h2>Estrés ortográfico (sin tildes / erratas)</h2><div id="table-stress"></div></div>
      </div>
    </section>

    <section id="sec-probar" class="section">
      <div class="card">
        <h2>Inspector lingüístico en vivo</h2>
        <input class="sandbox-in" id="live-text" value="No envíes el informe a María mañana si no está revisado">
        <button class="btn-go" id="btn-analyze">Analizar frase</button>
        <div id="live-out" style="margin-top:16px"></div>
      </div>
    </section>

    <section id="sec-estado" class="section">
      <div class="card"><h2>Capas podadas automáticamente (`PRUNED_PATTERNS.json`)</h2><div id="table-pruned"></div></div>
      <div class="two">
        <div class="card"><h2>Acuerdo humano (Cohen's kappa)</h2><div id="table-human"></div></div>
        <div class="card"><h2>Particiones `semantic_v0.3`</h2><div id="table-v03"></div></div>
      </div>
    </section>
  </main>
</div>

<script>
let DATA = null;

function esc(s) {
  return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

function wireNav() {
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('sec-' + btn.dataset.sec).classList.add('active');
    };
  });
}

function renderKpis() {
  const sq = DATA.sqlite;
  const e2e = DATA.board_e2e.splits || {};
  const te = e2e.test || {};
  const me = DATA.micro_e2e || {};
  const ha = (DATA.human_agreement.overall || {});
  const items = [
    ['Ejecuciones SQLite', sq.total_runs || 0, 'NCL-EVAL-1.1'],
    ['Mesa 3 Expertos (test)', te.macro_f1 ? `${te.macro_f1} F1` : '-', te.acc ? `Acc ${te.acc} · P99 ${te.p99_ms} ms` : ''],
    ['Acc. aceptada local', te.accepted_acc_pct ? `${te.accepted_acc_pct}%` : '-', te.silent_errors_n !== undefined ? `${te.silent_errors_n} errores silenciosos` : ''],
    ['Micro JSON (sin pickle)', me.latency_p50_ms ? `${me.latency_p50_ms} ms` : '-', me.model_json_kb ? `${me.model_json_kb} KB` : ''],
    ['Revisión humana', ha.n ? `${ha.n} frases` : '-', ha.human_vs_v03_kappa ? `kappa ${ha.human_vs_v03_kappa}` : ''],
  ];
  document.getElementById('kpi-grid').innerHTML = items.map(([l,v,s]) =>
    `<div class="kpi"><div class="k-lbl">${esc(l)}</div><div class="k-val">${esc(v)}</div><div class="k-sub">${esc(s)}</div></div>`
  ).join('');
}

function renderTables() {
  const tt = DATA.sqlite.top_test || [];
  document.getElementById('top-test-table').innerHTML = tt.length
    ? `<table><tr><th>Exp</th><th>Modelo / receta</th><th>Dataset</th><th>Acc</th><th>Macro-F1</th><th>MCC</th><th>ECE</th><th>AURC</th></tr>` +
      tt.map(r => `<tr><td>${esc(r.experiment_id)}</td><td><code>${esc(r.system_id)}</code></td><td>${esc(r.dataset_id)}</td><td>${r.acc}</td><td><strong>${r.f1}</strong></td><td>${r.mcc}</td><td>${r.ece}</td><td>${r.aurc}</td></tr>`).join('') + `</table>`
    : '<p>Sin datos en SQLite.</p>';

  const be = DATA.sqlite.by_experiment || [];
  document.getElementById('by-exp-table').innerHTML = `<table><tr><th>Experimento</th><th>Ejecuciones</th><th>Mejor F1</th></tr>` +
    be.map(r => `<tr><td><code>${esc(r.experiment_id)}</code></td><td>${r.runs}</td><td><strong>${r.best_f1}</strong></td></tr>`).join('') + `</table>`;

  const b12 = DATA.board_v12 || {};
  document.getElementById('table-winners').innerHTML = `<table><tr><th>Clase</th><th>Soporte</th><th>Mejor F1</th><th>Ganadores</th></tr>` +
    (b12.class_winners || []).map(c => `<tr><td><code>${esc(c.class)}</code></td><td>${c.support}</td><td><strong>${c.best_f1}</strong></td><td>${c.winners.map(w => `<code>${esc(w)}</code>`).join(' ')}</td></tr>`).join('') + `</table>`;
  document.getElementById('table-df').innerHTML = `<table><tr><th>Pareja</th><th>Ambos fallan</th><th>Solo uno</th></tr>` +
    (b12.top_complementary_pairs || []).slice(0,8).map(d => `<tr><td><code>${esc(d.pair)}</code></td><td><strong>${d.double_fault_pct}%</strong></td><td>${d.disagree_err_pct}%</td></tr>`).join('') + `</table>`;
  document.getElementById('table-stress').innerHTML = `<table><tr><th>Condición</th><th>a0+_sgl</th><th>char_wb</th><th>m2v_lr</th><th>mlm_mahal</th></tr>` +
    (b12.stress_test || []).map(s => `<tr><td><code>${esc(s.condition)}</code></td><td>${s['a0+_sgl']}</td><td><strong>${s.char_wb}</strong></td><td>${s.m2v_lr}</td><td>${s.mlm_mahal}</td></tr>`).join('') + `</table>`;

  const pr = DATA.pruned.pruned_tokens || [];
  document.getElementById('table-pruned').innerHTML = `<table><tr><th>Token</th><th>Categoría</th><th>Motivo</th></tr>` +
    pr.map(p => `<tr><td><code>${esc(p.token)}</code></td><td>${esc(p.category)}</td><td>${esc(p.reason)}</td></tr>`).join('') + `</table>`;

  const byO = DATA.human_agreement.by_origin || {};
  document.getElementById('table-human').innerHTML = `<table><tr><th>Origen</th><th>n</th><th>Acc vs v0.3</th><th>Kappa</th></tr>` +
    Object.entries(byO).map(([k,v]) => `<tr><td><code>${esc(k)}</code></td><td>${v.n}</td><td>${(v.human_vs_v03_acc*100).toFixed(1)}%</td><td><strong>${v.human_vs_v03_kappa}</strong></td></tr>`).join('') + `</table>`;

  const sp = (DATA.manifest_v03.splits || {});
  document.getElementById('table-v03').innerHTML = `<table><tr><th>Split</th><th>n</th><th>Min/Max clase</th><th>Clases &lt;5</th></tr>` +
    Object.entries(sp).map(([k,v]) => `<tr><td><code>${esc(k)}</code></td><td><strong>${v.n}</strong></td><td>${v.min_class_support}/${v.max_class_support}</td><td>${v.classes_lt_5}</td></tr>`).join('') + `</table>`;
}

function renderCharts() {
  const lc = (DATA.board_v12.learning_curve || []);
  if (lc.length) {
    const x = i => 45 + i * 95;
    const y = v => 180 - (v - 0.35) * 260;
    const line = (k, col) => `<polyline fill="none" stroke="${col}" stroke-width="3" points="${lc.map((p,i)=>`${x(i)},${y(p[k])}`).join(' ')}"/>` +
      lc.map((p,i)=>`<circle cx="${x(i)}" cy="${y(p[k])}" r="4" fill="${col}"/>`).join('');
    document.getElementById('chart-lc').innerHTML = `
      <svg viewBox="0 0 380 210" width="100%">
        <line x1="40" y1="180" x2="355" y2="180" stroke="#94a3b8"/>
        ${lc.map((p,i)=>`<text x="${x(i)-12}" y="198" font-size="11" fill="#475569">${p.frac_pct}%</text>`).join('')}
        ${line('a0+_f1', '#d97706')} ${line('m2v_lr_f1', '#2563eb')} ${line('mlm_mahal_f1', '#16a34a')}
        <text x="50" y="20" font-size="11" fill="#2563eb">● m2v_lr</text>
        <text x="130" y="20" font-size="11" fill="#d97706">● a0+</text>
        <text x="200" y="20" font-size="11" fill="#16a34a">● mlm_mahal</text>
      </svg>`;
  }

  const sw = (DATA.sample_weights.results || []);
  if (sw.length) {
    const maxV = Math.max(...sw.map(r => r.dempster_v03_test_f1), 0.9);
    document.getElementById('chart-sw').innerHTML = `<svg viewBox="0 0 380 200" width="100%">` +
      sw.map((r,i) => {
        const w = Math.round((r.dempster_v03_test_f1 / maxV) * 200);
        const y = 20 + i * 34;
        const col = r.silver_weight === 0.1 ? '#16a34a' : '#2563eb';
        return `<text x="5" y="${y+16}" font-size="12" fill="#334155">w=${r.silver_weight.toFixed(2)}</text>
          <rect x="65" y="${y}" width="${w}" height="22" rx="6" fill="${col}"/>
          <text x="${72+w}" y="${y+16}" font-size="11" font-weight="700" fill="#0f172a">${r.dempster_v03_test_f1} (err sil: ${r.dempster_all_silent_err})</text>`;
      }).join('') + `</svg>`;
  }

  const cr = (DATA.board_v12.critic_auroc || []);
  if (cr.length) {
    document.getElementById('chart-critic').innerHTML = `<svg viewBox="0 0 560 ${cr.length*30+10}" width="100%">` +
      cr.map((c,i) => {
        const y = 6 + i * 30;
        const w = Math.round(c.auroc_err_2stage * 280);
        return `<text x="4" y="${y+16}" font-size="12" fill="#334155">${esc(c.signal)}</text>
          <rect x="195" y="${y+2}" width="${w}" height="18" rx="5" fill="#7c3aed"/>
          <text x="${202+w}" y="${y+16}" font-size="12" font-weight="700" fill="#0f172a">${c.auroc_err_2stage}</text>`;
      }).join('') + `</svg>`;
  }
}

async function runLive() {
  const txt = document.getElementById('live-text').value;
  const res = await fetch('/api/analyze', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text:txt})});
  const d = await res.json();
  document.getElementById('live-out').innerHTML = `
    <div><strong>Slots detectados:</strong> ${d.slots.length ? d.slots.map(s=>`<span class="pill">${esc(s.slot_type)}: ${esc(s.value)}</span>`).join('') : '<em>ninguno</em>'}</div>
    <div style="margin-top:8px"><strong>Negaciones:</strong> ${d.negations.length ? d.negations.map(n=>`<span class="pill" style="background:#fee2e2;color:#991b1b">${esc(n.type)} («${esc(n.trigger)}» → ${esc(n.scope)})</span>`).join('') : '<em>ninguna</em>'}</div>
    <div style="margin-top:8px"><strong>¿Ambigüedad modal sin signos?:</strong> ${d.modal_ambiguous ? '<strong>Sí</strong>' : 'No'}</div>
  `;
}

async function init() {
  wireNav();
  document.getElementById('btn-analyze').onclick = runLive;
  const res = await fetch('/api/hub');
  DATA = await res.json();
  renderKpis();
  renderTables();
  renderCharts();
  runLive();
}
init();
</script>
</body>
</html>
"""


def _crear_handler(ruta_cola: Path, ruta_salida: Path) -> type[BaseHTTPRequestHandler]:
    class HubHandler(BaseHTTPRequestHandler):
        def log_message(self, _format: str, *_args: Any) -> None:
            return

        def _send(self, content: bytes, ctype: str, status: int = HTTPStatus.OK) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def _send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            self._send(json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._send(HUB_HTML.encode("utf-8"), "text/html; charset=utf-8")
                return
            if parsed.path == "/revision":
                self._send(rev.PAGINA_HTML.encode("utf-8"), "text/html; charset=utf-8")
                return
            if parsed.path == "/api/hub":
                self._send_json(build_hub_payload())
                return
            if parsed.path == "/api/state":
                qs = parse_qs(parsed.query)
                profile_id = qs.get("profile", ["perfil_a"])[0]
                self._send_json(rev._crear_estado(ruta_cola, ruta_salida, profile_id))
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/api/analyze":
                self._send_json(analyze_live_text(str(body.get("text", ""))))
                return
            if self.path == "/api/review":
                from datetime import datetime, timezone  # noqa: PLC0415

                prof = next((p for p in rev.PERFILES_WEB if p["id"] == body.get("profile")), rev.PERFILES_WEB[0])
                etiqueta = str(body["intent_group"])
                sugerida = str(body.get("predicted_intent", ""))
                amb = bool(body.get("ambiguous", False))
                registro = {
                    "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "annotator_id": prof["id"],
                    "annotator_name": prof["nombre"],
                    "annotator_style": prof["estilo"],
                    "text": str(body["text"]).strip(),
                    "intent_group": etiqueta,
                    "secondary_intents": [str(x) for x in body.get("secondary_intents", [])],
                    "predicted_intent": sugerida,
                    "was_corrected": (etiqueta != sugerida) if not amb else None,
                    "ambiguous": amb,
                    "annotation_status": "gold_human_reviewed",
                    "needs_human_review": False,
                    "source_action": body.get("source_action", ""),
                    "source_confidence": body.get("source_confidence", ""),
                    "source_conflict_k": body.get("source_conflict_k", ""),
                }
                rev.guardar_revision(registro, ruta_salida)
                self._send_json({"ok": True})
                return
            self.send_error(HTTPStatus.NOT_FOUND)

    return HubHandler


def main() -> int:
    parser = argparse.ArgumentParser(description="NCL Laboratory — Panel web local unificado.")
    parser.add_argument("--cola", type=Path, default=rev.RUTA_COLA_DEFECTO)
    parser.add_argument("--salida", type=Path, default=rev.RUTA_REVISADOS_DEFECTO)
    parser.add_argument("--puerto", type=int, default=8765)
    parser.add_argument("--abrir", action="store_true", help="Abrir el navegador automáticamente")
    args = parser.parse_args()

    url = f"http://127.0.0.1:{args.puerto}"
    srv = ThreadingHTTPServer(("127.0.0.1", args.puerto), _crear_handler(args.cola, args.salida))
    print(f"NCL Laboratory activo en {url} (Revisión humana: {url}/revision)")
    if args.abrir:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
