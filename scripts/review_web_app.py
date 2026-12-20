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

RUTA_TAXONOMIA = RAIZ_SCRIPTS.parent / "data" / "taxonomies" / "taxonomia_intenciones_v1.json"
RUTA_PERFILES_DEFECTO = RUTA_REVISADOS_DEFECTO.parent / "perfiles_web.json"


def _cargar_avatares(ruta_perfiles: Path = RUTA_PERFILES_DEFECTO) -> dict[str, dict[str, str]]:
    if not ruta_perfiles.exists():
        return {}
    try:
        data = json.loads(ruta_perfiles.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _guardar_avatar(
    profile_id: str,
    slot: str,
    data_url: str,
    ruta_perfiles: Path = RUTA_PERFILES_DEFECTO,
) -> dict[str, str]:
    if slot not in {"user", "self"}:
        raise ValueError("slot inválido")
    if data_url and (not data_url.startswith("data:image/") or len(data_url) > 2_800_000):
        raise ValueError("imagen no válida o demasiado grande (máx ~2 MB)")
    ruta_perfiles.parent.mkdir(parents=True, exist_ok=True)
    todo = _cargar_avatares(ruta_perfiles)
    perfil = todo.setdefault(profile_id, {})
    clave = "avatar_user" if slot == "user" else "avatar_self"
    if data_url:
        perfil[clave] = data_url
    else:
        perfil.pop(clave, None)
    ruta_perfiles.write_text(json.dumps(todo, ensure_ascii=False, indent=2), encoding="utf-8")
    return perfil


def cargar_taxonomia(ruta: Path = RUTA_TAXONOMIA) -> dict[str, Any]:
    """Carga la taxonomía organizativa versionada de familias y etiquetas."""
    if not ruta.exists():
        return {"familias": [], "etiquetas": []}
    return json.loads(ruta.read_text(encoding="utf-8"))


TAXONOMIA_V1 = cargar_taxonomia()
FAMILIAS_TAXONOMIA: list[dict[str, Any]] = TAXONOMIA_V1.get("familias", [])
_ETIQUETAS_BY_ID: dict[str, dict[str, Any]] = {
    str(e["id"]): e for e in TAXONOMIA_V1.get("etiquetas", [])
}

COLORES_CLASE: dict[str, str] = {
    k: str(v.get("color", "#2563eb")) for k, v in _ETIQUETAS_BY_ID.items()
}
ICONOS_CLASE: dict[str, str] = {
    k: str(v.get("icono", "")) for k, v in _ETIQUETAS_BY_ID.items()
}
EJEMPLOS_CLASE: dict[str, str] = {
    k: f"«{v.get('ejemplo_recomendado', '')}»" for k, v in _ETIQUETAS_BY_ID.items()
}

PAGINA_HTML = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Revisor NCL — Mesa Humana</title>
<style>
  :root {
    --bg:#eef2f9; --card:#ffffff; --text:#1e293b; --muted:#64748b;
    --border:#dbe3ef; --accent:#2563eb;
  }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); }
  .wrap { width:100%; max-width:none; margin:0; padding:8px 14px 12px; }
  header { display:flex; flex-wrap:wrap; gap:8px; align-items:center; justify-content:space-between; margin-bottom:6px; }
  .layout { display:grid; grid-template-columns:minmax(310px, 27vw) 1fr minmax(310px, 27vw); gap:12px; align-items:start; }
  @media (max-width:1180px) { .layout { grid-template-columns:1fr; } }
  .legend-card { background:#0b0f19; border:1px solid #1e293b; border-radius:14px; padding:10px; box-shadow:0 4px 18px rgba(0,0,0,.35); color:#f8fafc; }
  .legend-title { margin:0 0 6px; font-size:0.8rem; font-weight:900; text-transform:uppercase; letter-spacing:.04em; color:#f8fafc; }
  .fam-group { margin-bottom:7px; }
  .fam-group:last-child { margin-bottom:0; }
  .fam-head { display:flex; justify-content:space-between; align-items:center; gap:6px; font-size:0.78rem; font-weight:900; color:#0f172a; padding:3px 8px; border-radius:7px; margin-bottom:4px; background:#f1f5f9; border-left:4px solid #64748b; white-space:nowrap; }
  .fam-badge { font-size:0.65rem; font-weight:900; letter-spacing:.04em; color:#fff; padding:1px 6px; border-radius:999px; flex-shrink:0; }
  .legend-item { display:grid; grid-template-columns:26px 1fr; gap:7px; align-items:center; padding:5px 8px; border-radius:9px; border-left:4px solid var(--border); margin-bottom:4px; background:#f8fafc; font-size:0.86rem; line-height:1.22; color:#0f172a; }
  .legend-item:last-child { margin-bottom:0; }
  .legend-item .l-ico { font-size:1.22rem; line-height:1; text-align:center; }
  .legend-item .l-main { color:#1e293b; font-weight:500; font-size:0.85rem; }
  .legend-item strong { color:#0f172a; font-size:0.93rem; font-weight:800; }
  .legend-item .l-ex { display:block; color:#475569; font-style:italic; font-weight:600; font-size:0.8rem; margin-top:1px; }
  .top-left { display:flex; align-items:center; gap:12px; flex-wrap:wrap; }
  h1 { margin:0; font-size:1.15rem; }
  .prog-inline { font-size:0.86rem; color:var(--muted); font-weight:600; }
  .profiles { display:flex; gap:6px; flex-wrap:wrap; }
  .prof-btn { border:2px solid var(--border); background:var(--card); color:var(--text); padding:6px 12px; border-radius:999px; cursor:pointer; font-weight:700; font-size:0.88rem; }
  .prof-btn.active { color:#fff; border-color:transparent; }

  .card { background:#0b0f19; border:1px solid #1e293b; border-radius:18px; padding:18px 20px; box-shadow:0 4px 18px rgba(0,0,0,.35); margin-bottom:12px; color:#f8fafc; }
  .card .chip-hint { color:#e2e8f0 !important; }
  .card .done { color:#f8fafc; }
  .card .done p { color:#cbd5e1; }
  .card .speaker-card, .card .interpreter-card { color:#1e293b; }

  /* Escena vertical: arriba TE HABLAN, abajo TÚ eres NCL */
  .speaker-card { display:grid; grid-template-columns:92px 1fr; gap:14px; align-items:center; background:linear-gradient(180deg,#f8fbff 0%,#edf4ff 100%); border:2px solid #93c5fd; border-radius:16px; padding:12px 16px; margin-bottom:10px; }
  .interpreter-card { background:linear-gradient(180deg,#f0fdf4 0%,#ecfdf5 100%); border:2px solid #86efac; border-radius:16px; padding:12px 14px; margin-bottom:12px; }
  .interpreter-head { display:flex; align-items:center; gap:12px; margin-bottom:10px; }
  .interpreter-head .interp-title { font-size:1.22rem; font-weight:900; color:#14532d; line-height:1.2; }
  .interpreter-head .interp-sub { font-size:0.95rem; color:#14532d; font-weight:700; margin-top:2px; }
  .save-pill { font-size:0.78rem; font-weight:800; color:#15803d; background:#dcfce7; border:1px solid #86efac; padding:3px 10px; border-radius:999px; }
  @media (max-width:680px) { .speaker-card { grid-template-columns:1fr; text-align:center; } }
  .actor { display:flex; flex-direction:column; align-items:center; gap:4px; position:relative; flex-shrink:0; }
  .avatar-btn { border:2px solid transparent; background:transparent; padding:0; border-radius:50%; cursor:pointer; width:64px; height:64px; display:flex; align-items:center; justify-content:center; overflow:hidden; transition:.15s; }
  .avatar-btn:hover { border-color:#2563eb; transform:scale(1.04); }
  .avatar-btn img { width:100%; height:100%; object-fit:cover; border-radius:50%; display:block; }
  .avatar-hint { font-size:0.62rem; color:#64748b; }
  .avatar-reset { position:absolute; top:-2px; right:6px; width:18px; height:18px; border-radius:50%; border:none; background:#334155; color:#fff; font-size:0.7rem; line-height:1; cursor:pointer; display:flex; align-items:center; justify-content:center; }
  .actor-lbl { font-size:0.7rem; font-weight:800; text-transform:uppercase; letter-spacing:.03em; padding:2px 8px; border-radius:999px; white-space:nowrap; }
  .lbl-user { background:#dbeafe; color:#1d4ed8; }
  .lbl-you { background:#dcfce7; color:#15803d; }
  .bubble { position:relative; background:#fff; border:3px solid #1e293b; border-radius:16px; padding:12px 18px; box-shadow:4px 4px 0 #1e293b; }
  .bubble-text { font-size:1.38rem; font-weight:700; line-height:1.28; margin:0 0 6px; }
  .bubble-sub { font-size:0.8rem; color:var(--muted); display:flex; flex-wrap:wrap; gap:6px; }
  .pill-meta { background:#f1f5f9; color:#334155; padding:2px 8px; border-radius:999px; font-weight:600; }

  /* Cajas de arrastre */
  .drop-row { display:grid; grid-template-columns:1fr 1.2fr; gap:10px; }
  @media (max-width:680px) { .drop-row { grid-template-columns:1fr; } }
  .drop-zone { min-height:78px; border:3px dashed #94a3b8; border-radius:12px; padding:8px 10px; background:#fff; transition:.15s; }
  .drop-zone.primary-zone { border-color:#15803d; }
  .drop-zone.secondary-zone { border-color:#6d28d9; }
  .drop-zone.over { transform:scale(1.015); box-shadow:0 0 0 4px rgba(37,99,235,.18); }
  .zone-title { font-size:0.76rem; font-weight:800; text-transform:uppercase; margin-bottom:8px; display:flex; justify-content:space-between; gap:8px; white-space:nowrap; }
  .zone-items { display:flex; flex-wrap:wrap; gap:8px; min-height:36px; align-items:center; }
  .zone-empty { font-size:0.85rem; color:var(--muted); font-style:italic; }

  /* Banco de fichas arrastrables */
  .bank-head { display:flex; gap:10px; align-items:center; margin-bottom:10px; flex-wrap:wrap; }
  .search { flex:1; min-width:190px; padding:8px 12px; border:1px solid var(--border); border-radius:10px; font-size:0.92rem; }
  .chips-grid { display:grid; grid-template-columns:minmax(130px, 1.4fr) repeat(6, minmax(0, 1fr)); gap:5px; align-items:start; }
  @media (max-width:1100px) { .chips-grid { grid-template-columns:repeat(4, minmax(0, 1fr)); } }
  @media (max-width:720px) { .chips-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
  .fam-col { display:flex; flex-direction:column; gap:5px; }
  .fam-col .chip { width:100%; border-radius:8px; justify-content:center; padding:6px 5px; font-size:0.75rem; text-align:center; white-space:nowrap; }
  .chart-panel { display:none; background:var(--card); border:1px solid var(--border); border-radius:14px; padding:12px 16px; margin-bottom:10px; box-shadow:0 4px 18px rgba(15,23,42,.08); }
  .chart-panel.open { display:block; }
  .chip { display:inline-flex; align-items:center; gap:5px; padding:7px 12px; border-radius:999px; color:#fff; font-weight:700; font-size:0.88rem; cursor:grab; user-select:none; box-shadow:0 2px 4px rgba(15,23,42,.15); transition:.12s; }
  .chip:active { cursor:grabbing; transform:scale(0.97); }
  .chip .x-btn { background:rgba(255,255,255,.28); border:none; color:#fff; border-radius:50%; width:18px; height:18px; line-height:16px; cursor:pointer; font-weight:900; padding:0; }
  .chip-hint { font-size:0.8rem; color:var(--muted); }

  /* Barra de acciones claramente diferenciada de las fichas de intención */
  .actions-bar { margin-top:12px; padding:10px 12px; background:#0f172a; border:1px solid #334155; border-radius:12px; display:flex; flex-wrap:nowrap; gap:8px; align-items:center; justify-content:space-between; }
  .actions-lbl { color:#94a3b8; font-size:0.7rem; font-weight:800; text-transform:uppercase; letter-spacing:.08em; margin-bottom:6px; width:100%; }
  .act-left { display:flex; flex-wrap:nowrap; gap:7px; width:100%; align-items:center; }
  @media (max-width:760px) { .act-left { flex-wrap:wrap; } }
  .btn { border:2px solid transparent; border-radius:8px; padding:7px 13px; font-weight:800; cursor:pointer; font-size:0.84rem; letter-spacing:.01em; transition:.12s; white-space:nowrap; display:inline-flex; align-items:center; gap:6px; }
  .btn:hover { filter:brightness(1.06); transform:translateY(-1px); }
  .btn-accept { background:#ffffff; color:#0f172a; border-color:#ffffff; }
  .btn-save { background:#e2e8f0; color:#0f172a; border-color:#f8fafc; }
  .btn-amb { background:rgba(255,255,255,.10); color:#f8fafc; border-color:#94a3b8; border-style:dashed; }
  .btn-skip { background:transparent; color:#cbd5e1; border-color:#475569; margin-left:auto; }

  .progress { width:100%; height:8px; background:#e2e8f0; border-radius:999px; overflow:hidden; margin-bottom:10px; }
  .progress > div { height:100%; background:#2563eb; transition:.25s; }
  details { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:10px 16px; }
  summary { cursor:pointer; font-weight:700; color:var(--muted); font-size:0.9rem; }
  .done { text-align:center; padding:42px 18px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="top-left">
      <a href="/" class="prof-btn" style="text-decoration:none;border-color:#cbd5e1">← Panel NCL</a>
      <h1>Revisor NCL</h1>
      <span class="prog-inline" id="prog-inline"></span>
      <span class="save-pill" id="save-status">✔ Guardado automático al cambiar de frase</span>
      <button class="prof-btn" id="btn-toggle-chart" style="border-color:#cbd5e1">📊 Gráfico</button>
    </div>
    <div class="profiles" id="profiles"></div>
  </header>
  <div class="progress"><div id="progress-bar" style="width:0%"></div></div>
  <div class="chart-panel" id="chart-panel">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
      <strong style="font-size:0.9rem">Progreso y reparto de clases</strong>
      <button class="prof-btn" id="btn-close-chart" style="padding:3px 10px;font-size:0.8rem">Cerrar</button>
    </div>
    <div id="chart"></div>
  </div>

  <div class="layout">
    <aside class="legend-card">
      <div class="legend-title">Guía de etiquetas · Familias 1–3</div>
      <div id="legend-left"></div>
    </aside>
    <div>
      <div class="card" id="review-area"></div>
    </div>
    <aside class="legend-card">
      <div class="legend-title">Guía de etiquetas · Familias 4–7</div>
      <div id="legend-right"></div>
    </aside>
  </div>
</div>

<script>
let STATE = null;
let PROFILE = 'perfil_a';
let PRIMARY = null;
let SECONDARY = new Set();
let SKIPPED = new Set();
let FILTER = '';
let DRAG_INTENT = null;

let MODE = 'pending';
let REVIEW_IDX = 0;
let LOADED_KEY = null;

async function loadState() {
  const res = await fetch('/api/state?profile=' + encodeURIComponent(PROFILE));
  STATE = await res.json();
  if (MODE === 'review' && (!STATE.reviewed_items || !STATE.reviewed_items.length)) {
    MODE = 'pending';
    REVIEW_IDX = 0;
  }
  if (MODE === 'review' && REVIEW_IDX >= STATE.reviewed_items.length) {
    REVIEW_IDX = Math.max(0, STATE.reviewed_items.length - 1);
  }
  renderAll();
}

function currentItem() {
  if (MODE === 'review') {
    return (STATE.reviewed_items && STATE.reviewed_items[REVIEW_IDX]) || null;
  }
  return STATE.pending.find(x => !SKIPPED.has(x.text)) || null;
}

function setMode(mode) {
  MODE = mode;
  REVIEW_IDX = 0;
  PRIMARY = null;
  SECONDARY.clear();
  LOADED_KEY = null;
  renderAll();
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
    b.onclick = () => {
      PROFILE = p.id; MODE = 'pending'; REVIEW_IDX = 0;
      PRIMARY = null; SECONDARY.clear(); SKIPPED.clear(); LOADED_KEY = null;
      loadState();
    };
    el.appendChild(b);
  }
}

function renderChart() {
  const total = STATE.reviewed_count;
  const remaining = Math.max(0, STATE.total_queue - total);
  const currentNum = remaining > 0 ? total + 1 : STATE.total_queue;
  const pct = STATE.total_queue ? Math.round((total / STATE.total_queue) * 100) : 0;
  document.getElementById('prog-inline').textContent = `Pregunta ${currentNum} de ${STATE.total_queue} · Faltan ${remaining} (${pct}%)`;
  document.getElementById('progress-bar').style.width = pct + '%';

  const counts = Object.entries(STATE.counts).sort((a,b) => b[1] - a[1]);
  const maxV = Math.max(1, ...counts.map(x => x[1]));
  const ch = document.getElementById('chart');
  if (!counts.length) { ch.innerHTML = '<div class="chip-hint">Aún no hay etiquetas para este perfil.</div>'; return; }
  let svg = `<svg viewBox="0 0 420 ${counts.length * 24 + 8}" width="100%">`;
  counts.forEach(([k, v], i) => {
    const w = Math.max(8, Math.round((v / maxV) * 240));
    const col = STATE.colors[k] || '#64748b';
    const y = i * 24 + 4;
    svg += `<text x="0" y="${y+14}" font-size="12" fill="#334155">${k}</text>`;
    svg += `<rect x="130" y="${y+2}" width="${w}" height="15" rx="4" fill="${col}" />`;
    svg += `<text x="${138 + w}" y="${y+14}" font-size="12" font-weight="700" fill="#0f172a">${v}</text>`;
  });
  svg += '</svg>';
  ch.innerHTML = svg;
}

function iconOf(name) {
  return (STATE.icons && STATE.icons[name]) ? STATE.icons[name] : '';
}

function textColorFor(hex) {
  const h = String(hex || '#2563eb').replace('#', '');
  if (h.length !== 6) return '#ffffff';
  const r = parseInt(h.slice(0, 2), 16);
  const g = parseInt(h.slice(2, 4), 16);
  const b = parseInt(h.slice(4, 6), 16);
  const luma = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  return luma > 0.62 ? '#0f172a' : '#ffffff';
}

function makeChip(name, desc, opts = {}) {
  const el = document.createElement('span');
  const col = STATE.colors[name] || '#2563eb';
  const fg = textColorFor(col);
  el.className = 'chip';
  el.style.background = col;
  el.style.color = fg;
  el.title = desc;
  el.draggable = true;
  const ico = iconOf(name);
  el.textContent = ico ? `${ico} ${name}` : name;
  el.ondragstart = (ev) => { DRAG_INTENT = name; ev.dataTransfer.setData('text/plain', name); };
  if (opts.onRemove) {
    const x = document.createElement('button');
    x.className = 'x-btn';
    x.textContent = '×';
    x.style.color = fg;
    x.style.background = fg === '#0f172a' ? 'rgba(15,23,42,.15)' : 'rgba(255,255,255,.28)';
    x.onclick = (ev) => { ev.stopPropagation(); opts.onRemove(); };
    el.appendChild(x);
  }
  if (opts.onClick) {
    el.onclick = opts.onClick;
  }
  return el;
}

function renderLegend() {
  const left = document.getElementById('legend-left');
  const right = document.getElementById('legend-right');
  if (!left || !right || left.dataset.filled === '1') return;

  const itemHtml = c => {
    const col = STATE.colors[c.name] || '#64748b';
    const fg = textColorFor(col);
    const subFg = fg === '#0f172a' ? '#1e293b' : '#f1f5f9';
    return `
      <div class="legend-item" style="border-left-color:${fg === '#0f172a' ? '#0f172a' : 'rgba(255,255,255,.65)'};background:${col};color:${fg}" title="${(c.contrast || '').replace(/"/g, '&quot;')}">
        <span class="l-ico">${iconOf(c.name)}</span>
        <div>
          <div class="l-main" style="color:${fg}"><strong style="color:${fg}">${c.name}</strong> — ${c.desc}</div>
          <span class="l-ex" style="color:${subFg}">${(STATE.examples && STATE.examples[c.name]) || ''}</span>
        </div>
      </div>
    `;
  };

  const fams = STATE.families || [];
  if (fams.length) {
    const famHtml = fam => {
      const items = STATE.classes.filter(c => c.family === fam.id);
      if (!items.length) return '';
      const fCol = fam.color || '#475569';
      const fFg = textColorFor(fCol);
      return `
        <div class="fam-group">
          <div class="fam-head" style="border-left-color:${fCol}" title="${(fam.definicion || '').replace(/"/g, '&quot;')}">
            <span>${fam.orden}. ${fam.nombre}</span>
            <span class="fam-badge" style="background:${fCol};color:${fFg}">${fam.etiqueta_corta || ''}</span>
          </div>
          ${items.map(itemHtml).join('')}
        </div>
      `;
    };
    left.innerHTML = fams.filter(f => f.columna === 'izquierda').map(famHtml).join('');
    right.innerHTML = fams.filter(f => f.columna === 'derecha').map(famHtml).join('');
  } else {
    const mid = Math.ceil(STATE.classes.length / 2);
    left.innerHTML = STATE.classes.slice(0, mid).map(itemHtml).join('');
    right.innerHTML = STATE.classes.slice(mid).map(itemHtml).join('');
  }
  left.dataset.filled = '1';
}

function wireDropZone(el, onDropIntent) {
  el.ondragover = (ev) => { ev.preventDefault(); el.classList.add('over'); };
  el.ondragleave = () => el.classList.remove('over');
  el.ondrop = (ev) => {
    ev.preventDefault();
    el.classList.remove('over');
    const name = ev.dataTransfer.getData('text/plain') || DRAG_INTENT;
    if (name) onDropIntent(name);
    DRAG_INTENT = null;
  };
}

function descOf(name) {
  const c = STATE.classes.find(x => x.name === name);
  return c ? c.desc : '';
}

function renderReview() {
  const area = document.getElementById('review-area');
  const doneN = STATE.reviewed_count;
  const leftN = Math.max(0, STATE.total_queue - doneN);
  const curN = leftN > 0 ? doneN + 1 : STATE.total_queue;
  const item = currentItem();

  const modeBarHtml = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;font-weight:800;font-size:0.88rem;color:#1e293b">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <button class="prof-btn${MODE === 'pending' ? ' active' : ''}" id="mode-pending" style="${MODE === 'pending' ? 'background:#2563eb;color:#fff' : ''}">Pendientes (${leftN})</button>
        <button class="prof-btn${MODE === 'review' ? ' active' : ''}" id="mode-review" style="${MODE === 'review' ? 'background:#7c3aed;color:#fff' : ''}" ${doneN === 0 ? 'disabled' : ''}>Repasar hechas (${doneN})</button>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        ${MODE === 'review'
          ? `<span style="background:#ede9fe;color:#5b21b6;padding:4px 12px;border-radius:999px">Editando ${REVIEW_IDX + 1} de ${doneN}</span>
             <button class="prof-btn" id="btn-prev" ${REVIEW_IDX <= 0 ? 'disabled' : ''}>◀ Anterior</button>
             <button class="prof-btn" id="btn-next" ${REVIEW_IDX >= doneN - 1 ? 'disabled' : ''}>Siguiente ▶</button>`
          : `<span style="background:#dbeafe;color:#1d4ed8;padding:4px 12px;border-radius:999px">Pregunta ${curN} de ${STATE.total_queue}</span>
             <span style="background:#fef3c7;color:#92400e;padding:4px 12px;border-radius:999px">Faltan ${leftN} por revisar</span>`}
      </div>
    </div>
  `;

  if (!item) {
    area.innerHTML = modeBarHtml + `
      <div class="done">
        <h2>¡Terminado!</h2>
        <p>No quedan frases pendientes para este perfil.</p>
        ${doneN > 0 ? `<button class="btn btn-accept" id="btn-open-review" style="margin-top:8px">✏️ Repasar / añadir secundarias a mis ${doneN} hechas</button>` : ''}
      </div>`;
    const mp = document.getElementById('mode-pending');
    const mr = document.getElementById('mode-review');
    const bo = document.getElementById('btn-open-review');
    if (mp) mp.onclick = () => setMode('pending');
    if (mr && doneN > 0) mr.onclick = () => setMode('review');
    if (bo) bo.onclick = () => setMode('review');
    return;
  }

  const key = `${PROFILE}:${MODE}:${item.text}`;
  if (LOADED_KEY !== key) {
    LOADED_KEY = key;
    if (MODE === 'review') {
      PRIMARY = (item.saved_intent && item.saved_intent !== 'ambigua') ? item.saved_intent : '';
      SECONDARY = new Set(item.saved_secondary || []);
    } else {
      PRIMARY = item.predicted_intent;
      SECONDARY = new Set();
    }
  } else if (PRIMARY === null) {
    PRIMARY = item.predicted_intent;
  }

  const q = FILTER.trim().toLowerCase();
  const visible = STATE.classes.filter(c => !q || c.name.includes(q) || c.desc.toLowerCase().includes(q));
  const prof = STATE.profiles.find(p => p.id === PROFILE);

  const savedBadge = MODE === 'review'
    ? `<span class="pill-meta" style="background:#ede9fe;color:#5b21b6">Guardada: <strong>${item.saved_intent || 'sin etiqueta'}</strong>${(item.saved_secondary && item.saved_secondary.length) ? ` + [${item.saved_secondary.join(', ')}]` : ''}</span>`
    : '';

  const av = STATE.avatars || {};
  const userAvatarHtml = av.avatar_user
    ? `<img src="${av.avatar_user}" alt="Te hablan">`
    : `<svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true">
         <circle cx="32" cy="32" r="30" fill="#dbeafe" stroke="#1d4ed8" stroke-width="3"/>
         <circle cx="32" cy="24" r="10" fill="#1d4ed8"/>
         <path d="M14 52c2-11 34-11 36 0" fill="#1d4ed8"/>
       </svg>`;
  const selfAvatarHtml = av.avatar_self
    ? `<img src="${av.avatar_self}" alt="Tú eres NCL">`
    : `<svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true">
         <rect x="8" y="14" width="48" height="38" rx="12" fill="#dcfce7" stroke="#15803d" stroke-width="3"/>
         <circle cx="23" cy="32" r="4" fill="#15803d"/>
         <circle cx="41" cy="32" r="4" fill="#15803d"/>
         <path d="M24 43h16" stroke="#15803d" stroke-width="3" stroke-linecap="round"/>
         <line x1="32" y1="6" x2="32" y2="14" stroke="#15803d" stroke-width="3"/>
         <circle cx="32" cy="5" r="3" fill="#15803d"/>
       </svg>`;

  area.innerHTML = modeBarHtml + `
    <input type="file" id="avatar-file-input" accept="image/*" style="display:none">
    <div class="speaker-card">
      <div class="actor">
        ${av.avatar_user ? `<button class="avatar-reset" id="reset-av-user" title="Volver al icono por defecto">×</button>` : ''}
        <button class="avatar-btn" id="pick-av-user" title="Haz clic para cambiar la imagen de 'Te digo:' (se guarda en tu perfil)">
          ${userAvatarHtml}
        </button>
        <span class="actor-lbl lbl-user">Te digo:</span>
      </div>
      <div class="bubble">
        <div class="bubble-text">«${item.text}»</div>
        ${savedBadge ? `<div class="bubble-sub">${savedBadge}</div>` : ''}
      </div>
    </div>

    <div class="interpreter-card">
      <div class="interpreter-head">
        <div class="actor">
          ${av.avatar_self ? `<button class="avatar-reset" id="reset-av-self" title="Volver al icono por defecto">×</button>` : ''}
          <button class="avatar-btn" id="pick-av-self" title="Haz clic para cambiar la imagen de 'Tú eres NCL' (se guarda en tu perfil)">
            ${selfAvatarHtml}
          </button>
          <span class="actor-lbl lbl-you">TÚ eres NCL</span>
        </div>
        <div>
          <div class="interp-title">¿Qué he entendido?</div>
          <div class="interp-sub">Elige la intención principal (caja 1) y añade secundarias si también aplica (caja 2).</div>
        </div>
      </div>
      <div class="drop-row">
        <div class="drop-zone primary-zone" id="zone-primary">
          <div class="zone-title" style="color:#15803d"><span>1. Entiendo que ha querido decir…</span><span>principal</span></div>
          <div class="zone-items" id="items-primary"></div>
        </div>
        <div class="drop-zone secondary-zone" id="zone-secondary">
          <div class="zone-title" style="color:#6d28d9"><span>2. …y además también puede decir</span><span>secundarias</span></div>
          <div class="zone-items" id="items-secondary"></div>
        </div>
      </div>
    </div>

    <div class="bank-head">
      <input class="search" id="search-box" placeholder="Buscar etiqueta..." value="${FILTER.replace(/"/g, '&quot;')}">
      <span class="chip-hint" style="font-weight:700;color:#334155">👆 Clic = caja 1 · ✋ Arrastrar = caja 1 o 2</span>
    </div>
    <div class="chips-grid" id="chip-bank"></div>

    <div class="actions-bar">
      <div class="act-left">
        <button class="btn btn-accept" id="btn-accept">✔ Sugerida (Intro)</button>
        <button class="btn btn-amb" id="btn-amb"><span style="font-size:1.5em;line-height:1">⚖️</span> Ambigua (a)</button>
        <button class="btn btn-save" id="btn-next-save">Siguiente ▶</button>
        <button class="btn btn-skip" id="btn-skip">⏭ Saltar (s)</button>
      </div>
    </div>
  `;

  // Helper de autoguardado silencioso (en modo 'review' guarda al instante al editar)
  const setSaveStatus = (txt) => {
    const el = document.getElementById('save-status');
    if (el) el.textContent = txt;
  };
  const autoSaveDraft = async () => {
    if (MODE !== 'review' || !PRIMARY) return;
    setSaveStatus('⏳ Guardando…');
    await postReview(item, PRIMARY, [...SECONDARY], false);
    item.saved_intent = PRIMARY;
    item.saved_secondary = [...SECONDARY];
    item.saved_ambiguous = false;
    setSaveStatus('✔ Guardado automático al cambiar de frase');
  };

  // Zona Principal
  const zp = document.getElementById('zone-primary');
  const ip = document.getElementById('items-primary');
  if (PRIMARY) {
    ip.appendChild(makeChip(PRIMARY, descOf(PRIMARY), { onRemove: () => { PRIMARY = ''; renderReview(); } }));
  } else {
    ip.innerHTML = '<span class="zone-empty">Arrastra aquí la intención principal...</span>';
  }
  wireDropZone(zp, (name) => { PRIMARY = name; SECONDARY.delete(name); renderReview(); autoSaveDraft(); });

  // Zona Secundarias
  const zs = document.getElementById('zone-secondary');
  const isec = document.getElementById('items-secondary');
  if (SECONDARY.size) {
    for (const s of SECONDARY) {
      isec.appendChild(makeChip(s, descOf(s), { onRemove: () => { SECONDARY.delete(s); renderReview(); autoSaveDraft(); } }));
    }
  } else {
    isec.innerHTML = '<span class="zone-empty">Opcional: arrastra aquí otras intenciones que también estén presentes...</span>';
  }
  wireDropZone(zs, (name) => { if (name !== PRIMARY) { SECONDARY.add(name); renderReview(); autoSaveDraft(); } });

  // Banco de fichas en 7 columnas (una columna vertical por familia, igual que en la imagen)
  const bank = document.getElementById('chip-bank');
  const famList = [...(STATE.families || [])].sort((a, b) => (a.orden || 0) - (b.orden || 0));
  if (famList.length) {
    for (const fam of famList) {
      const colEl = document.createElement('div');
      colEl.className = 'fam-col';
      const items = visible.filter(c => c.family === fam.id).sort((a, b) => a.name.localeCompare(b.name));
      for (const c of items) {
        colEl.appendChild(makeChip(c.name, c.desc, {
          onClick: () => { PRIMARY = c.name; SECONDARY.delete(c.name); renderReview(); autoSaveDraft(); },
        }));
      }
      bank.appendChild(colEl);
    }
  } else {
    for (const c of visible) {
      bank.appendChild(makeChip(c.name, c.desc, {
        onClick: () => { PRIMARY = c.name; SECONDARY.delete(c.name); renderReview(); autoSaveDraft(); },
      }));
    }
  }

  const sb = document.getElementById('search-box');
  sb.oninput = (ev) => { FILTER = ev.target.value; renderReview(); sb.focus(); };

  // Avatares personalizables por perfil
  let avatarSlot = null;
  const fileInput = document.getElementById('avatar-file-input');
  const sendAvatar = async (slot, dataUrl) => {
    const r = await fetch('/api/avatar', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ profile: PROFILE, slot, data_url: dataUrl }),
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({}));
      alert(err.error || 'No se pudo guardar la imagen.');
      return;
    }
    loadState();
  };
  const pickUser = document.getElementById('pick-av-user');
  const pickSelf = document.getElementById('pick-av-self');
  if (pickUser && fileInput) pickUser.onclick = () => { avatarSlot = 'user'; fileInput.click(); };
  if (pickSelf && fileInput) pickSelf.onclick = () => { avatarSlot = 'self'; fileInput.click(); };
  if (fileInput) {
    fileInput.onchange = () => {
      const f = fileInput.files && fileInput.files[0];
      if (!f || !avatarSlot) return;
      if (f.size > 2 * 1024 * 1024) { alert('La imagen supera 2 MB. Elige una más pequeña.'); return; }
      const reader = new FileReader();
      reader.onload = () => sendAvatar(avatarSlot, String(reader.result || ''));
      reader.readAsDataURL(f);
    };
  }
  const resUser = document.getElementById('reset-av-user');
  const resSelf = document.getElementById('reset-av-self');
  if (resUser) resUser.onclick = () => sendAvatar('user', '');
  if (resSelf) resSelf.onclick = () => sendAvatar('self', '');

  document.getElementById('mode-pending').onclick = async () => { if (MODE === 'review' && PRIMARY) await autoSaveDraft(); setMode('pending'); };
  const mr = document.getElementById('mode-review');
  if (mr && doneN > 0) mr.onclick = () => setMode('review');
  const bp = document.getElementById('btn-prev');
  const bn = document.getElementById('btn-next');
  if (bp) bp.onclick = async () => {
    if (MODE === 'review' && PRIMARY) await autoSaveDraft();
    if (REVIEW_IDX > 0) { REVIEW_IDX--; LOADED_KEY = null; renderReview(); }
  };
  if (bn) bn.onclick = async () => {
    if (MODE === 'review' && PRIMARY) await autoSaveDraft();
    if (REVIEW_IDX < doneN - 1) { REVIEW_IDX++; LOADED_KEY = null; renderReview(); }
  };

  document.getElementById('btn-next-save').onclick = () => {
    if (!PRIMARY) { alert('Elige o arrastra una intención principal en la caja 1.'); return; }
    submitReview(item, PRIMARY, [...SECONDARY], false);
  };
  document.getElementById('btn-accept').onclick = () => submitReview(item, item.predicted_intent, [...SECONDARY], false);
  document.getElementById('btn-amb').onclick = () => submitReview(item, 'ambigua', [...SECONDARY], true);
  document.getElementById('btn-skip').onclick = () => {
    if (MODE === 'review') {
      if (REVIEW_IDX < doneN - 1) { REVIEW_IDX++; LOADED_KEY = null; renderReview(); }
      return;
    }
    SKIPPED.add(item.text); PRIMARY = null; SECONDARY.clear(); LOADED_KEY = null; renderReview();
  };
}

async function postReview(item, intent, secondary, ambiguous) {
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
}

async function submitReview(item, intent, secondary, ambiguous) {
  const el = document.getElementById('save-status');
  if (el) el.textContent = '⏳ Guardando…';
  await postReview(item, intent, secondary, ambiguous);
  if (el) el.textContent = '✔ Guardado automático al cambiar de frase';
  if (MODE === 'review' && REVIEW_IDX < STATE.reviewed_items.length - 1) {
    REVIEW_IDX++;
  }
  PRIMARY = null; SECONDARY.clear(); FILTER = ''; LOADED_KEY = null;
  loadState();
}

function renderAll() {
  renderProfiles();
  renderLegend();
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

document.getElementById('btn-toggle-chart').onclick = () => {
  document.getElementById('chart-panel').classList.toggle('open');
};
document.getElementById('btn-close-chart').onclick = () => {
  document.getElementById('chart-panel').classList.remove('open');
};

loadState();
</script>
</body>
</html>
"""


def _perfil_de_registro(r: dict[str, Any]) -> str:
    raw = str(r.get("annotator_id", "perfil_a"))
    return "perfil_a" if raw == "revisor_a" else raw


def _actualizar_o_guardar_revision(registro: dict[str, Any], ruta_salida: Path) -> bool:
    """Actualiza en sitio si ya existe (mismo perfil y texto); si no, añade al final."""
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    revisadas = cargar_jsonl(ruta_salida)
    texto_obj = str(registro.get("text", "")).strip()
    perfil_obj = _perfil_de_registro(registro)
    actualizado = False
    for idx, r in enumerate(revisadas):
        if _perfil_de_registro(r) == perfil_obj and str(r.get("text", "")).strip() == texto_obj:
            revisadas[idx] = registro
            actualizado = True
            break
    if not actualizado:
        guardar_revision(registro, ruta_salida)
        return False
    contenido = "\n".join(json.dumps(r, ensure_ascii=False) for r in revisadas) + "\n"
    ruta_salida.write_text(contenido, encoding="utf-8")
    return True


def _crear_estado(ruta_cola: Path, ruta_salida: Path, profile_id: str) -> dict[str, Any]:
    cola = cargar_jsonl(ruta_cola)
    revisadas = cargar_jsonl(ruta_salida)
    cola_por_texto = {str(f.get("text", "")).strip(): f for f in cola}

    # Compatibilidad con revisiones previas sin annotator_id -> se asignan a perfil_a
    propias = [r for r in revisadas if _perfil_de_registro(r) == profile_id]
    propias_por_texto = {str(r.get("text", "")).strip(): r for r in propias}
    textos_hechos = set(propias_por_texto.keys())
    pendientes = [f for f in cola if str(f.get("text", "")).strip() not in textos_hechos]

    reviewed_items: list[dict[str, Any]] = []
    orden_textos = [str(f.get("text", "")).strip() for f in cola if str(f.get("text", "")).strip() in propias_por_texto]
    for t in propias_por_texto:
        if t not in cola_por_texto:
            orden_textos.append(t)
    for t in orden_textos:
        r = propias_por_texto[t]
        base = cola_por_texto.get(t, {})
        reviewed_items.append({
            "text": t,
            "predicted_intent": base.get("predicted_intent", r.get("predicted_intent", "")),
            "confidence": base.get("confidence", r.get("source_confidence", "")),
            "conflict_k": base.get("conflict_k", r.get("source_conflict_k", "")),
            "action": base.get("action", r.get("source_action", "")),
            "saved_intent": str(r.get("intent_group", "")),
            "saved_secondary": [str(x) for x in r.get("secondary_intents", [])],
            "saved_ambiguous": bool(r.get("ambiguous", False)),
        })

    counts = dict(Counter(str(r.get("intent_group", "")) for r in propias))
    classes_payload = []
    for n, d in CLASES_INTENCION:
        meta = _ETIQUETAS_BY_ID.get(n, {})
        classes_payload.append({
            "name": n,
            "desc": str(meta.get("definicion", d)),
            "family": str(meta.get("familia", "")),
            "contrast": str((meta.get("relaciones") or {}).get("nota_contraste", "")),
        })

    avatares = _cargar_avatares(ruta_salida.parent / "perfiles_web.json").get(profile_id, {})

    return {
        "scenario": CONTEXTO_ESCENARIO,
        "profiles": PERFILES_WEB,
        "avatars": avatares,
        "families": FAMILIAS_TAXONOMIA,
        "classes": classes_payload,
        "colors": COLORES_CLASE,
        "icons": ICONOS_CLASE,
        "examples": EJEMPLOS_CLASE,
        "total_queue": len(cola),
        "reviewed_count": len(propias),
        "counts": counts,
        "pending": pendientes,
        "reviewed_items": reviewed_items,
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
            if self.path == "/api/avatar":
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                profile_id = str(body.get("profile", "perfil_a"))
                slot = str(body.get("slot", ""))
                data_url = str(body.get("data_url", ""))
                try:
                    perfil = _guardar_avatar(
                        profile_id, slot, data_url, ruta_salida.parent / "perfiles_web.json"
                    )
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                    return
                self._send_json({"ok": True, "avatars": perfil})
                return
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
            actualizado = _actualizar_o_guardar_revision(registro, ruta_salida)
            self._send_json({"ok": True, "updated": actualizado})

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
