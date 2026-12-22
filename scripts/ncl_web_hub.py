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
from ncl.linguistics.features import LINGUISTIC_FEATURE_NAMES, extract_linguistic_features  # noqa: E402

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
    vec = extract_linguistic_features(text)
    feats = {name: round(float(val), 3) for name, val in zip(LINGUISTIC_FEATURE_NAMES, vec, strict=False)}
    active_flags = [k for k, v in feats.items() if v > 0]
    return {
        "text": text,
        "slots": slots,
        "negations": negs,
        "modal_ambiguous": bool(modal.is_ambiguous),
        "features": {k: round(float(v), 3) if isinstance(v, float) else v for k, v in feats.items()},
        "active_flags": active_flags,
    }


def compute_inter_annotator(ruta_salida: Path) -> dict[str, Any]:
    """Calcula progreso por perfil, uso de secundarias y acuerdo exacto entre pares."""
    rows = rev.cargar_jsonl(ruta_salida)
    by_prof: dict[str, dict[str, dict[str, Any]]] = {}
    for r in rows:
        pid = rev._perfil_de_registro(r)
        txt = str(r.get("text", "")).strip()
        if not txt:
            continue
        by_prof.setdefault(pid, {})[txt] = r

    profiles_summary = []
    for p in rev.PERFILES_WEB:
        pid = p["id"]
        items = list(by_prof.get(pid, {}).values())
        con_sec = sum(1 for r in items if r.get("secondary_intents"))
        amb = sum(1 for r in items if r.get("ambiguous"))
        profiles_summary.append({
            "id": pid,
            "name": p["nombre"],
            "reviewed": len(items),
            "with_secondary": con_sec,
            "ambiguous": amb,
        })

    pairs = []
    pids = [p["id"] for p in rev.PERFILES_WEB]
    names = {p["id"]: p["nombre"] for p in rev.PERFILES_WEB}
    for i in range(len(pids)):
        for j in range(i + 1, len(pids)):
            a, b = pids[i], pids[j]
            shared = sorted(set(by_prof.get(a, {})) & set(by_prof.get(b, {})))
            if not shared:
                continue
            agree = sum(
                1 for t in shared
                if str(by_prof[a][t].get("intent_group", "")) == str(by_prof[b][t].get("intent_group", ""))
            )
            pairs.append({
                "pair": f"{names[a]} vs {names[b]}",
                "shared": len(shared),
                "agree_n": agree,
                "agree_pct": round(100.0 * agree / len(shared), 1),
            })
    return {"profiles": profiles_summary, "pairs": pairs}


def enqueue_live_phrase(text: str, ruta_cola: Path) -> dict[str, Any]:
    """Añade una frase nueva a la cola local de revisión evitando duplicados."""
    clean = text.strip()
    if not clean:
        return {"ok": False, "error": "La frase está vacía."}
    existing = rev.cargar_jsonl(ruta_cola)
    if any(str(r.get("text", "")).strip().lower() == clean.lower() for r in existing):
        return {"ok": False, "error": "Esa frase ya está en la cola de revisión."}
    entry = {
        "text": clean,
        "predicted_intent": "informar",
        "confidence": 0.0,
        "conflict_k": 0.0,
        "action": "added_from_hub",
    }
    rev.guardar_revision(entry, ruta_cola)
    return {"ok": True, "total_queue": len(existing) + 1}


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
  .lead { margin:-4px 0 12px; font-size:0.88rem; color:var(--muted); line-height:1.45; }
  .glossary-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:10px; }
  .g-item { background:#f8fafc; border:1px solid var(--border); border-left:4px solid var(--blue); border-radius:10px; padding:9px 11px; font-size:0.83rem; line-height:1.35; }
  .g-item strong { color:#0f172a; display:block; margin-bottom:2px; }
  .g-good { display:inline-block; margin-top:4px; font-size:0.75rem; font-weight:700; color:#15803d; background:#dcfce7; padding:1px 7px; border-radius:999px; }
  th[title] { cursor:help; text-decoration:underline dotted #94a3b8; }
  details.help-box { background:#eff6ff; border:1px solid #bfdbfe; border-radius:12px; padding:10px 14px; margin-bottom:14px; }
  details.help-box summary { cursor:pointer; font-weight:700; color:#1d4ed8; font-size:0.9rem; }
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
      <details class="help-box" open>
        <summary>¿Qué significa cada métrica? (guía rápida sin tecnicismos)</summary>
        <div class="glossary-grid" id="glossary-grid" style="margin-top:10px"></div>
      </details>
      <div class="card">
        <h2>Top modelos registrados en SQLite (`test`)</h2>
        <p class="lead">Los mejores modelos y combinaciones evaluados sobre frases que nunca vieron durante el entrenamiento. Pasa el ratón por cada cabecera para ver su explicación.</p>
        <div id="top-test-table"></div>
      </div>
      <div class="card">
        <h2>Resumen por experimento</h2>
        <p class="lead">Cuántas pruebas se han guardado en cada ronda experimental y cuál fue su mejor puntuación (Macro-F1).</p>
        <div id="by-exp-table"></div>
      </div>
    </section>

    <section id="sec-graficas" class="section">
      <div class="two">
        <div class="card">
          <h2>Curva de aprendizaje (`semantic_v0.2`)</h2>
          <p class="lead">Muestra cuánto mejora cada modelo al darle más ejemplos (del 25 % al 100 %). Si la línea sigue subiendo al final, todavía puede mejorar mucho con más datos.</p>
          <div id="chart-lc"></div>
        </div>
        <div class="card">
          <h2>Peso de las frases automáticas (`sample_weight`)</h2>
          <p class="lead">Cuánto peso dar a las frases de Tatoeba ES etiquetadas automáticamente frente a la base limpia. En verde el punto dulce (w = 0.10): más aciertos y 0 errores silenciosos.</p>
          <div id="chart-sw"></div>
        </div>
      </div>
      <div class="card">
        <h2>AUROC del Crítico / Validador de Errores</h2>
        <p class="lead">Mide qué señal detecta mejor cuándo el sistema se va a equivocar (0.50 = azar, 1.00 = detector perfecto). Cuanto más larga sea la barra, mejor avisa antes de fallar.</p>
        <div id="chart-critic"></div>
      </div>
    </section>

    <section id="sec-mesa" class="section">
      <div class="card">
        <h2>¿En qué es mejor cada experto? (por clase)</h2>
        <p class="lead">No hace falta un único ganador: aquí ves qué familia acierta más en cada tipo de intención. «Soporte» indica cuántas frases reales había en ese examen.</p>
        <div id="table-winners"></div>
      </div>
      <div class="two">
        <div class="card">
          <h2>Mejores parejas complementarias (*double-fault*)</h2>
          <p class="lead">Cuánto más bajo sea «Ambos fallan», mejor pareja hacen esos dos expertos porque casi nunca se equivocan en la misma frase.</p>
          <div id="table-df"></div>
        </div>
        <div class="card">
          <h2>Estrés ortográfico (sin tildes / erratas)</h2>
          <p class="lead">Cuánto aguanta cada modelo cuando el usuario escribe rápido sin tildes o con letras cambiadas.</p>
          <div id="table-stress"></div>
        </div>
      </div>
    </section>

    <section id="sec-probar" class="section">
      <div class="card">
        <h2>Inspector lingüístico en vivo</h2>
        <p class="lead">Escribe cualquier frase en español para ver al instante qué extrae NCL: argumentos (slots), negaciones con su alcance, ambigüedad modal y rasgos lingüísticos activos.</p>
        <input class="sandbox-in" id="live-text" value="No envíes el informe a María mañana si no está revisado" placeholder="Escribe una frase y pulsa Intro...">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px">
          <button class="pill" style="border:1px solid #cbd5e1;cursor:pointer" data-ex="No envíes el informe a María mañana si no está revisado">Condición + negación</button>
          <button class="pill" style="border:1px solid #cbd5e1;cursor:pointer" data-ex="¿Me puedes pasar el documento mañana?">Petición indirecta</button>
          <button class="pill" style="border:1px solid #cbd5e1;cursor:pointer" data-ex="Puedes hacerlo">Modal ambiguo</button>
          <button class="pill" style="border:1px solid #cbd5e1;cursor:pointer" data-ex="No, mejor el viernes">Corrección</button>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
          <button class="btn-go" id="btn-analyze">Analizar frase</button>
          <button class="btn-go" id="btn-enqueue" style="background:#16a34a">➕ Enviar a cola de revisión</button>
          <span id="enqueue-msg" style="font-size:0.85rem;font-weight:700"></span>
        </div>
        <div id="live-out" style="margin-top:16px"></div>
      </div>

      <div class="card">
        <h2>Acciones rápidas NCL</h2>
        <p class="lead">Ejecuta comprobaciones locales directamente desde la web sin reiniciar el servidor.</p>
        <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px">
          <button class="btn-go" id="btn-refresh-hub" style="background:#334155">🔄 Recargar métricas</button>
          <button class="btn-go" id="btn-inter-annotator" style="background:#7c3aed">📊 Acuerdo entre perfiles</button>
          <a href="/revision" class="btn-go" style="text-decoration:none;background:#16a34a">📝 Ir a Revisión Humana</a>
        </div>
        <div id="inter-out"></div>
      </div>
    </section>

    <section id="sec-estado" class="section">
      <div class="card">
        <h2>Capas podadas automáticamente (`PRUNED_PATTERNS.json`)</h2>
        <p class="lead">Técnicas que las pruebas demostraron que empeoraban los resultados o no aportaban nada. El generador las evita solo para no perder tiempo.</p>
        <div id="table-pruned"></div>
      </div>
      <div class="two">
        <div class="card">
          <h2>Acuerdo humano (Cohen's kappa)</h2>
          <p class="lead">Cuánto coincide una revisión humana con las etiquetas automáticas. 0 = casualidad, 1 = acuerdo total. Valores bajos en plata explican por qué usamos w = 0.10.</p>
          <div id="table-human"></div>
        </div>
        <div class="card">
          <h2>Particiones `semantic_v0.3`</h2>
          <p class="lead">Cómo están repartidas las frases entre entrenamiento (train), ajuste (val), examen (test) y prueba en otro dominio (transfer).</p>
          <div id="table-v03"></div>
        </div>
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

const GLOSSARY = [
  ['Acc (Accuracy / Exactitud)', 'Porcentaje de frases acertadas sobre el total.', 'Más alto mejor (1.00 = 100 %)'],
  ['Macro-F1', 'Equilibrio entre aciertos y fallos dando el mismo peso a las clases raras y a las frecuentes.', 'Más alto mejor (1.00 ideal)'],
  ['MCC', 'Mide la calidad real del clasificador incluso cuando hay clases muy desbalanceadas.', 'Más alto mejor (+1.00 ideal, 0 = azar)'],
  ['ECE (Error de calibración)', 'Si el modelo dice «90 % seguro», mide cuánto se acerca eso a la realidad. Evita falsas seguridades.', 'Más bajo mejor (0.00 ideal)'],
  ['AURC (Riesgo-Cobertura)', 'Qué tanto se equivoca si solo acepta las frases en las que está más seguro.', 'Más bajo mejor (0.00 ideal)'],
  ['AUROC (Crítico)', 'Capacidad de detectar que una predicción está mal antes de aceptarla.', 'Más alto mejor (0.50 azar, 1.00 ideal)'],
  ['Errores silenciosos', 'Frases en las que NCL decide responder solo sin avisar al LLM y se equivoca. Es el riesgo más importante.', 'Más bajo mejor (0 ideal)'],
  ['Conflicto K (Dempster)', 'Grado en que los expertos se contradicen entre sí. Si es alto, mejor preguntar o escalar.', 'Sirve para dudar a tiempo'],
  ['P50 / P95 / P99 (ms)', 'Tiempo que tarda en responder la mitad (P50), casi todas (P95) y las más lentas (P99) de las frases.', 'Más bajo mejor (< 50 ms objetivo)'],
  ['Kappa (Cohen)', 'Acuerdo entre dos revisores descontando lo que coincidirían por pura suerte.', 'Más alto mejor (> 0.60 bueno)'],
];

function renderGlossary() {
  document.getElementById('glossary-grid').innerHTML = GLOSSARY.map(([t, d, g]) =>
    `<div class="g-item"><strong>${esc(t)}</strong>${esc(d)}<br><span class="g-good">${esc(g)}</span></div>`
  ).join('');
}

function renderTables() {
  const tt = DATA.sqlite.top_test || [];
  document.getElementById('top-test-table').innerHTML = tt.length
    ? `<table><tr><th>Exp</th><th>Modelo / receta</th><th>Dataset</th><th title="Porcentaje total de frases acertadas">Acc</th><th title="Media F1 dando igual peso a clases raras y frecuentes">Macro-F1</th><th title="Correlación global (-1 a +1, robusto a desbalanceo)">MCC</th><th title="Error de calibración (menor es mejor)">ECE</th><th title="Área riesgo-cobertura (menor es mejor)">AURC</th></tr>` +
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
  const flags = (d.active_flags || []);
  document.getElementById('live-out').innerHTML = `
    <div><strong>Slots detectados:</strong> ${d.slots.length ? d.slots.map(s=>`<span class="pill">${esc(s.slot_type)}: ${esc(s.value)}</span>`).join('') : '<em>ninguno</em>'}</div>
    <div style="margin-top:8px"><strong>Negaciones:</strong> ${d.negations.length ? d.negations.map(n=>`<span class="pill" style="background:#fee2e2;color:#991b1b">${esc(n.type)} («${esc(n.trigger)}» → ${esc(n.scope)})</span>`).join('') : '<em>ninguna</em>'}</div>
    <div style="margin-top:8px"><strong>¿Ambigüedad modal sin signos?:</strong> ${d.modal_ambiguous ? '<strong>Sí</strong>' : 'No'}</div>
    <div style="margin-top:10px"><strong>Rasgos lingüísticos activos (${flags.length}):</strong> ${flags.length ? flags.map(f=>`<span class="pill" style="background:#e0f2fe;color:#075985">${esc(f)}: ${esc(d.features[f])}</span>`).join(' ') : '<em>ningún rasgo especial activado (frase muy corta o fuera de patrones deterministas)</em>'}</div>
  `;
}

async function runEnqueue() {
  const txt = document.getElementById('live-text').value;
  const msg = document.getElementById('enqueue-msg');
  const res = await fetch('/api/enqueue', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text:txt})});
  const d = await res.json();
  if (d.ok) {
    msg.style.color = '#15803d';
    msg.textContent = `✔ Añadida (cola: ${d.total_queue} frases)`;
  } else {
    msg.style.color = '#b91c1c';
    msg.textContent = d.error || 'No se pudo añadir.';
  }
}

async function runInterAnnotator() {
  const out = document.getElementById('inter-out');
  const res = await fetch('/api/inter_annotator');
  const d = await res.json();
  const profRows = (d.profiles || []).map(p =>
    `<tr><td><strong>${esc(p.name)}</strong></td><td>${p.reviewed}</td><td>${p.with_secondary}</td><td>${p.ambiguous}</td></tr>`
  ).join('');
  const pairRows = (d.pairs || []).length
    ? d.pairs.map(x => `<tr><td>${esc(x.pair)}</td><td>${x.shared}</td><td>${x.agree_n}</td><td><strong>${x.agree_pct}%</strong></td></tr>`).join('')
    : '<tr><td colspan="4"><em>Aún no hay frases compartidas entre dos perfiles.</em></td></tr>';
  out.innerHTML = `
    <table style="margin-bottom:10px"><tr><th>Perfil</th><th>Revisadas</th><th>Con secundarias</th><th>Ambiguas</th></tr>${profRows}</table>
    <table><tr><th>Comparación</th><th>Frases comunes</th><th>Coincidencias</th><th>Acuerdo exacto</th></tr>${pairRows}</table>
  `;
}

async function init() {
  wireNav();
  document.getElementById('btn-analyze').onclick = runLive;
  document.getElementById('btn-enqueue').onclick = runEnqueue;
  document.getElementById('btn-inter-annotator').onclick = runInterAnnotator;
  document.getElementById('btn-refresh-hub').onclick = async () => {
    const res = await fetch('/api/hub');
    DATA = await res.json();
    renderKpis(); renderTables(); renderCharts();
  };
  document.getElementById('live-text').addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') { ev.preventDefault(); runLive(); }
  });
  document.querySelectorAll('[data-ex]').forEach(btn => {
    btn.onclick = () => { document.getElementById('live-text').value = btn.dataset.ex; runLive(); };
  });
  const res = await fetch('/api/hub');
  DATA = await res.json();
  renderKpis();
  renderGlossary();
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
            if parsed.path == "/api/inter_annotator":
                self._send_json(compute_inter_annotator(ruta_salida))
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/api/analyze":
                self._send_json(analyze_live_text(str(body.get("text", ""))))
                return
            if self.path == "/api/enqueue":
                res = enqueue_live_phrase(str(body.get("text", "")), ruta_cola)
                self._send_json(res, status=HTTPStatus.OK if res.get("ok") else HTTPStatus.BAD_REQUEST)
                return
            if self.path == "/api/avatar":
                profile_id = str(body.get("profile", "perfil_a"))
                slot = str(body.get("slot", ""))
                data_url = str(body.get("data_url", ""))
                try:
                    perfil = rev._guardar_avatar(
                        profile_id, slot, data_url, ruta_salida.parent / "perfiles_web.json"
                    )
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                    return
                self._send_json({"ok": True, "avatars": perfil})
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
                actualizado = rev._actualizar_o_guardar_revision(registro, ruta_salida)
                self._send_json({"ok": True, "updated": actualizado})
                return
            self.send_error(HTTPStatus.NOT_FOUND)

    return HubHandler


def _crear_servidor(
    puerto_preferido: int, handler: type[BaseHTTPRequestHandler]
) -> tuple[ThreadingHTTPServer, int]:
    """Abre el servidor en ``puerto_preferido`` o en el siguiente puerto libre si está ocupado/bloqueado."""
    ultimo_error: OSError | None = None
    for puerto in [*range(puerto_preferido, puerto_preferido + 20), 0]:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", puerto), handler)
            return srv, int(srv.server_address[1])
        except OSError as exc:
            ultimo_error = exc
    assert ultimo_error is not None
    raise ultimo_error


def main() -> int:
    parser = argparse.ArgumentParser(description="NCL Laboratory — Panel web local unificado.")
    parser.add_argument("--cola", type=Path, default=rev.RUTA_COLA_DEFECTO)
    parser.add_argument("--salida", type=Path, default=rev.RUTA_REVISADOS_DEFECTO)
    parser.add_argument("--puerto", type=int, default=8765)
    parser.add_argument("--abrir", action="store_true", help="Abrir el navegador automáticamente")
    args = parser.parse_args()

    srv, puerto_real = _crear_servidor(args.puerto, _crear_handler(args.cola, args.salida))
    if puerto_real != args.puerto:
        print(f"Aviso: el puerto {args.puerto} estaba ocupado o bloqueado; usando {puerto_real}.")
    url = f"http://127.0.0.1:{puerto_real}"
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
