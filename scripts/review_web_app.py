#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Aplicación web local autoalojada (cero dependencias externas, 100 % offline)
para la revisión humana multi-perfil de la cola de NCL.

Características:
- Perfiles: ``Hombre (A)``, ``Mujer (B)``, ``Niño (C)`` (guardado local en ``datos/``).
- Escenario de juego de roles siempre visible.
- Etiqueta principal **y** etiquetas secundarias opcionales (no excluyentes).
- Búsqueda instantánea, botones de colores, barra de progreso y gráfico SVG.
- Guarda cada respuesta al momento en ``datos/gold_reviewed.jsonl`` (fuera de Git).

Uso:
    python scripts/review_web_app.py
    # Abrir http://127.0.0.1:8765 en el navegador
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

RAIZ_SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ_SCRIPTS))

from review_queue_cli import (  # noqa: E402
    CLASES_INTENCION,
    CONTEXTO_ESCENARIO,
    RUTA_COLA_DEFECTO,
    RUTA_REVISADOS_DEFECTO,
    cargar_jsonl,
    guardar_revision,
)

PERFILES_WEB: list[dict[str, str]] = [
    {"id": "perfil_a", "nombre": "Hombre (A)", "estilo": "lectura directa / literal", "color": "#2563eb"},
    {"id": "perfil_b", "nombre": "Mujer (B)", "estilo": "lectura social / pragmática", "color": "#db2777"},
    {"id": "perfil_c", "nombre": "Niño (C)", "estilo": "lectura joven / en aprendizaje", "color": "#16a34a"},
]

COLORES_CLASE: dict[str, str] = {
    "aceptar": "#16a34a",
    "autorizar": "#0d9488",
    "corregir": "#ea580c",
    "delegar": "#7c3aed",
    "evaluar": "#0284c7",
    "expresar_deseo": "#db2777",
    "informar": "#475569",
    "ordenar": "#dc2626",
    "posponer": "#ca8a04",
    "preguntar": "#2563eb",
    "prohibir": "#991b1b",
    "rechazar": "#be123c",
    "solicitar": "#059669",
    "sugerir": "#6366f1",
}

PAGINA_HTML = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Revisor NCL — Mesa Humana</title>
<style>
  :root {
    --bg: #f4f6fb; --card: #ffffff; --text: #1e293b; --muted: #64748b;
    --border: #e2e8f0; --accent: #2563eb;
  }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--bg); color: var(--text); }
  .wrap { max-width: 1080px; margin: 0 auto; padding: 20px; }
  header { display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; margin-bottom:16px; }
  h1 { margin:0; font-size: 1.35rem; }
  .profiles { display:flex; gap:8px; flex-wrap:wrap; }
  .prof-btn { border:2px solid var(--border); background:var(--card); color:var(--text); padding:8px 14px; border-radius:999px; cursor:pointer; font-weight:600; transition:.15s; }
  .prof-btn.active { color:#fff; border-color:transparent; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:16px; padding:18px 20px; box-shadow: 0 2px 10px rgba(15,23,42,.04); margin-bottom:14px; }
  .scenario { background:#eff6ff; border-color:#bfdbfe; font-size:0.95rem; line-height:1.45; }
  .phrase-box { font-size: 1.4rem; font-weight: 600; margin: 10px 0 12px; padding: 14px 16px; background:#f8fafc; border-left:5px solid var(--accent); border-radius:10px; }
  .meta { display:flex; flex-wrap:wrap; gap:10px; color:var(--muted); font-size:0.88rem; }
  .badge { background:#e2e8f0; color:#0f172a; padding:3px 10px; border-radius:999px; font-weight:600; }
  .search { width:100%; padding:10px 12px; border:1px solid var(--border); border-radius:10px; margin-bottom:12px; font-size:0.95rem; }
  .grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap:10px; }
  .intent-btn { text-align:left; border:2px solid var(--border); background:#fff; border-radius:12px; padding:10px 12px; cursor:pointer; transition:.12s; }
  .intent-btn:hover { transform: translateY(-1px); }
  .intent-btn.primary { color:#fff; border-color:transparent; }
  .intent-btn.secondary { border-style:dashed; background:#f8fafc; }
  .intent-btn small { display:block; font-size:0.78rem; opacity:.85; margin-top:2px; }
  .actions { display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; align-items:center; }
  .btn { border:none; border-radius:10px; padding:10px 16px; font-weight:700; cursor:pointer; font-size:0.95rem; }
  .btn-save { background:#16a34a; color:#fff; }
  .btn-accept { background:#2563eb; color:#fff; }
  .btn-amb { background:#f59e0b; color:#fff; }
  .btn-skip { background:#e2e8f0; color:#1e293b; }
  .progress { width:100%; height:10px; background:#e2e8f0; border-radius:999px; overflow:hidden; margin-top:8px; }
  .progress > div { height:100%; background:#2563eb; transition:.2s; }
  .two-col { display:grid; grid-template-columns: 1.5fr 1fr; gap:14px; }
  @media (max-width: 820px) { .two-col { grid-template-columns: 1fr; } }
  .hint { color:var(--muted); font-size:0.85rem; margin-top:8px; }
  .done { text-align:center; padding:40px 20px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Revisor humano NCL</h1>
      <div id="status-line" class="meta">Cargando...</div>
    </div>
    <div class="profiles" id="profiles"></div>
  </header>

  <div class="card scenario" id="scenario"></div>

  <div class="two-col">
    <div class="card" id="main-card">
      <div id="review-area"></div>
    </div>
    <div class="card">
      <h3 style="margin-top:0">Progreso y reparto de clases</h3>
      <div id="progress-text" class="meta"></div>
      <div class="progress"><div id="progress-bar" style="width:0%"></div></div>
      <div id="chart" style="margin-top:16px"></div>
    </div>
  </div>
</div>

<script>
let STATE = null;
let PROFILE = 'perfil_a';
let PRIMARY = null;
let SECONDARY = new Set();
let SKIPPED = new Set();
let FILTER = '';

async function loadState() {
  const res = await fetch('/api/state?profile=' + encodeURIComponent(PROFILE));
  STATE = await res.json();
  renderAll();
}

function currentItem() {
  return STATE.pending.find(x => !SKIPPED.has(x.text)) || null;
}

function renderProfiles() {
  const el = document.getElementById('profiles');
  el.innerHTML = '';
  for (const p of STATE.profiles) {
    const b = document.createElement('button');
    b.className = 'prof-btn' + (p.id === PROFILE ? ' active' : '');
    if (p.id === PROFILE) b.style.background = p.color;
    b.textContent = p.nombre;
    b.title = p.estilo;
    b.onclick = () => { PROFILE = p.id; PRIMARY = null; SECONDARY.clear(); SKIPPED.clear(); loadState(); };
    el.appendChild(b);
  }
}

function renderChart() {
  const counts = Object.entries(STATE.counts).sort((a,b) => b[1] - a[1]);
  const maxV = Math.max(1, ...counts.map(x => x[1]));
  const total = STATE.reviewed_count;
  const pct = STATE.total_queue ? Math.round((total / STATE.total_queue) * 100) : 0;
  document.getElementById('progress-text').textContent = `${total} / ${STATE.total_queue} revisadas (${pct}%)`;
  document.getElementById('progress-bar').style.width = pct + '%';

  const ch = document.getElementById('chart');
  if (!counts.length) { ch.innerHTML = '<div class="hint">Aún no hay etiquetas para este perfil.</div>'; return; }
  let svg = `<svg viewBox="0 0 320 ${counts.length * 24 + 8}" width="100%">`;
  counts.forEach(([k, v], i) => {
    const w = Math.max(6, Math.round((v / maxV) * 170));
    const col = STATE.colors[k] || '#64748b';
    const y = i * 24 + 4;
    svg += `<text x="0" y="${y+14}" font-size="11" fill="#334155">${k}</text>`;
    svg += `<rect x="115" y="${y+2}" width="${w}" height="15" rx="4" fill="${col}" />`;
    svg += `<text x="${121 + w}" y="${y+14}" font-size="11" font-weight="700" fill="#0f172a">${v}</text>`;
  });
  svg += '</svg>';
  ch.innerHTML = svg;
}

function renderReview() {
  const area = document.getElementById('review-area');
  const item = currentItem();
  if (!item) {
    area.innerHTML = `<div class="done"><h2>¡Listo!</h2><p>No quedan frases pendientes para este perfil.</p></div>`;
    return;
  }
  if (!PRIMARY) PRIMARY = item.predicted_intent;

  const q = FILTER.trim().toLowerCase();
  const visible = STATE.classes.filter(c => !q || c.name.includes(q) || c.desc.toLowerCase().includes(q));

  area.innerHTML = `
    <div class="meta">
      <span class="badge">Sugerida NCL: ${item.predicted_intent}</span>
      <span class="badge">Decisión: ${item.action}</span>
      <span class="badge">Confianza: ${item.confidence}</span>
      <span class="badge">Conflicto K: ${item.conflict_k}</span>
    </div>
    <div class="phrase-box">«${item.text}»</div>
    <input class="search" id="search-box" placeholder="Filtrar intención (ej. prohibir, permiso, rectificar...)" value="${FILTER.replace(/"/g, '&quot;')}">
    <div class="hint" style="margin-bottom:8px">
      <strong>Clic normal</strong> = intención principal · <strong>Mayús + clic</strong> (o botón secundario) = añadir/quitar intención secundaria opcional.
    </div>
    <div class="grid" id="intent-grid"></div>
    <div class="hint">
      Principal: <strong>${PRIMARY || 'ninguna'}</strong> · Secundarias: <strong>${SECONDARY.size ? [...SECONDARY].join(', ') : 'ninguna'}</strong>
    </div>
    <div class="actions">
      <button class="btn btn-save" id="btn-save">Guardar selección</button>
      <button class="btn btn-accept" id="btn-accept">Confirmar sugerida (Enter)</button>
      <button class="btn btn-amb" id="btn-amb">Ambigua (a)</button>
      <button class="btn btn-skip" id="btn-skip">Saltar (s)</button>
    </div>
  `;

  const grid = document.getElementById('intent-grid');
  for (const c of visible) {
    const b = document.createElement('button');
    const col = STATE.colors[c.name] || '#2563eb';
    const isPrim = PRIMARY === c.name;
    const isSec = SECONDARY.has(c.name);
    b.className = 'intent-btn' + (isPrim ? ' primary' : (isSec ? ' secondary' : ''));
    if (isPrim) b.style.background = col;
    if (isSec) b.style.borderColor = col;
    b.innerHTML = `<strong>${c.name}${isSec ? ' (+)' : ''}</strong><small>${c.desc}</small>`;
    b.onclick = (ev) => {
      if (ev.shiftKey) {
        if (SECONDARY.has(c.name)) SECONDARY.delete(c.name);
        else if (c.name !== PRIMARY) SECONDARY.add(c.name);
      } else {
        PRIMARY = c.name;
        SECONDARY.delete(c.name);
      }
      renderReview();
    };
    b.oncontextmenu = (ev) => {
      ev.preventDefault();
      if (SECONDARY.has(c.name)) SECONDARY.delete(c.name);
      else if (c.name !== PRIMARY) SECONDARY.add(c.name);
      renderReview();
    };
    grid.appendChild(b);
  }

  const sb = document.getElementById('search-box');
  sb.oninput = (ev) => { FILTER = ev.target.value; renderReview(); sb.focus(); };

  document.getElementById('btn-save').onclick = () => submitReview(item, PRIMARY, [...SECONDARY], false);
  document.getElementById('btn-accept').onclick = () => submitReview(item, item.predicted_intent, [...SECONDARY], false);
  document.getElementById('btn-amb').onclick = () => submitReview(item, 'ambigua', [...SECONDARY], true);
  document.getElementById('btn-skip').onclick = () => { SKIPPED.add(item.text); PRIMARY = null; SECONDARY.clear(); renderReview(); };
}

async function submitReview(item, intent, secondary, ambiguous) {
  await fetch('/api/review', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      profile: PROFILE,
      text: item.text,
      intent_group: intent,
      secondary_intents: secondary,
      predicted_intent: item.predicted_intent,
      ambiguous: ambiguous,
      source_action: item.action,
      source_confidence: item.confidence,
      source_conflict_k: item.conflict_k,
    }),
  });
  PRIMARY = null; SECONDARY.clear(); FILTER = '';
  loadState();
}

function renderAll() {
  const prof = STATE.profiles.find(p => p.id === PROFILE);
  document.getElementById('status-line').textContent = `Perfil activo: ${prof.nombre} · ${prof.estilo} · ${STATE.pending.length} pendientes`;
  document.getElementById('scenario').textContent = STATE.scenario;
  renderProfiles();
  renderReview();
  renderChart();
}

document.addEventListener('keydown', (ev) => {
  if (ev.target.tagName === 'INPUT') return;
  const item = currentItem();
  if (!item) return;
  if (ev.key === 'Enter') { ev.preventDefault(); submitReview(item, PRIMARY || item.predicted_intent, [...SECONDARY], false); }
  else if (ev.key === 'a') { submitReview(item, 'ambigua', [...SECONDARY], true); }
  else if (ev.key === 's') { SKIPPED.add(item.text); PRIMARY = null; SECONDARY.clear(); renderReview(); }
});

loadState();
</script>
</body>
</html>
"""


def _crear_estado(ruta_cola: Path, ruta_salida: Path, profile_id: str) -> dict[str, Any]:
    cola = cargar_jsonl(ruta_cola)
    revisadas = cargar_jsonl(ruta_salida)
    # Compatibilidad con revisiones previas sin annotator_id -> se asignan a perfil_a
    def _pid(r: dict[str, Any]) -> str:
        raw = str(r.get("annotator_id", "perfil_a"))
        return "perfil_a" if raw == "revisor_a" else raw

    propias = [r for r in revisadas if _pid(r) == profile_id]
    textos_hechos = {str(r.get("text", "")).strip() for r in propias}
    pendientes = [f for f in cola if str(f.get("text", "")).strip() not in textos_hechos]
    counts = dict(Counter(str(r.get("intent_group", "")) for r in propias))
    return {
        "scenario": CONTEXTO_ESCENARIO,
        "profiles": PERFILES_WEB,
        "classes": [{"name": n, "desc": d} for n, d in CLASES_INTENCION],
        "colors": COLORES_CLASE,
        "total_queue": len(cola),
        "reviewed_count": len(propias),
        "counts": counts,
        "pending": pendientes,
    }


def _crear_handler(ruta_cola: Path, ruta_salida: Path) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, _format: str, *_args: Any) -> None:
            return

        def _send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                html = PAGINA_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
                return
            if parsed.path == "/api/state":
                qs = parse_qs(parsed.query)
                profile_id = qs.get("profile", ["perfil_a"])[0]
                self._send_json(_crear_estado(ruta_cola, ruta_salida, profile_id))
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/api/review":
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            prof = next((p for p in PERFILES_WEB if p["id"] == body.get("profile")), PERFILES_WEB[0])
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
            guardar_revision(registro, ruta_salida)
            self._send_json({"ok": True})

    return Handler


def main() -> int:
    parser = argparse.ArgumentParser(description="Servidor web local para revisión humana NCL.")
    parser.add_argument("--cola", type=Path, default=RUTA_COLA_DEFECTO)
    parser.add_argument("--salida", type=Path, default=RUTA_REVISADOS_DEFECTO)
    parser.add_argument("--puerto", type=int, default=8765)
    args = parser.parse_args()

    srv = ThreadingHTTPServer(("127.0.0.1", args.puerto), _crear_handler(args.cola, args.salida))
    print(f"Revisor web NCL activo en http://127.0.0.1:{args.puerto} (Ctrl+C para salir)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
